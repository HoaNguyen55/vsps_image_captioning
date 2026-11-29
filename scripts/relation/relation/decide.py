"""RELATION decision (PILOT_PREREG.md section 5), from result.json only. Numbers fixed before any run.

    python3 -I -B -m relation.decide RUN/result.json RUN/decision.json

Outcomes: NOT_RUN, KILL, INCONCLUSIVE or GO; MEASUREMENT_ONLY on the fallback pool. Any KILL condition gives KILL. Without a KILL, an UNDEFINED tercile
ratio, or a failed G3 or G4, gives INCONCLUSIVE. The NOISE-CAL claim is read beside the outcome and is no GO route.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

LANGS = ("en", "vi")


def _lo(ci):
    return None if ci is None else ci[0]


def decide(res: dict) -> dict:
    if res.get("status") != "SCORED":
        return {"outcome": "NOT_RUN", "reason": "grounding or every probe job incomplete"}
    s = res["stronger"]
    V = res["by_verifier"]
    st = {lang: V[s][lang] for lang in LANGS}
    kill, inconc, notes = [], [], []
    if all(V[f][lang]["DR85"]["W1"] == 0 and V[f][lang]["DR85"]["fusion"] == 0 for f in V for lang in LANGS):
        kill.append("no verifier reaches 85 % accuracy (every DR@85 of W1 and fusion is 0)")
    for lang in LANGS:
        r = st[lang]
        lo = _lo(r["H_ci95"])
        if not (r["H"] >= 0.05 and lo is not None and lo > 0):
            kill.append(f"G1 fails ({lang}): H = {r['H']:.3f}, CI lower {lo}")
        if r["H"] < 0.03:
            kill.append(f"pivot ({lang}): H point estimate below +3 points")
        if not r["DR85"]["W1"] < 0.85:
            kill.append(f"G2 fails ({lang}): DR@85(W1) = {r['DR85']['W1']:.3f} >= 0.85")
        lo = _lo(r["H_geo_ci95"])
        if not (r["H_geo"] >= 0.03 and lo is not None and lo > 0):
            kill.append(f"G5 fails ({lang}): H_geo = {r['H_geo']:.3f}, CI lower {lo}")
        a_f, a_w = r["ACC85"]["fusion"], r["ACC85"]["W1"]
        if a_f is None or (a_w is not None and a_f < a_w - 0.01):
            kill.append(f"G6 fails ({lang}): fusion ACC {a_f} vs W1 ACC {a_w}")
        c = r["complementarity"]["R_own"]
        if not (c["share_decided_correctly"] is not None and c["share_decided_correctly"] >= 0.20
                and c["acc_among_decisions"] is not None and c["acc_among_decisions"] >= 0.80):
            inconc.append(f"G3 fails ({lang})")
        t = r.get("tercile_W1")
        if t is None or t["status"] != "DEFINED":
            inconc.append(f"d1 ratio UNDEFINED ({lang})")
        elif t["ratio"] <= 0.4:
            kill.append(f"d1 ({lang}): W1 top/bottom tercile error ratio {t['ratio']:.2f} <= 0.4 (no complementarity)")
        tg = res.get("terciles", {}).get(lang, {}).get("R_gold")
        if tg is None or tg["status"] != "DEFINED":
            inconc.append(f"d3 ratio UNDEFINED ({lang})")
        elif tg["ratio"] > 0.8:
            kill.append(f"d3 ({lang}): R_gold top/bottom tercile error ratio {tg['ratio']:.2f} > 0.8 (no measurable predicate)")
    d2 = res["d2"]["diff"]
    if d2 is None:
        inconc.append("d2 undefined")
    elif abs(d2) > 0.05:
        kill.append(f"d2: R_own accuracy differs from the noise-model prediction by {d2:+.3f}")
    others = [f for f in V if f != s]
    if not any(all(V[f][lang]["H"] >= 0.05 for lang in LANGS) for f in others):
        inconc.append("G4 fails: no other verifier with H >= +5 points in both languages"
                      + ("" if others else " (no other verifier ran)"))
    if "internvl3" in res["verifiers"] and res["verifiers"]["internvl3"] == "NOT RUN":
        notes.append("InternVL3-8B NOT RUN; G4 read on the verifiers that ran")
        inconc.append("InternVL3-8B NOT RUN: no GO without all three verifiers (CC-545 B01)")
    outcome = "KILL" if kill else "INCONCLUSIVE" if inconc else "GO"
    if res.get("pool") == "test":  # the fallback pool: a measurement only, never a GO (section 2)
        notes.append(f"fallback pool (Karpathy test): rule outcome {outcome} is reported, not acted on")
        outcome = "MEASUREMENT_ONLY"
    nc = {lang: {"diff": st[lang]["pgeo_minus_fusion"], "ci95": st[lang]["pgeo_minus_fusion_ci95"]} for lang in LANGS}
    terc_ok = all(t.get("within_3") is True for lang in LANGS
                  for t in res.get("terciles", {}).get(lang, {}).get("noise_model_by_tercile", [{}]))
    nc_holds = terc_ok and all(v["ci95"] is not None and -0.03 <= v["ci95"][0] and v["ci95"][1] <= 0.03 for v in nc.values())
    return {"outcome": outcome, "stronger_verifier": s, "kill": kill, "inconclusive": inconc, "notes": notes,
            "noise_cal": {"holds": nc_holds, "by_language": nc, "tercile_predictions_within_3": terc_ok},
            "design_note": "R_own ACC more than 5 points below R_gold's at a DR within 10 points means the detector "
                           "limits the result (box_rules rows); a note for GATE, not a GO or KILL condition."}


def main(argv=None) -> int:
    argv = argv or sys.argv[1:]
    d = decide(json.loads(Path(argv[0]).read_text()))
    Path(argv[1]).write_text(json.dumps(d, indent=1) + "\n")
    print(d["outcome"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
