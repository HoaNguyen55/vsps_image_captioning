"""XLING-AGREE decision, round 2 (PILOT_PREREG.md section 6; ruling CC-545 X4, X7), from result.json only. Numbers fixed
before any run. K1 and G-b read the coverage-adjusted rate c_H*(vp) = c_H(vp) x c_R(en) / c_R(vp); the raw d_lang is
reported and never decides. A GO is labelled "train-split images".

    python3 -I -B -m xling.decide RUN/result.json RUN/decision.json

Both decision rows ("all" and "filtered") decide: a GO condition holds only if it holds in both; a KILL condition
fires if it holds in either. A condition on an UNDEFINED quantity is not met and does not fire. Outcome: NOT_RUN,
KILL, GO or HOLD. The FOUNDATIONS predictions are printed beside it and decide nothing (K1 is the contradicting result).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROWS = ("all", "filtered")
PREDICTIONS = [("c_R_en", 0.70, 0.85), ("c_H_en", 0.35, 0.55), ("e", 0.02, 0.05), ("pi_V", 0.4, 0.7),
               ("d_sep", 0.10, None), ("d_lang", 0.05, None), ("d_lang_adj", 0.05, None), ("d_lang_min", 0.05, None)]
GO_LABEL = "train-split images"  # CC-545 X7: a full study confirms on images outside COCO train


def _v(r, k):
    return r["point"].get(k)


def kills(r: dict) -> list[str]:
    out = []
    ch_en, ch_adj, d_sep, d_cov = _v(r, "c_H_en"), _v(r, "c_H_vp_adj"), _v(r, "d_sep"), _v(r, "d_cov")
    if ch_en is not None and ch_adj is not None and ch_en >= ch_adj - 0.02:
        out.append("K1 c_H(en) >= c_H*(vp) - 0.02 (no cross-lingual advantage at adjusted coverage; the contradicting result)")
    if d_sep is not None and d_sep < 0.05:
        out.append("K2 c_R(en) - c_H(en) < 0.05 (no separation)")
    if d_cov is not None and abs(d_cov) > 0.20:
        out.append("K3 |c_R(vp) - c_R(en)| > 0.20 (coverage mismatch)")
    return out


def go(r: dict) -> list[str]:
    """The GO conditions that FAIL in this row (empty = all hold)."""
    fail = []
    ci = r["ci95"]
    d_sep, d_adj, d_cov = _v(r, "d_sep"), _v(r, "d_lang_adj"), _v(r, "d_cov")
    if d_sep is None or d_sep < 0.10 or ci.get("d_sep") is None or ci["d_sep"][0] <= 0:
        fail.append("G-a c_R(en) - c_H(en) >= 0.10 with CI lower bound > 0")
    if d_adj is None or d_adj < 0.05 or ci.get("d_lang_adj") is None or ci["d_lang_adj"][0] <= 0:
        fail.append("G-b c_H*(vp) - c_H(en) >= 0.05 with CI lower bound > 0")
    d_min = _v(r, "d_lang_min")  # CC-547: G-b must also hold under the odds-ratio and risk-difference adjustments
    if d_min is None or d_min < 0.05 or ci.get("d_lang_min") is None or ci["d_lang_min"][0] <= 0:
        fail.append("G-b2 min(proportional, odds-ratio, risk-difference adjusted c_H(vp)) - c_H(en) >= 0.05 "
                    "with CI lower bound > 0 (CC-547)")
    if d_cov is None or abs(d_cov) > 0.10:
        fail.append("G-c |c_R(vp) - c_R(en)| <= 0.10")
    return fail


def decide(res: dict) -> dict:
    if res.get("status") != "SCORED":
        return {"outcome": "NOT_RUN", "reason": f"{res.get('coco_images_scored', 0)} COCO images complete in all three arms "
                                                  f"(minimum 2,000)"}
    k = {row: kills(res["rows"][row]) for row in ROWS}
    g = {row: go(res["rows"][row]) for row in ROWS}
    if any(k.values()):
        outcome = "KILL"
    elif not any(g.values()):
        outcome = "GO"
    else:
        outcome = "HOLD"
    r = res["rows"]["all"]["point"]
    pred = [{"quantity": q, "predicted": [lo, hi], "observed": r.get(q),
             "inside": None if r.get(q) is None else (r[q] >= lo and (hi is None or r[q] <= hi))} for q, lo, hi in PREDICTIONS]
    en_pi = r.get("EN_pi_V")
    pred.append({"quantity": "EN_pi_V > pi_V (English arm more vision-side)", "observed": [en_pi, r.get("pi_V")],
                 "inside": None if en_pi is None or r.get("pi_V") is None else en_pi > r["pi_V"]})
    return {"outcome": outcome, "label": GO_LABEL if outcome == "GO" else None, "reported_never_decides":
            {row: _v(res["rows"][row], "d_lang") for row in ROWS},
            "kill_conditions": k, "go_conditions_failed": g, "foundations_predictions": pred,
            "note": "HOLD goes to the investigator; no second night without his ruling."}


def main(argv=None) -> int:
    argv = argv or sys.argv[1:]
    res = json.loads(Path(argv[0]).read_text())
    d = decide(res)
    Path(argv[1]).write_text(json.dumps(d, indent=1) + "\n")
    print(d["outcome"] + (f" ({d['label']})" if d.get("label") else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
