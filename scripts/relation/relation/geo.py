"""Region evidence: the scouting's C1 geometry rule, the fusion's box features, and the noise model of the own boxes.

Boxes are COCO [x, y, w, h] in original pixels. Offsets are in units of the pair's mean box width (dx) or height (dy),
as oracle_geometry_dev.py; margin K = 0.25. The rule has no REJECTED branch for "on" and none at all for proximity.
"""
from __future__ import annotations

import math

K = 0.25
AXIS = {"left": "x", "right": "x", "above": "y", "below": "y", "on": "y"}


def offsets(b, c) -> tuple[float, float]:
    (xb, yb, wb, hb), (xc, yc, wc, hc) = b, c
    return ((xb + wb / 2) - (xc + wc / 2)) / ((wb + wc) / 2), ((yb + hb / 2) - (yc + hc / 2)) / ((hb + hc) / 2)


def signed(fam: str, dx: float, dy: float) -> float:
    """Offset in the claimed direction (positive = the claim holds)."""
    return {"left": -dx, "right": dx, "above": -dy, "on": -dy, "below": dy}[fam]


def rule(fam: str, b, c) -> str:
    if fam not in AXIS:
        return "U"
    d = signed(fam, *offsets(b, c))
    if d > K:
        return "S"
    if d < -K and fam != "on":
        return "C"
    return "U"


def gold_state(fam: str, B: list, C: list) -> str:
    """Exists / for-all over the complete COCO instance sets (oracle_geometry_dev.py)."""
    if not B or not C:
        return "U"
    outs = [rule(fam, b, c) for b in B for c in C]
    return "S" if "S" in outs else "C" if all(o == "C" for o in outs) else "U"


def own_state(fam: str, ps: dict, po: dict) -> str:
    """ABSTAIN (U) unless both arguments have exactly one parsed box."""
    if ps["reason"] != "single" or po["reason"] != "single":
        return "U"
    return rule(fam, ps["boxes"][0], po["boxes"][0])


def iou(a, b) -> float:
    ix = max(0.0, min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1]))
    inter = ix * iy
    union = a[2] * a[3] + b[2] * b[3] - inter
    return inter / union if union > 0 else 0.0


def features(fam: str, bs: list, bo: list) -> list[float]:
    """[has_geo, signed offset, |offset|, horizontal overlap, vertical overlap, kappa_s, kappa_o, n_s, n_o]."""
    ns, no = min(len(bs), 3), min(len(bo), 3)
    if len(bs) != 1 or len(bo) != 1 or fam not in AXIS:
        return [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, float(ns), float(no)]
    b, c = bs[0], bo[0]
    d = signed(fam, *offsets(b, c))
    ox = max(0.0, min(b[0] + b[2], c[0] + c[2]) - max(b[0], c[0]))
    oy = max(0.0, min(b[1] + b[3], c[1] + c[3]) - max(b[1], c[1]))
    inter = ox * oy
    return [1.0, d, abs(d), ox / max(min(b[2], c[2]), 1e-9), oy / max(min(b[3], c[3]), 1e-9),
            inter / max(b[2] * b[3], 1e-9), inter / max(c[2] * c[3], 1e-9), float(ns), float(no)]


def _mad_sd(v: list[float]) -> float:
    v = sorted(v)
    if not v:
        return float("nan")
    med = v[len(v) // 2] if len(v) % 2 else (v[len(v) // 2 - 1] + v[len(v) // 2]) / 2
    dev = sorted(abs(x - med) for x in v)
    mad = dev[len(dev) // 2] if len(dev) % 2 else (dev[len(dev) // 2 - 1] + dev[len(dev) // 2]) / 2
    return 1.4826 * mad


def noise(calls: list[tuple[dict, list]]) -> dict:
    """calls = [(own parse, gold instance boxes)] for (image, class) pairs whose gold has exactly one instance.
    sigma = robust SD of the own-box centre error in units of the gold box size, on boxes with IoU >= 0.5;
    g_eff = share of single own boxes with IoU < 0.5; q = share of gross outcomes (IoU < 0.5 or no single box) that
    the rule catches as ABSTAIN."""
    ex, ey, single, gross, abstain = [], [], 0, 0, 0
    for parse, gold in calls:
        if len(gold) != 1:
            continue
        if parse["reason"] != "single":
            abstain += 1
            continue
        single += 1
        o, g = parse["boxes"][0], gold[0]
        if iou(o, g) < 0.5:
            gross += 1
            continue
        ex.append(((o[0] + o[2] / 2) - (g[0] + g[2] / 2)) / g[2])
        ey.append(((o[1] + o[3] / 2) - (g[1] + g[3] / 2)) / g[3])
    return {"sigma_x": _mad_sd(ex), "sigma_y": _mad_sd(ey), "g_eff": gross / single if single else float("nan"),
            "q": abstain / (abstain + gross) if abstain + gross else float("nan"),
            "n_single": single, "n_gross": gross, "n_abstain": abstain}


def predicted_acc(g: float, acc_gold: float) -> float:
    """FOUNDATIONS.md (b)2: both boxes good with (1 - g)^2, else a near-random sign."""
    both = (1 - g) ** 2
    return both * acc_gold + (1 - both) * 0.5


def p_geo(d: float | None, sigma: float, g: float, plateau: float) -> float:
    """FOUNDATIONS.md (e): P(the stated relation holds | measured offset, measured noise); 0.5 without own geometry."""
    if d is None or not (sigma > 0):
        return 0.5
    phi = 0.5 * (1 + math.erf(d / (math.sqrt(2) * sigma) / math.sqrt(2)))
    both = (1 - g) ** 2
    return both * (plateau * phi + (1 - plateau) * (1 - phi)) + (1 - both) * 0.5
