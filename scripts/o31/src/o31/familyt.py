"""Family T of ERRATUM_O31_5 E-B1 (CODE_NEEDS C04): T-1 to T-3 from tier-2 columns, T-4 from C24; Holm over exactly
four members at alpha 0.05, separate from the registered secondary family (metrics.secondary is not called or changed).

boot() is the shared-matrix paired image bootstrap of G-4 / ERRATUM_O31_1 E9 (metrics.index_chunks, B = 10,000, seed
20261127) for any statistic of column sums; an undefined replicate is NaN and counts on the null side (metrics.p_null).
"""
from __future__ import annotations

import numpy as np

from . import metrics

MEMBERS = ("T-1", "T-2", "T-3", "T-4")
COMPUTED, NOT_RUN, NOT_IDENTIFIED = "COMPUTED", "NOT RUN", "NOT_IDENTIFIED"


def boot(cols: dict, stat, b: int = metrics.B_MAIN, seed: int = metrics.SEED_MAIN) -> tuple[dict, dict]:
    """(point, {name: replicates}) of stat(column sums), one shared index matrix; cols gains n (ones)."""
    n = len(next(iter(cols.values())))
    cols = {**{k: np.asarray(v, float) for k, v in cols.items()}, "n": np.ones(n)}
    point = {k: float(v) for k, v in stat({k: v.sum() for k, v in cols.items()}).items()}
    reps: dict = {k: [] for k in point}
    for idx in metrics.index_chunks(n, b, seed):
        st = stat({k: v[idx].sum(axis=1) for k, v in cols.items()})
        for k in point:
            reps[k].append(np.asarray(st[k], float))
    return point, {k: np.concatenate(v) for k, v in reps.items()}


def t_stats(S: dict) -> dict:
    """Columns (per image, seed-averaged where a system has three seeds, S0 paired per E12 form):
    cmp_x, cmp_y, cmp_k (CMP of S2 against S0, C03); g (|G|); tp_S2, fp_S2, tp_tr, fp_tr (S0-trunc), tp_two, fp_two."""
    R = lambda tp: 100 * metrics._ratio(S[tp], S["g"])  # noqa: E731
    h = lambda fp: metrics._ratio(S[fp], S["n"])  # noqa: E731
    return {"T1.d": 100 * metrics._ratio(S["cmp_x"], S["cmp_k"]) - 100 * metrics._ratio(S["cmp_y"], S["cmp_k"]),
            "T2.dR": R("tp_S2") - R("tp_tr"), "T2.dh": h("fp_S2") - h("fp_tr"),
            "T3.dR": R("tp_S2") - R("tp_two"), "T3.dh": h("fp_S2") - h("fp_two")}


def t_pvalues(reps: dict) -> dict:
    """T-1: null CMP_S2 - CMP_S0 <= 0. T-2 / T-3 (dominance): p = max(p_R, p_h), nulls dR <= 0 and dh >= 0."""
    return {"T-1": metrics.p_null(reps["T1.d"], 0.0, "le"),
            "T-2": max(metrics.p_null(reps["T2.dR"], 0.0, "le"), metrics.p_null(reps["T2.dh"], 0.0, "ge")),
            "T-3": max(metrics.p_null(reps["T3.dR"], 0.0, "le"), metrics.p_null(reps["T3.dh"], 0.0, "ge"))}


def family_T(members: dict) -> dict:
    """members: {T-k: {"label": COMPUTED | NOT RUN | NOT_IDENTIFIED, "p": float}} for exactly the four members.
    A member that is not COMPUTED enters Holm with p = 1 (the family size stays four); PASS iff COMPUTED and the
    Holm-adjusted p < 0.05."""
    if set(members) != set(MEMBERS):
        raise SystemExit(f"REFUSED family T has exactly the members {MEMBERS}")
    p = {k: (members[k]["p"] if members[k]["label"] == COMPUTED else 1.0) for k in MEMBERS}
    adj = metrics.holm(p)
    out = {}
    for k in MEMBERS:
        lab = members[k]["label"]
        out[k] = {"label": lab, "p": p[k], "p_holm": adj[k],
                  "verdict": ("PASS" if adj[k] < metrics.ALPHA else "FAIL") if lab == COMPUTED else lab}
    return out


def t4_member(t4res: dict) -> dict:
    """C24's output as a member: its label and p (p = 1 for NOT RUN / NOT_IDENTIFIED, E4-7)."""
    lab = t4res["label"]
    if lab not in (COMPUTED, NOT_RUN, NOT_IDENTIFIED):
        raise SystemExit(f"REFUSED T-4 label {lab!r}")
    return {"label": lab, "p": t4res["p"]}


def report(point: dict, reps: dict, members: dict) -> dict:
    """The registered secondary family (metrics.secondary, unchanged) and family T side by side; neither enters the
    other's Holm set."""
    return {"secondary": metrics.secondary(point, reps), "T": family_T(members)}
