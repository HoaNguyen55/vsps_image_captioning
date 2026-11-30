"""Family TH, quantity T1 (ERRATUM_O31_TH TH-0, TH-1, TH-4): pure functions, no file paths, no I/O.

T1-only build under ruling CC-560 ruling 3 (c): strata, pools, stage_ratio, boot, holm, and the T1 status rule.
The run code's functions (rescap.chair.objects_in, recall_funnel.stage_texts, o31.metrics) are passed in or imported
from the package that th_driver.load_o31() put on sys.path after its sha checks; nothing here is copied from them.
"""
from __future__ import annotations

import numpy as np

# TH-0 / TH-1 / TH-7 constants, fixed by the registered text (never options).
B, SEED = 10_000, 20261130
FLOOR_RARE = 200          # TH-1: NOT ASSESSABLE iff sum_i |P_S2,i & G_i & L_rare| < 200
UNDEF_MAX = 0.10          # TH-0: undefined replicates > 10 % of B -> NOT ASSESSABLE
MARGIN = 0.0              # TH-1
ALPHA = 0.05              # TH-4
FAMILY = ("T1", "T2", "T3")
STRATA = ("freq", "mid", "rare")

SUPPORTED, REFUTED, INCONCLUSIVE = "SUPPORTED", "REFUTED", "INCONCLUSIVE"
NA_OPSTAR, NA_REPRO, NA_FLOOR, NA_DEN, NA_UNDEF = "NA_OPSTAR", "NA_REPRO", "NA_FLOOR", "NA_DEN", "NA_UNDEF"
NA_K0 = "NOT ASSESSABLE: K0 FAIL, no G3 decode"  # CC-560 ruling 3 (b), (c): T2, T3, theta and read


def mentions(texts, objects_in) -> set:
    """M over a list of texts: the union of set(objects_in(u)) (TH-0; no canonical map, no hypernyms)."""
    return set().union(*[set(objects_in(u)) for u in texts])


def gold(records, objects_in) -> list[set]:
    """G_i = union of M(r) over reference_captions(i), as gate.store_funnel."""
    return [mentions(r["reference_captions"], objects_in) for r in records]


def pools(records, objects_in, stage_texts) -> tuple[list[set], list[set]]:
    """(P_ai, V_ai) of the records the store builder receives (after person_uncap): recall_funnel's
    `all_props` and `supported` stages."""
    P, V = [], []
    for r in records:
        st = stage_texts(r, "")
        P.append(mentions(st["all_props"], objects_in))
        V.append(mentions(st["supported"], objects_in))
    return P, V


def class_counts(G: list[set]) -> dict:
    """n_c = #{i : c in G_i}."""
    n: dict = {}
    for g in G:
        for c in g:
            n[c] = n.get(c, 0) + 1
    return n


def strata(n_c: dict, lexicon: list) -> dict:
    """TH-0: classes with n_c >= 1 ordered by n_c descending (ties: lexicon order); F_c = cumulative share up to and
    including c; freq F_c <= 0.50, mid 0.50 < F_c <= 0.80, rare F_c > 0.80. Exact integer comparisons."""
    pos = {c: k for k, c in enumerate(lexicon)}
    unknown = set(n_c) - set(pos)
    if unknown:
        raise ValueError(f"{len(unknown)} classes outside the lexicon")
    order = sorted((c for c in n_c if n_c[c] >= 1), key=lambda c: (-n_c[c], pos[c]))
    tot = sum(n_c[c] for c in order)
    out, cum = {}, 0
    for c in order:
        cum += n_c[c]
        out[c] = "freq" if 2 * cum <= tot else "mid" if 5 * cum <= 4 * tot else "rare"
    return out


def stage_cols(P: list[set], V: list[set], G: list[set], strat: dict) -> dict:
    """Per-record columns num_g = |V_i & G_i & L_g|, den_g = |P_i & G_i & L_g| (int64)."""
    cols = {f"{k}_{g}": np.zeros(len(G), np.int64) for k in ("num", "den") for g in STRATA}
    for i, (p, v, g) in enumerate(zip(P, V, G)):
        for c in p & g:
            if c in strat:
                cols[f"den_{strat[c]}"][i] += 1
                if c in v:
                    cols[f"num_{strat[c]}"][i] += 1
    return cols


def stage_ratio(num, den) -> float:
    """psi = sum num / sum den (a ratio of sums); NaN when the denominator is 0."""
    d = int(np.sum(den))
    return float(np.sum(num)) / d if d else float("nan")


def delta_psi(cols: dict) -> float:
    return stage_ratio(cols["num_freq"], cols["den_freq"]) - stage_ratio(cols["num_rare"], cols["den_rare"])


def boot(arms: dict, b: int = B, seed: int = SEED) -> dict:
    """{arm: replicate array of delta psi}. Unit: the record, one shared index matrix for every arm
    (metrics.index_chunks: numpy default_rng(seed), drawn in row chunks). Undefined replicate -> NaN."""
    from o31 import metrics

    n = {len(c["den_rare"]) for c in arms.values()}
    if len(n) != 1:
        raise ValueError("arms differ in record count")
    reps: dict = {a: [] for a in arms}
    for idx in metrics.index_chunks(n.pop(), b, seed):
        for a, c in arms.items():
            s = {k: v[idx].sum(axis=1) for k, v in c.items()}
            reps[a].append(metrics._ratio(s["num_freq"], s["den_freq"]) - metrics._ratio(s["num_rare"], s["den_rare"]))
    return {a: np.concatenate(v) for a, v in reps.items()}


def interval(rep) -> dict:
    """Percentile 95 % interval over defined replicates and the undefined count (metrics.ci); one-sided p for the
    null delta psi <= 0 with undefined replicates on the null side (metrics.p_null, side 'le')."""
    from o31 import metrics

    lo, hi, und = metrics.ci(rep)
    return {"lo": lo, "hi": hi, "n_undefined": und, "p_one_sided": metrics.p_null(rep, MARGIN, "le")}


def t1_status(op_star_ok: bool, repro_s2_ok: bool, floor_sum: int | None, den_ok: bool | None,
              n_undefined: int | None, b: int = B) -> str | None:
    """The NOT ASSESSABLE cause of T1 (TH-0, TH-1), or None. Checked in this order."""
    if not op_star_ok:
        return NA_OPSTAR
    if not repro_s2_ok:
        return NA_REPRO
    if floor_sum < FLOOR_RARE:
        return NA_FLOOR
    if not den_ok:
        return NA_DEN
    if n_undefined is not None and n_undefined > UNDEF_MAX * b:
        return NA_UNDEF
    return None


def t1_reading(lo: float, hi: float) -> str:
    """TH-1 (margin 0): SUPPORTED iff lower bound > 0; REFUTED iff upper bound < 0; else INCONCLUSIVE."""
    if lo > MARGIN:
        return SUPPORTED
    if hi < MARGIN:
        return REFUTED
    return INCONCLUSIVE


def holm(p: dict) -> dict:
    """Holm within TH (metrics.holm: step-down, cumulative max, capped at 1)."""
    from o31 import metrics

    return metrics.holm(p)


def family(p_t1: float | None, t1_label: str) -> dict:
    """TH-4 with CC-560 ruling 3 (b): T2 and T3 are NOT ASSESSABLE and enter with p = 1; T1 enters with its
    one-sided p, or p = 1 when it is NOT ASSESSABLE (p_t1 None)."""
    p = {"T1": 1.0 if p_t1 is None else float(p_t1), "T2": 1.0, "T3": 1.0}
    return {"name": "TH", "alpha": ALPHA, "p": p, "holm_adjusted": holm(p),
            "reading": {"T1": t1_label, "T2": NA_K0, "T3": NA_K0}}
