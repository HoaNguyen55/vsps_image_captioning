"""E-B8 reporting rows (CODE_NEEDS C15) in the forms ERRATUM_O31_7 E7-17 registers: R-b's draw (CD-4, C51), R-d (CD-5,
C52), R-e (CD-6, C53), R-f (CD-7, C54) and R-g with E7-4 (c) (C38's third trigger). R-a is power.rho_interval; R-c is
points.edge_row. Descriptive, numbers only. Word tokens come from the §5 tokeniser on the host; these functions take
token lists (the wiring of the tokeniser is implementation, CC-533).
"""
from __future__ import annotations

import json
import math
from collections import Counter
from pathlib import Path

import numpy as np

from . import extract, metrics

SEED_RB, SEED_RE, N_RE = 20261130, 20261131, 500
SEEDS = (42, 43, 44)
MIN_MENTIONS = 5  # R-d
BLEU_FLOOR = 0.1  # CD-6: matched count for an order with no matched n-gram


# ------------------------------------------------------------------ R-b (CD-4)
def seed_draws(b: int = metrics.B_MAIN) -> np.ndarray:
    """default_rng(20261130).integers(0, 3, size=(10000, 3)), one call on its own stream; 0, 1, 2 = seeds 42, 43, 44."""
    if b != metrics.B_MAIN:
        raise SystemExit("REFUSED R-b draws B = 10,000 rows (CD-4)")
    return np.random.default_rng(SEED_RB).integers(0, 3, size=(b, 3))


def r_b(s0: dict, per_seed: dict, b: int = metrics.B_MAIN, seed: int = metrics.SEED_MAIN, draws=None) -> dict:
    """s0: S0 columns {tp_S0, g_S0, fp_S0}; per_seed[j] (j = 0, 1, 2 for 42, 43, 44): tp/g/fp of S1 and S2 and the
    E12 pair cmp_x, cmp_y, cmp_k. Row b of the draws goes with row b of the image matrix, the same row for S1 and S2."""
    draws = seed_draws(b) if draws is None else np.asarray(draws)
    if draws.shape != (b, 3) or not np.isin(draws, (0, 1, 2)).all():
        raise SystemExit("REFUSED R-b needs one row of three seed indices per replicate")
    keys = sorted(per_seed[0])
    stack = {k: np.stack([np.asarray(per_seed[j][k], float) for j in range(3)]) for k in keys}
    one = {k: np.asarray(v, float) for k, v in s0.items()}
    n = len(next(iter(one.values())))
    reps: dict = {"vi.rho": [], "vi.gap01": [], "vi.D": [], "H3.d": []}
    row = 0
    for idx in metrics.index_chunks(n, b, seed):
        c = len(idx)
        dr = draws[row:row + c]
        row += c
        S = {k: v[idx].sum(axis=1) for k, v in one.items()}
        for k, v in stack.items():
            mean = v[dr].mean(axis=1)  # (c, n): each image's count, mean over the drawn seeds of that replicate
            S[k] = np.take_along_axis(mean, idx, axis=1).sum(axis=1)
        S["n"] = np.full(c, float(n))
        st = metrics.statistics_of(S)
        for k in reps:
            reps[k].append(st[k])
    reps = {k: np.concatenate(v) for k, v in reps.items()}
    rho = np.where(reps["vi.gap01"] > 0, reps["vi.rho"], np.nan)
    return {"rho": metrics.ci(rho), "D": metrics.ci(reps["vi.D"]), "H3.d": metrics.ci(reps["H3.d"])}


# ------------------------------------------------------------------ R-d (CD-5)
def lexicon_validity(refs: dict[str, list[str]], present: dict[str, set]) -> dict:
    """(image, class) pairs: mentioned iff the extractor finds the class in at least one reference; per-class
    precision and recall against instance presence; h_ref = the §5 count of mentioned classes not in the instances,
    summed over every reference caption, divided by the number of reference captions; every class tied at the fifth
    lowest precision (among classes with at least 5 mentioned pairs) is named."""
    per_ref = {i: [set(extract.ordered_classes(r)) for r in refs[i]] for i in sorted(refs)}
    rows: dict = {}
    for i, sets in per_ref.items():
        union = set().union(*sets) if sets else set()
        for c in union | set(present[i]):
            d = rows.setdefault(c, {"mentioned": 0, "tp": 0, "present": 0})
            d["mentioned"] += c in union
            d["tp"] += c in union and c in present[i]
            d["present"] += c in present[i]
    for d in rows.values():
        d["precision"] = d["tp"] / d["mentioned"] if d["mentioned"] else None
        d["recall"] = d["tp"] / d["present"] if d["present"] else None
    n_caps = sum(len(s) for s in per_ref.values())
    h_ref = sum(len(m - present[i]) for i, sets in per_ref.items() for m in sets) / n_caps
    ranked = sorted((d["precision"], c) for c, d in rows.items() if d["mentioned"] >= MIN_MENTIONS)
    if len(ranked) > 5:
        cut = ranked[4][0]
        low = [c for p, c in ranked if p <= cut]
    else:
        low = [c for _p, c in ranked]
    return {"per_class": rows, "h_ref": h_ref, "n_reference_captions": n_caps, "lowest5_with_ties": low}


# ------------------------------------------------------------------ R-e (CD-6)
def sample_ids(ids: list[str]) -> list[str]:
    """default_rng(20261131).choice(n, min(500, n), replace=False) over the ids in ascending order. When n > 500 and
    the string order of the ids differs from their numeric order, "ascending" is open (OPEN.txt B11): refused."""
    asc = sorted(ids)
    if len(asc) > N_RE and all(i.isdigit() for i in asc) and asc != sorted(asc, key=int):
        raise SystemExit("REFUSED R-e sample: string and numeric order of the ids differ (OPEN B11)")
    pick = np.random.default_rng(SEED_RE).choice(len(asc), min(N_RE, len(asc)), replace=False)
    return [asc[i] for i in pick]


def ngrams(tokens: list[str], n: int) -> list[tuple]:
    return [tuple(tokens[i:i + n]) for i in range(len(tokens) - n + 1)]


def distinct2(token_lists: list[list[str]]) -> float:
    """Distinct word bigrams over all bigrams, both counted over all captions, bigrams within each caption."""
    grams = [g for t in token_lists for g in ngrams(t, 2)]
    return len(set(grams)) / len(grams) if grams else float("nan")


def sentence_bleu4(hyp: list[str], refs: list[list[str]]) -> float:
    """CD-6: uniform weights over orders 1-4, clipped counts, closest-reference brevity penalty (ties to the shorter),
    matched count 0.1 for an order with no match."""
    logs = []
    for n in range(1, 5):
        h = Counter(ngrams(hyp, n))
        if not h:
            return 0.0
        mx: Counter = Counter()
        for r in refs:
            for g, c in Counter(ngrams(r, n)).items():
                mx[g] = max(mx[g], c)
        match = sum(min(c, mx[g]) for g, c in h.items())
        logs.append(math.log((match or BLEU_FLOOR) / sum(h.values())))
    r = min((abs(len(x) - len(hyp)), len(x)) for x in refs)[1]
    bp = 1.0 if len(hyp) > r else math.exp(1 - r / len(hyp))
    return bp * math.exp(sum(logs) / 4)


def self_bleu4(token_lists: list[list[str]]) -> dict:
    """Mean over the sampled captions of sentence BLEU-4 against all other sampled captions; a caption with fewer
    than four tokens is left out of the mean and counted, and stays a reference of the others."""
    scores, short = [], 0
    for k, hyp in enumerate(token_lists):
        if len(hyp) < 4:
            short += 1
            continue
        refs = token_lists[:k] + token_lists[k + 1:]
        scores.append(sentence_bleu4(hyp, refs))
    return {"self_bleu4": sum(scores) / len(scores) if scores else float("nan"), "n_scored": len(scores),
            "n_short": short}


def store_overlap(token_lists: list[list[str]], store_4grams: set) -> dict:
    """Per caption, the share of its 4-gram positions whose 4-gram is in the store set; the mean over captions with at
    least one 4-gram; the others counted."""
    shares = []
    for t in token_lists:
        g = ngrams(t, 4)
        if g:
            shares.append(sum(x in store_4grams for x in g) / len(g))
    return {"share": sum(shares) / len(shares) if shares else float("nan"), "n": len(shares),
            "n_without_4gram": len(token_lists) - len(shares)}


# ------------------------------------------------------------------ R-f (CD-7)
def job_hours(launch_json: Path, end_record: Path, end_key: str = "end") -> float:
    """Wall time from the t0 of the job's own launch.json to the end stamp of its run record (loads, pauses and
    restarts included)."""
    t0 = json.loads(Path(launch_json).read_text())["t0"]
    t1 = json.loads(Path(end_record).read_text())[end_key]
    if t1 < t0:
        raise SystemExit("FAULT an end stamp before its launch t0")
    return (t1 - t0) / 3600


def cost_cell(hours: list[float] | None, n_images: int | None = None) -> dict:
    """A table cell: summed hours (and GPU-seconds per image when n_images is given), or "not recorded"."""
    if not hours:
        return {"value": "not recorded"}
    h = sum(hours)
    cell = {"hours": h}
    if n_images:
        cell["gpu_s_per_image"] = 3600 * h / n_images
    return cell


def stage1_seconds(records: list[dict]) -> dict:
    """Mean stats.seconds over the 69 G1 records, printed with n."""
    s = [r["stats"]["seconds"] for r in records]
    if len(s) != 69:
        raise SystemExit("REFUSED R-f's stage-1 mean is over the 69 G1 records")
    return {"mean_s": sum(s) / len(s), "n": len(s), "fair_rest": "not recorded"}


# ------------------------------------------------------------------ R-g and E7-4 (c)
def hit_max_share(rows: list[dict]) -> dict:
    """rows: decode.run's partial.jsonl records of one output file."""
    if not rows or any(not isinstance(r.get("hit_max"), bool) for r in rows):
        raise SystemExit("REFUSED every decode record needs a boolean hit_max")
    k = sum(r["hit_max"] for r in rows)
    return {"n": len(rows), "hit_max": k, "share": k / len(rows)}


def l533_sentence(s0_share: dict) -> dict:
    """E7-4 (c): S0's share is printed beside E-B1 in every case; the sentence is printed iff the share is above 0."""
    pct = 100 * s0_share["share"]
    out = {"S0_hit_max_pct": pct, "sentence": None}
    if s0_share["hit_max"] > 0:
        out["sentence"] = (f"S0 reaches the 160-token cap in {pct:.2f} % of its captions on this set, and these "
                           "captions are cut by the cap")
    return out
