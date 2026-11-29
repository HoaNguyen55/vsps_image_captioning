"""E-B1 and E-B2 controls (CODE_NEEDS C02, C03, C05) with ERRATUM_O31_7 CD-1 (C48), CD-2 (C49) and E7-2 (ii) (C36).
extract.py, metrics.py and verify.py are reused unchanged. Ported from the uncommitted pkg2 controls.py.

C02 / C48 (E-B1 (b); CD-1): the sentence rule (NFC; an end at ".", "!", "?" or "…" followed by white space or the end;
  a break at every str.splitlines() boundary; pieces stripped; empty pieces dropped), S0-trunc(j), the j* chooser,
  and the per-system count of captions holding a line-break character other than "\\n".
C03 (E-B1 (a), (a'); E12 form; G-4): CMP / CMR columns of X against a single-decode Y, paired per seed of X.
C05 / C49 (E-B2; CD-2): S0-filter; kept sentences joined by single spaces; a caption with nothing removed unchanged;
  a class with no V-COCO verdict is not SUPPORTED; such classes and the sentences removed for them are counted.
C36 (E7-2 (ii)): CMP / CMR of S2 against S0-two and S0-trunc, and the paired differences of mean distinct classes
  per caption with their intervals.
Captions stay on the host; these functions return numbers, class names and (on the host only) cut text.
"""
from __future__ import annotations

import re
import unicodedata

import numpy as np

from . import extract, metrics, verify

J_RANGE = range(1, 13)  # E-B1 (b): j in {1, ..., 12}
_END = re.compile(r"(?<=[.!?…])\s+")
BREAKS = "\r\x0b\x0c\x1c\x1d\x1e\x85\u2028\u2029"  # CD-1: the str.splitlines() boundaries other than "\n"


# ------------------------------------------------------------------ C02 / C48
def sentences(text: str) -> list[str]:
    out = []
    for line in unicodedata.normalize("NFC", text).splitlines():
        out += [p.strip() for p in _END.split(line)]
    return [p for p in out if p]


def truncate(text: str, j: int) -> str:
    """S0-trunc(j): the first j sentences joined by single spaces; fewer than j sentences keeps the caption whole."""
    s = sentences(text)
    return text if len(s) < j else " ".join(s[:j])


def n_other_breaks(captions: dict[str, str]) -> int:
    """CD-1: captions that hold a line-break character other than "\\n"."""
    return sum(any(ch in c for ch in BREAKS) for c in captions.values())


def n_classes(caption: str) -> int:
    return len(extract.ordered_classes(caption))


def choose_j(s0: dict[str, str], s2: dict[str, str]) -> dict:
    """j* = argmin over j = 1..12 of |mean_i m(S0 cut at j)_i - mean_i m_S2,i|, ties to the smaller j (UIT-ViIC 231,
    the G3 seed-42 decodes of S0 and of S2 at OP*)."""
    if set(s0) != set(s2) or len(s0) != 231:
        raise SystemExit("REFUSED j* is chosen on the 231 UIT-ViIC test images of S0's and S2's G3 decodes")
    ids = sorted(s0)
    memo: dict = {}

    def m(text):  # the same cut text gives the same count (a pure function of the text)
        if text not in memo:
            memo[text] = n_classes(text)
        return memo[text]
    target = sum(m(s2[i]) for i in ids) / len(ids)
    means = {j: sum(m(truncate(s0[i], j)) for i in ids) / len(ids) for j in J_RANGE}
    j_star = min(J_RANGE, key=lambda j: (abs(means[j] - target), j))
    return {"j_star": j_star, "target_mean_m": target, "mean_m_by_j": means, "n": len(ids),
            "n_s0_other_breaks": n_other_breaks(s0), "n_s2_other_breaks": n_other_breaks(s2)}


# ------------------------------------------------------------------ C03
def cmp_columns(x_by_seed: list[dict[str, list[str]]], y: dict[str, list[str]], gold: dict[str, set],
                ids: list[str]) -> dict:
    """Per image, for each seed j of X: k_ij = min(m_Xj, m_Y), TP_Xj(k_ij), TP_Y(k_ij); averaged over j before
    resampling. g_k = |G_i| on images with k_i > 0, else 0, so CMR = 100 sum tp / sum g_k over the images with k > 0."""
    rows = []
    for i in ids:
        per = [metrics.cmp_counts(x[i], y[i], gold[i]) for x in x_by_seed]
        rows.append([sum(c[n] for c in per) / len(per) for n in range(3)])
    a = np.asarray(rows, float).reshape(-1, 3)
    g = np.asarray([len(gold[i]) for i in ids], float)
    return {"tp_x": a[:, 0], "tp_y": a[:, 1], "k": a[:, 2], "g_k": np.where(a[:, 2] > 0, g, 0.0),
            "n_k0": int((a[:, 2] == 0).sum())}


def _cmp_stats(S: dict) -> dict:
    r = metrics._ratio
    return {"CMP_X": 100 * r(S["tp_x"], S["k"]), "CMP_Y": 100 * r(S["tp_y"], S["k"]),
            "CMR_X": 100 * r(S["tp_x"], S["g_k"]), "CMR_Y": 100 * r(S["tp_y"], S["g_k"]),
            "dCMP": 100 * r(S["tp_x"], S["k"]) - 100 * r(S["tp_y"], S["k"]),
            "dm": r(S["m_x"], S["n"]) - r(S["m_y"], S["n"])}


def paired_rows(cols: dict, m_x, m_y, b: int = metrics.B_MAIN, seed: int = metrics.SEED_MAIN) -> dict:
    """Points and paired percentile intervals (shared index matrix) of CMP, CMR and their difference, and of the
    difference of mean distinct classes per caption m_X - m_Y (C36). Images with k = 0 enter only m."""
    c = {"tp_x": cols["tp_x"], "tp_y": cols["tp_y"], "k": cols["k"], "g_k": cols["g_k"],
         "m_x": np.asarray(m_x, float), "m_y": np.asarray(m_y, float)}
    n = len(c["k"])
    c["n"] = np.ones(n)
    point = {k: float(v) for k, v in _cmp_stats({k: v.sum() for k, v in c.items()}).items()}
    reps: dict = {k: [] for k in point}
    for idx in metrics.index_chunks(n, b, seed):
        st = _cmp_stats({k: v[idx].sum(axis=1) for k, v in c.items()})
        for k in reps:
            reps[k].append(st[k])
    out = {"n_k0": cols["n_k0"]}
    for k, v in reps.items():
        lo, hi, und = metrics.ci(np.concatenate(v))
        out[k] = {"point": point[k], "ci95": [lo, hi], "undefined": und}
    return out


def c36_rows(s2_by_seed: list[dict[str, str]], y: dict[str, str], gold: dict[str, set], ids: list[str],
             b: int = metrics.B_MAIN) -> dict:
    """E7-2 (ii): X = S2 (one or three seeds), Y = S0-two or S0-trunc (one decode, CPU cut for S0-trunc)."""
    order_x = [{i: extract.ordered_classes(s[i]) for i in ids} for s in s2_by_seed]
    order_y = {i: extract.ordered_classes(y[i]) for i in ids}
    cols = cmp_columns(order_x, order_y, gold, ids)
    m_x = [sum(len(o[i]) for o in order_x) / len(order_x) for i in ids]
    m_y = [len(order_y[i]) for i in ids]
    return paired_rows(cols, m_x, m_y, b)


# ------------------------------------------------------------------ C05 / C49
def class_verdicts(image: str, units: list[dict], tables: dict[str, dict], op: list) -> dict[str, str]:
    """Verdict of each P-a class of one image under OP* = [tau_acc, tau_rej, families] (§4.2 with E2: a missing
    family score never supports). units: [{cls, qkey}] of the image (vcoco.pa_work)."""
    tau_acc, tau_rej, fams = op
    out = {}
    for u in units:
        scores = {f: tables[f][image][u["qkey"]] for f in fams if u["qkey"] in tables.get(f, {}).get(image, {})}
        out[u["cls"]] = verify.combine(scores, tuple(fams), tau_acc, tau_rej)
    return out


def s0_filter(caption: str, verdicts: dict[str, str]) -> dict:
    """E-B2 with CD-2."""
    sents = sentences(caption)
    per = [extract.ordered_classes(s) for s in sents]
    keep = [s for s, cl in zip(sents, per) if all(verdicts.get(c) == verify.SUPPORTED for c in cl)]
    unprobed = sorted({c for cl in per for c in cl if c not in verdicts})
    removed_unprobed = sum(any(c not in verdicts for c in cl) for cl in per)
    text = caption if len(keep) == len(sents) else " ".join(keep)
    return {"text": text, "n_sentences": len(sents), "n_dropped": len(sents) - len(keep),
            "classes": extract.ordered_classes(text), "unprobed_classes": unprobed,
            "n_dropped_for_unprobed": removed_unprobed}
