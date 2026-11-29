"""ERRATUM_O31_6 E6-4 O1 (CODE_NEEDS_E6 C25): the base model's sentence-cut curve, read at each student's recall.
Descriptive: no test, no p-value, no verdict.

J = (1, ..., 12, full). S0 cut at j keeps its first j sentences (controls.truncate, E-B1 rule); mentions are extracted
again from the cut text. R = 100 sum TP / sum |G|, h = sum FP / N (§5). A segment is a pair of consecutive grid
entries (u, v); it brackets R_X if min(R_u, R_v) <= R_X <= max(R_u, R_v); its value is the linear interpolation, or
min(h_u, h_v) when R_u = R_v; h_ref = the smallest value over the bracketing segments; the reported segment is the
first in J order that attains it. No bracketing segment: "out of range, below" / "out of range, above", with no
Delta h. Interval: the shared image matrix of the set (B 10,000, seed 20261127); every replicate recomputes the whole
curve, R_X, h_X and h_ref; a replicate with no bracketing segment is undefined, counted and left out (E9's CI).
The OP_25 and OP_75 rows need ops5.json IDENTIFIED (points.require_identified's sidecar and result checks).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from . import controls, extract, metrics

J = tuple(range(1, 13)) + ("full",)
TIER1_SYSTEMS = ("S1", "S2", "A-1", "OP_25", "OP_75")


def cut(caption: str, j) -> str:
    return caption if j == "full" else controls.truncate(caption, j)


def columns(s0: dict[str, str], gold: dict[str, set], ids: list[str]) -> dict:
    """Per image and grid entry: tp and fp of S0 cut there (mentions re-extracted on the cut text); g = |G|."""
    tp = np.zeros((len(ids), len(J)))
    fp = np.zeros((len(ids), len(J)))
    memo: dict = {}
    for a, i in enumerate(ids):
        for b, j in enumerate(J):
            t = cut(s0[i], j)
            if t not in memo:
                memo[t] = set(extract.ordered_classes(t))
            m = memo[t]
            tp[a, b], fp[a, b] = len(m & gold[i]), len(m - gold[i])
    return {"tp": tp, "fp": fp, "g": np.asarray([len(gold[i]) for i in ids], float),
            "n_over_12": sum(len(controls.sentences(s0[i])) > 12 for i in ids)}


def student_cols(captions_by_seed: list[dict[str, str]], gold: dict[str, set], ids: list[str]) -> dict:
    """tp, fp per image, the mean over the seeds given (one seed at tier 1)."""
    per = [[metrics.counts(set(extract.ordered_classes(c[i])), gold[i]) for i in ids] for c in captions_by_seed]
    return {k: np.mean([[r[k] for r in p] for p in per], axis=0) for k in ("tp", "fp")}


def h_ref(R: np.ndarray, h: np.ndarray, rx: np.ndarray):
    """R, h: (..., len(J)); rx: (...). Returns (h_ref, first attaining segment index or -1, below, above)."""
    best = np.full(rx.shape, np.inf)
    seg = np.full(rx.shape, -1)
    for s in range(len(J) - 1):
        ru, rv, hu, hv = R[..., s], R[..., s + 1], h[..., s], h[..., s + 1]
        br = (np.minimum(ru, rv) <= rx) & (rx <= np.maximum(ru, rv))
        with np.errstate(divide="ignore", invalid="ignore"):
            val = np.where(ru != rv, hu + (rx - ru) * (hv - hu) / np.where(ru != rv, rv - ru, 1), np.minimum(hu, hv))
        better = br & (val < best)
        best = np.where(better, val, best)
        seg = np.where(better, s, seg)
    found = seg >= 0
    return np.where(found, best, np.nan), seg, rx < R.min(axis=-1), rx > R.max(axis=-1)


def _stats(tp, fp, g, n, stp, sfp):
    R = 100 * metrics._ratio(tp, g[..., None])
    h = fp / n[..., None]
    rx = 100 * metrics._ratio(stp, g)
    hx = sfp / n
    return R, h, rx, hx


def o1_row(curve: dict, stu: dict, b: int = metrics.B_MAIN, seed: int = metrics.SEED_MAIN) -> dict:
    tp, fp, g = curve["tp"], curve["fp"], curve["g"]
    n = len(g)
    R, h, rx, hx = _stats(tp.sum(0), fp.sum(0), np.asarray(g.sum()), np.asarray(float(n)), stu["tp"].sum(), stu["fp"].sum())
    ref, seg, below, above = h_ref(R, h, np.asarray(rx))
    cpc = (tp + fp).sum(0) / n  # distinct classes per caption: every extracted class is a TP or an FP
    out = {"curve": [{"j": j, "R": float(R[k]), "h": float(h[k]), "classes_per_caption": float(cpc[k]),
                      "words_per_caption": "not computed (OPEN.txt B6)"} for k, j in enumerate(J)], "R_X": float(rx),
           "h_X": float(hx), "n_over_12": curve["n_over_12"]}
    if int(seg) < 0:
        out.update(label="out of range, below" if bool(below) else "out of range, above",
                   R_range=[float(R.min()), float(R.max())])
        return out
    dh = []
    for idx in metrics.index_chunks(n, b, seed):
        Rb, hb, rxb, hxb = _stats(tp[idx].sum(1), fp[idx].sum(1), g[idx].sum(1), np.full(len(idx), float(n)),
                                  stu["tp"][idx].sum(1), stu["fp"][idx].sum(1))
        rb, _s, _b, _a = h_ref(Rb, hb, rxb)
        dh.append(hxb - rb)
    lo, hi, und = metrics.ci(np.concatenate(dh))
    out.update(label="in range", h_ref=float(ref), delta_h=float(hx - ref), ci95=[lo, hi], undefined=und,
               segment=[J[int(seg)], J[int(seg) + 1]])
    return out


def allowed(system: str, ops5_path: Path | None) -> None:
    """O1's student list at tier 1; OP_25 / OP_75 only with ops5.json IDENTIFIED (equal to its sidecar)."""
    if system not in TIER1_SYSTEMS:
        raise SystemExit(f"REFUSED {system} is not an O1 student at tier 1")
    if system in ("OP_25", "OP_75"):
        import hashlib

        if ops5_path is None:
            raise SystemExit("REFUSED the OP_25 and OP_75 rows need ops5.json")
        side = Path(str(ops5_path) + ".sha256").read_text().split()
        if not side or side[0] != hashlib.sha256(Path(ops5_path).read_bytes()).hexdigest() \
                or json.loads(Path(ops5_path).read_text()).get("result") != "IDENTIFIED":
            raise SystemExit("REFUSED ops5.json does not say IDENTIFIED: no OP_25 or OP_75 row (O1)")
