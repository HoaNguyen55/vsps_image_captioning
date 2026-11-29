"""C11 MARK-PROBE pieces (no model): VinText line parser, box -> merger-cell mapping, mean/max pooling, a linear
softmax probe with image-grouped folds, the control task (labels permuted within skeleton class), tau at 95%
precision of changes, the proportional syllable split and the skeleton-locked override.
MARK-PROBE is NOT RUN while VinText is blocked; J9 refuses until the manifest's mp section is filled."""
from __future__ import annotations

import math

CELL = 28  # Qwen2.5-VL merger cell: 2 x 2 patches of 14 px in the resized frame
SEED_FOLD, SEED_CONTROL = 20261128, 20261129
PRECISION = (19, 20)  # tau: at least 95% of the changes it makes on VinText validation are correct


def parse_vintext(line: str):
    """'x1,y1,...,x4,y4,TEXT' -> (quad, text) or None for '###' (unreadable) lines. TEXT may hold commas."""
    parts = line.rstrip("\n").split(",", 8)
    if len(parts) < 9:
        raise ValueError("VinText line with fewer than 9 fields")
    text = parts[8]
    if text == "###":
        return None
    xy = [float(v) for v in parts[:8]]
    return list(zip(xy[0::2], xy[1::2])), text


def quad_rect(quad) -> tuple[float, float, float, float]:
    xs, ys = [p[0] for p in quad], [p[1] for p in quad]
    return min(xs), min(ys), max(xs), max(ys)


def to_resized(rect, hw: tuple[int, int], resized_hw: tuple[int, int]):
    sy, sx = resized_hw[0] / hw[0], resized_hw[1] / hw[1]
    return rect[0] * sx, rect[1] * sy, rect[2] * sx, rect[3] * sy


def cells(rect_resized, resized_hw: tuple[int, int], cell: int = CELL) -> list[int]:
    """Row-major indices of the merger cells (grid resized_h/cell x resized_w/cell) that intersect the rectangle."""
    gh, gw = resized_hw[0] // cell, resized_hw[1] // cell
    x1, y1, x2, y2 = rect_resized
    c1, r1 = max(0, math.floor(x1 / cell)), max(0, math.floor(y1 / cell))
    c2, r2 = min(gw, math.ceil(x2 / cell)), min(gh, math.ceil(y2 / cell))
    return [r * gw + c for r in range(r1, r2) for c in range(c1, c2)]


def pool(tokens, idx: list[int]):
    """Concatenated mean and max of the tokens (N x D array) at idx."""
    import numpy as np

    t = np.asarray(tokens)[idx]
    return np.concatenate([t.mean(0), t.max(0)])


def folds(groups: list, k: int = 5, seed: int = SEED_FOLD) -> list[int]:
    """Image-grouped fold of every instance: groups shuffled once, then dealt round-robin."""
    import numpy as np

    g = sorted(set(groups), key=str)
    order = [g[i] for i in np.random.default_rng(seed).permutation(len(g))]
    f = {x: i % k for i, x in enumerate(order)}
    return [f[x] for x in groups]


def fit_softmax(X, y, n_class: int, l2: float, iters: int, lr: float):
    """Full-batch gradient descent on the L2-penalised multinomial log loss (deterministic). Returns (W, b, mu, sd)."""
    import numpy as np

    X = np.asarray(X, float)
    mu, sd = X.mean(0), X.std(0) + 1e-8
    Z = (X - mu) / sd
    Y = np.eye(n_class)[np.asarray(y)]
    W, b = np.zeros((Z.shape[1], n_class)), np.zeros(n_class)
    for _ in range(iters):
        P = softmax(Z @ W + b)
        W -= lr * (Z.T @ (P - Y) / len(Z) + l2 * W)
        b -= lr * (P - Y).mean(0)
    return W, b, mu, sd


def softmax(s):
    import numpy as np

    e = np.exp(s - s.max(1, keepdims=True))
    return e / e.sum(1, keepdims=True)


def predict_proba(model, X):
    import numpy as np

    W, b, mu, sd = model
    return softmax(((np.asarray(X, float) - mu) / sd) @ W + b)


def cv_accuracy(X, y, groups, n_class: int, hp: dict, k: int = 5) -> float:
    import numpy as np

    X, y = np.asarray(X, float), np.asarray(y)
    f = np.array(folds(list(groups), k))
    right = 0
    for i in range(k):
        tr, te = f != i, f == i
        if not te.any():
            continue
        m = fit_softmax(X[tr], y[tr], n_class, hp["l2"], hp["iters"], hp["lr"])
        right += int((predict_proba(m, X[te]).argmax(1) == y[te]).sum())
    return right / len(y)


def control_labels(y: list, skeletons: list, seed: int = SEED_CONTROL) -> list:
    """The control task: labels permuted within each skeleton class (each class keeps its label multiset)."""
    import numpy as np

    rng = np.random.default_rng(seed)
    out = list(y)
    for s in sorted(set(skeletons), key=str):
        idx = [i for i, x in enumerate(skeletons) if x == s]
        perm = rng.permutation(len(idx))
        for i, j in zip(idx, perm):
            out[i] = y[idx[j]]
    return out


def tau(post: list[float], change: list[bool], correct: list[bool]) -> float | None:
    """Smallest posterior threshold at which >= 95% of the changes it allows are correct (validation)."""
    for t in sorted(set(p for p, c in zip(post, change) if c)):
        ch = [k for k, (p, c) in enumerate(zip(post, change)) if c and p >= t]
        if ch and PRECISION[1] * sum(correct[k] for k in ch) >= PRECISION[0] * len(ch):
            return t
    return None


def split_box(rect, syllables: list[str]) -> list[tuple[float, float, float, float]]:
    """Proportional split of an answer box into one sub-box per syllable, by character counts."""
    x1, y1, x2, y2 = rect
    n = [len(s) for s in syllables]
    tot, acc, out = sum(n), 0, []
    for k in n:
        out.append((x1 + (x2 - x1) * acc / tot, y1, x1 + (x2 - x1) * (acc + k) / tot, y2))
        acc += k
    return out


def override(l1a, own: str, forms: dict, posterior: dict, t: float | None) -> str:
    """forms: {sig: legal form} of one syllable (own included); posterior: {sig: p}. The argmax form replaces own
    only if p >= tau and it keeps own's skeleton; otherwise own."""
    if t is None or not posterior:
        return own
    best = max(posterior, key=posterior.get)
    if posterior[best] < t or best not in forms or best[0] != l1a.sig(own.lower())[0]:
        return own
    return forms[best]
