"""ERRATUM_O31_7 E7-4 (CODE_NEEDS_E7 C38): the three result-triggered wording rules as computed conditions. Text keys only.

l.400 (E-B6), per tier-1 set, both parts on that set:
  "the budget effect explains most of S2 - S1" holds iff the point S2 - S1 > 0 and, in at least one decomposition,
  the point budget contrast (S2 - A-3 in the first, A-8 - S1 in the second) is at least one half of the point S2 - S1;
  the sentence fires iff that holds and the verifier contrasts' intervals (A-3 - S1 and S2 - A-8) both include 0;
  if the point S2 - S1 is not above 0, the set's key is "no recall gain".
l.436 (E-B7): fires iff the projected P(H2) is below 0.98.
l.533 (E-B8 R-g): report_rows.l533_sentence.
"""
from __future__ import annotations

HALF, P_BAR = 0.5, 0.98


def _includes0(ci) -> bool:
    lo, hi = ci
    return lo == lo and hi == hi and lo <= 0 <= hi


def l400(per_set: dict[str, dict]) -> dict:
    """per_set[set] = {"S2-S1": point, "S2-A3": point, "A8-S1": point, "A3-S1_ci": (lo, hi), "S2-A8_ci": (lo, hi)};
    sets are never pooled."""
    out = {}
    for name, c in per_set.items():
        d = c["S2-S1"]
        if not d > 0:
            out[name] = {"key": "no recall gain", "budget_explains_most": False, "decompositions": []}
            continue
        fired = [k for k in ("S2-A3", "A8-S1") if c[k] >= HALF * d]
        most = bool(fired)
        verifier_null = _includes0(c["A3-S1_ci"]) and _includes0(c["S2-A8_ci"])
        out[name] = {"key": "recall gain from the budget rule" if most and verifier_null else None,
                     "budget_explains_most": most, "decompositions": fired, "verifier_intervals_include_0": verifier_null}
    return out


def l436(p_h2: float | None) -> dict:
    if p_h2 is None:
        return {"fires": None, "reason": "P(H2) not identified"}
    return {"fires": p_h2 < P_BAR, "P_H2": p_h2}
