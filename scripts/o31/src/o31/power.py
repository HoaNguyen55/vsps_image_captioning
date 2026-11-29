"""E-B7 power reading for H2 (CODE_NEEDS C14) with ERRATUM_O31_7 CD-3 (C50), and E7-9's reading for H1 and the
joint gate (C40). Advisory: no code path reads its output, and it starts, stops or waives nothing.

PR-0 (no data): P(H2) = Phi(-delta / SE - 1.96); P >= 0.98 needs delta <= -(z_0.98 + 1.96) SE; FAIR's h_S0 0.45 and
h_S1 0.17 give D = h_S2 - 0.24, so the largest h_S2 is 0.24 + delta_max.
PR-1 (G3 read; UIT-ViIC 231, seed-42 S0, S1, S2, COCO-80 instance gold only): D-hat; SE_231 = the standard deviation
of the 10,000 replicate values of D with B - 1 in the denominator (CD-3); any undefined replicate of D makes PR-1
NOT_IDENTIFIED with its count; SE_4224 = SE_231 x sqrt(231 / 4224); P(H2) = Phi(-D-hat / SE_4224 - 1.96); the
largest h_S2 for P(H2) >= 0.98; rho-hat with the interval that leaves out R_S0 - R_S1 <= 0 replicates (R-a).
PR-0' (E7-9): rho needed for P(H1) = 0.98 and 0.99 at SE_rho 0.02 to 0.05, R_S2 = 45.9 + 17.4 rho.
PR-1' (E7-9): rho-hat; SE_231 = the standard deviation (B_def - 1) of rho over its defined replicates; P(H1) =
Phi((rho-hat - 0.5) / SE_4224); the bounds max(0, P(H1) + P(H2) - 1) <= P(H1 and H2) <= min(P(H1), P(H2));
NOT_IDENTIFIED if R-hat_S0 - R-hat_S1 < 2.0.
"""
from __future__ import annotations

import math
from statistics import NormalDist

import numpy as np

from . import metrics

Z_H2, P_TARGET, P_HIGH, RHO_BAR = 1.96, 0.98, 0.99, 0.50
FAIR_H = {"S0": 0.45, "S1": 0.17}  # O1
FAIR_R = {"S0": 63.3, "S1": 45.9}  # PREREG l.64 (instances union references)
PR0_SE = (0.005, 0.0075, 0.010, 0.015, 0.020)
PR0P_SE = (0.02, 0.03, 0.04, 0.05)
N_231, N_4224 = 231, 4224
SE_DDOF = 1  # CD-3 and E7-9: B - 1 in the denominator
_N = NormalDist()


def p_h2(delta: float, se: float) -> float:
    return _N.cdf(-delta / se - Z_H2)


def delta_max(se: float) -> float:
    """Largest true D with P(H2) >= 0.98."""
    return -(_N.inv_cdf(P_TARGET) + Z_H2) * se


def largest_h_s2(h_s0: float, h_s1: float, se: float) -> float:
    return h_s1 + metrics.MARGIN_H2 * (h_s0 - h_s1) + delta_max(se)


def pr0() -> list[dict]:
    return [{"se": se, "required_D": delta_max(se), "largest_h_S2": largest_h_s2(FAIR_H["S0"], FAIR_H["S1"], se)}
            for se in PR0_SE]


def pr0_prime() -> list[dict]:
    """E7-9 PR-0': rho and R_S2 needed for a point-bar share of 0.98 and 0.99."""
    out = []
    for se in PR0P_SE:
        row = {"se_rho": se}
        for p, tag in ((P_TARGET, "98"), (P_HIGH, "99")):
            rho = RHO_BAR + _N.inv_cdf(p) * se
            row[f"rho_{tag}"], row[f"R_S2_{tag}"] = rho, FAIR_R["S1"] + (FAIR_R["S0"] - FAIR_R["S1"]) * rho
        out.append(row)
    return out


def project(se_231: float) -> float:
    return se_231 * math.sqrt(N_231 / N_4224)


def rho_interval(reps: dict, lang: str = "vi") -> dict:
    """R-a: percentile CI of rho over replicates with R_S0 - R_S1 > 0; the others are left out and counted."""
    rho = np.where(reps[f"{lang}.gap01"] > 0, reps[f"{lang}.rho"], np.nan)
    lo, hi, und = metrics.ci(rho)
    return {"ci95": [lo, hi], "undefined": und, "B": len(rho), "defined": rho[~np.isnan(rho)]}


def pr1(cols: dict, b: int = metrics.B_MAIN, seed: int = metrics.SEED_MAIN) -> dict:
    """cols: tp_k, g_k, fp_k for k = S0, S1, S2 on UIT-ViIC 231 (seed 42) with instance gold (g3read gold_form
    "instances"), in the list order of the shared index matrix."""
    if cols.get("gold_form") != "instances":
        raise SystemExit("REFUSED PR-1 uses COCO-80 instance gold only (E-B7)")
    keep = {k: np.asarray(cols[k], float) for k in (f"{a}_{s}" for s in ("S0", "S1", "S2") for a in ("tp", "g", "fp"))}
    n = len(keep["fp_S0"])
    if n != N_231:
        raise SystemExit(f"REFUSED PR-1 reads the {N_231} UIT-ViIC test images")
    point, reps = metrics.bootstrap(keep, b, seed)
    h = {s: float(keep[f"fp_{s}"].sum()) / n for s in ("S0", "S1", "S2")}
    ra = rho_interval(reps)
    out = {"label": "advisory (E-B7, E7-9); no code path reads it", "gold": "COCO-80 instances only",
           "D_hat": point["vi.D"], "h_hat": h, "rho_hat": point["vi.rho"], "gap_hat": point["vi.gap01"],
           "rho_ci95": ra["ci95"], "rho_undefined": ra["undefined"], "B": b}
    und_d = int(np.isnan(reps["vi.D"]).sum())
    if und_d:
        out.update(H2="NOT_IDENTIFIED", D_undefined=und_d)
    else:
        se231 = float(np.std(reps["vi.D"], ddof=SE_DDOF))
        se4224 = project(se231)
    if not und_d and se231 == 0:
        out.update(H2="NOT_IDENTIFIED", D_undefined=0, SE_231=0.0, reason="SE_231 = 0: P(H2) is undefined (OPEN B5)")
    elif not und_d:
        out.update(H2="IDENTIFIED", D_undefined=0, SE_231=se231, SE_4224=se4224, P_H2=p_h2(point["vi.D"], se4224),
                   P_H2_below_098=p_h2(point["vi.D"], se4224) < P_TARGET,
                   largest_h_S2=largest_h_s2(h["S0"], h["S1"], se4224))
    out["H1"] = pr1_h1(point, ra)
    out["joint"] = joint_bounds(out["H1"].get("P_H1"), out.get("P_H2"))
    return out


def pr1_h1(point: dict, ra: dict) -> dict:
    """E7-9 PR-1': P(H1) by the point bar; NOT_IDENTIFIED when the gap is under 2.0 or rho has under two defined
    replicates."""
    if not point["vi.gap01"] >= metrics.GAP_MIN:
        return {"H1": "NOT_IDENTIFIED", "reason": "R_S0 - R_S1 < 2.0 on the 231"}
    d = ra["defined"]
    if len(d) < 2:
        return {"H1": "NOT_IDENTIFIED", "reason": "fewer than two defined replicates of rho"}
    se231 = float(np.std(d, ddof=SE_DDOF))
    se4224 = project(se231)
    if se231 == 0:
        return {"H1": "NOT_IDENTIFIED", "reason": "SE_231 of rho = 0: P(H1) is undefined (OPEN B5)"}
    return {"H1": "IDENTIFIED", "SE_231": se231, "SE_4224": se4224, "rho_undefined": ra["undefined"],
            "P_H1": _N.cdf((point["vi.rho"] - RHO_BAR) / se4224)}


def joint_bounds(p1: float | None, p2: float | None) -> dict:
    if p1 is None or p2 is None:
        return {"bounds": None, "reason": "P(H1) or P(H2) not identified"}
    lo, hi = max(0.0, p1 + p2 - 1), min(p1, p2)
    return {"bounds": [lo, hi], "upper_below_098": hi < P_TARGET}
