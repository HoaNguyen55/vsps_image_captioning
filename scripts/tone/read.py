"""Tone pilot reads (CPU): R-d1' right after D-HALF (section 6.2) and the one decision script of section 6.1 step 3.
Each output is written once (refused if it exists). An arm whose job record is CAP_STOP or OOM_STOP, or whose
backbone file is missing, is NOT_ASSESSABLE and its partial output is never opened.

    python -I -B tone/run.py read rd1 --manifest M --stage S --repo R --out O
    python -I -B tone/run.py read decide --manifest M --stage S --repo R --out O [--train ViTextVQA_train.json]"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from . import core, geom, plan

NA = plan.NA


def _once(path: Path) -> None:
    if path.exists():
        raise SystemExit(f"{path.name} exists; this read runs once")


def arm(out: Path, job: str, run_id: str):
    """Predictions of one complete arm file (sha sidecar checked), or None (NOT_ASSESSABLE)."""
    p = out / job / f"{run_id}.preds.json"
    side = Path(str(p) + ".sha256")
    if not p.exists() or not side.exists() or side.read_text().split()[0] != core.sha(p):
        return None
    return json.loads(p.read_text(encoding="utf-8"))["predictions"]


class R:
    """Shared state of a read: gold, ids, the one bootstrap matrix, stored first passes."""

    def __init__(self, ctx):
        self.ctx, self.l1a, self.l1b = ctx, ctx.l1a, ctx.l1b
        self.g = core.gold(ctx.stage)
        self.ids = ctx.ids
        self.idx, n_img = core.image_index(self.ids, ctx.img_of)
        self.pos = {q: i for i, q in enumerate(self.ids)}
        self.rng = core.boot_matrix(n_img)

    def img_idx(self, ids):
        return [self.idx[self.pos[q]] for q in ids]

    def cls(self, ids, ans):
        return core.cls_of(self.l1a, self.g, ids, ans)

    def stats(self, a: dict, final: dict, ids=None):
        ids = ids or self.ids
        c0, cx = self.cls(ids, a), self.cls(ids, final)
        ch = {q: core.changed(self.l1a, a[q], final[q]) for q in ids}
        return core.arm_stats(self.l1a, c0, cx, ch, ids, self.img_idx(ids), self.rng)


# ------------------------------------------------------------------------------------------------ R-d1'
def population(ctx, model: str) -> list[str]:
    """6.2: eligible items (from the stored first answer) whose information factor is <= 0.6 on both sides, from
    header sizes only (a 0 x 0 header is left out)."""
    a = ctx.stored(model)  # I8: F0' (CC-551)
    out = []
    for q in ctx.ids:
        h, w = ctx.sizes[ctx.file_of[q]]
        if min(h, w) > 0 and core.eligible(ctx.l1a, ctx.l1b, a[q]) and geom.info_factor_ok(model, h, w):
            out.append(q)
    return out


def rd1(ctx) -> str:
    out = ctx.out / "RD1.json"
    _once(out)
    r = R(ctx)
    plan.lock_manifest(ctx.out, ctx.m)
    det = json.loads((ctx.out / "J0" / "j0.json").read_text(encoding="utf-8"))["det"]
    j4 = plan.stopped_status(ctx.out, "J4")
    reads = {}
    for b in (plan.Q7, plan.I8):
        half = arm(ctx.out, "J4", f"j4_dhalf_{b}") if j4 not in ("CAP_STOP", "OOM_STOP") else None
        if det[b]["pass"] and b != plan.I8:  # I8 always pairs with its F0' (CC-551)
            full, src = core.stored_preds(ctx.stage, b), "stored F0"
        else:
            jp = plan.stopped_status(ctx.out, f"J4p_{b}")
            full = arm(ctx.out, f"J4p_{b}", f"j4p_f0prime_{b}") if jp not in ("CAP_STOP", "OOM_STOP") else None
            src = "F0' (J4')"
        if half is None or full is None:
            reads[b] = {"not_assessable": "J4 or J4' stopped or missing", "evaluable": False}
            continue
        pop = population(ctx, b)
        reads[b] = {"full_source": src, **core.dhalf_read(ctx.l1a, r.g, pop, full, half, r.img_idx(pop), r.rng)}
    res = {"schema": "vsps.tone_rd1.v1", "kill_f": core.kill_f(reads), "backbones": reads,
           "rule": "(d1') fires iff RR_m <= 1.25 (4 diac_half <= 5 diac_full); KILL-F iff it fires on 2 of 2 evaluable"}
    from .jobs import write_json

    write_json(out, res)
    return res["kill_f"]


# ------------------------------------------------------------------------------------------------ decision
def final_lock(r: R, a: dict, reads: dict | None, ids_ok, distinct: str, lock: bool = True) -> dict:
    """Final answers of a crop-type arm: re-read items through SPAN-LOCK (or unlocked), everything else keeps a."""
    out = dict(a)
    for q, t in (reads or {}).items():
        if q in ids_ok:
            out[q] = core.span_lock(r.l1a, a[q], t, distinct) if lock else t
    return out


def decide(ctx, train: Path | None) -> dict:
    out_p = ctx.out / "decision.json"
    _once(out_p)
    m, out, r = ctx.m, ctx.out, R(ctx)
    if not (out / "night2_end.json").exists():
        raise SystemExit("decide runs once, after the last job: night 2 has not finished (night2_end.json)")
    plan.lock_manifest(out, m)
    plan.check_manifest(m, ["decide"])
    p = json.loads((out / "plan.json").read_text(encoding="utf-8"))
    rd1 = json.loads((out / "RD1.json").read_text(encoding="utf-8")) if (out / "RD1.json").exists() else None
    kf = rd1["kill_f"] if rd1 else "NEEDS_PI"
    third, dist = ctx.third, m["spanlock_distinct"]
    backs = [plan.Q7, plan.I8, third]
    st = lambda j: plan.stopped_status(out, j)
    ok = lambda j: st(j) == "DONE"  # a capped, out-of-memory, smoke-failed or faulted job's arms are not read

    first = {}
    for b in backs:
        first[b] = (arm(out, "J1", "j1_gemma3_4b") if ok("J1") else None) if b == plan.G4 else \
            ((arm(out, f"J4p_{b}", f"j4p_f0prime_{b}") if ok(f"J4p_{b}") else None) if b == plan.I8
             else core.stored_preds(ctx.stage, b))
    elig = {b: {q for q in r.ids if core.eligible(r.l1a, r.l1b, first[b][q])} for b in backs if first[b]}
    floor = {b: (None if first[b] is None else core.passes_floor(
        sum(c == "correct" for c in r.cls(r.ids, first[b]).values()), len(r.ids))) for b in backs}

    v1, v1_final, u1, counts = {}, {}, {}, {}
    for b in backs:
        j5 = "J5+n2" if b in p.get("j5_night2", []) else "J5"
        reads = arm(out, "J5", f"j5_v1_{b}") if ok(j5) else None
        if first[b] is None or reads is None:
            v1[b] = NA
            continue
        v1_final[b] = final_lock(r, first[b], reads, elig[b], dist)
        v1[b] = r.stats(first[b], v1_final[b])
        u1[b] = r.stats(first[b], final_lock(r, first[b], reads, elig[b], dist, lock=False))
        counts[b] = {"eligible": len(elig[b]), "re_read": len(reads),
                     "eligible_kept_a_no_box_or_unusable_crop": len(elig[b]) - len(reads)}

    h1 = NA
    h1_reads = arm(out, "J6", "j6_h1") if ok("J6") else None
    if h1_reads is not None and plan.I8 in v1_final:
        hi = p["j6_items"]
        aI = first[plan.I8]
        h1 = {"h1": r.stats(aI, final_lock(r, aI, h1_reads, set(hi), dist, lock=False), hi),
              "h1_lock": r.stats(aI, final_lock(r, aI, h1_reads, set(hi), dist), hi),
              "v1_on_h1": r.stats(aI, v1_final[plan.I8], hi)}

    pfreq = NA
    if train is not None:
        if core.sha(train) != core.TRAIN_PIN:
            raise SystemExit("ViTextVQA_train.json differs from its pin (L-542d)")
        tr = json.loads(train.read_text(encoding="utf-8"))
        whole, syl = core.train_counts(r.l1a, [x for a_ in tr["annotations"] for x in a_["answers"]])
        pfreq = {b: r.stats(first[b], {q: (core.pfreq(r.l1a, r.l1b, first[b][q], whole, syl) if q in elig[b]
                                           else first[b][q]) for q in r.ids}) for b in backs if first[b]}

    bocr = json.loads((out / "J3" / "j3_bocr.json").read_text(encoding="utf-8")) if ok("J3") else None
    bocr_diff = NA
    if bocr is not None:
        import numpy as np

        bocr_diff = {}
        for b in v1_final:
            fb = final_lock(r, first[b], bocr["crops"], elig[b], dist)
            one = np.ones(len(r.ids))
            rv = np.array([r.l1a.classify(r.g[q], v1_final[b][q])["cls"] == "correct" for q in r.ids], float)
            ro = np.array([r.l1a.classify(r.g[q], fb[q])["cls"] == "correct" for q in r.ids], float)
            _pt, lo, hi = r.l1a.boot_diff(rv, one, ro, one, np.array(r.img_idx(r.ids)), r.rng)
            bocr_diff[b] = (100 * lo, 100 * hi)

    v4 = NA
    v4_reads = arm(out, "J8", "j8_v4") if ok("J8") else None
    if v4_reads is not None:
        v4 = r.stats(first[plan.Q7], final_lock(r, first[plan.Q7], v4_reads, elig[plan.Q7], dist, lock=False))

    tf = plan.tonefix({"kill_f": kf, "backbones": backs, "floor": floor, "v1": v1, "h1": h1, "pfreq": pfreq,
                       "bocr_diff": bocr_diff, "v4": v4})
    pv = phasevote_inputs(ctx, r, p, kf, first[plan.Q7], elig[plan.Q7], bocr)
    res = {"schema": "vsps.tone_decision.v1", "manifest_sha256": core.sha(ctx.mpath), "third_backbone": third,
           "kill_f": kf, "TONE-FIX": tf, "PHASE-VOTE": plan.phasevote(pv), "MARK-PROBE": plan.markprobe({"run": False}),
           "floor": floor, "v1": v1, "u1_descriptive": u1, "crop_counts": counts, "h1": h1, "pfreq": pfreq, "bocr_diff": bocr_diff, "v4": v4,
           "labels": labels(ctx, r, first, v1, v1_final, v4, elig, bocr), "pv_inputs": {k: v for k, v in pv.items()
                                                                                         if k != "vlock"}}
    from .jobs import write_json

    write_json(out_p, res)
    return res


def phasevote_inputs(ctx, r: R, p: dict, kf: str, a: dict, elig: set, bocr) -> dict:
    out, m = ctx.out, ctx.m
    mode = p["pv_mode"]
    job = "J7" if mode == "J7" else "J7p"
    if plan.stopped_status(out, job) != "DONE" or plan.stopped_status(out, "J2") != "DONE":
        return {"kill_f": kf, "run": False, "f0": NA, "vlock": NA, "f7": None}
    pre = "j7" if mode == "J7" else "j7p"
    P = {n: arm(out, job if n != "R00" or mode == "J7p" else "R00", f"{pre}_{n}") for n in ("P70", "P07", "P77", "G28", "R00")}
    P["P00"] = a if mode == "J7" else arm(out, job, f"{pre}_P00")
    if any(v is None for v in P.values()):
        return {"kill_f": kf, "run": False, "f0": NA, "vlock": NA, "f7": None}
    pv = m["pv"]
    flags = {q: core.pv_flags(r.l1a, {k: P[k][q] for k in ("P00", "P70", "P07", "P77", "G28")}, pv["f7_pass"])
             for q in elig}
    from .jobs import boxes

    bx = boxes(ctx)
    away = []
    for q in sorted(elig, key=r.pos.get):
        hw = ctx.pil_size(q)
        if bx.get(q) is None or min(hw) <= 0:
            if pv["no_box_in_f7"] != "excluded":
                raise SystemExit(f"pv.no_box_in_f7 {pv['no_box_in_f7']!r} not registered")
            continue
        rh = geom.smart_resize(*hw)
        b = bx[q]
        br = (b[0] * rh[1] / hw[1], b[1] * rh[0] / hw[0], b[2] * rh[1] / hw[1], b[3] * rh[0] / hw[0])
        if core.border_ok(br, rh, int(pv["border_resized_px"])):
            away.append(q)
    f7 = sum(flags[q]["F7"] for q in away)
    f28 = sum(flags[q]["F28"] for q in away)
    ratio = core.ratio_ci([flags[q]["F28"] for q in away], [flags[q]["F7"] for q in away], r.img_idx(away), r.rng)
    r00 = P["R00"]
    f0 = {"n": len(r00), "count": sum(core.sigs(r.l1a, r00[q]) != core.sigs(r.l1a, P["P00"][q]) for q in r00)}
    final = {q: (core.pv_vote(r.l1a, {k: P[k][q] for k in ("P00", "P70", "P07", "P77")}) if q in elig else a[q])
             for q in r.ids}
    vlock = r.stats(a, final)
    df4 = NA
    if bocr is not None and pv["u_rule"] == "u = r_h(Q7) * h_BOCR / 14":
        lt, ge = [0, 0], [0, 0]
        for q in elig:
            h = matched(ctx, r, q, a[q], bocr)
            if h is None:
                continue
            hw = ctx.pil_size(q)
            u = geom.smart_resize(*hw)[0] / hw[0] * h / 14
            cell = lt if u < 1 else ge if u >= 2 else None
            if cell is not None:
                cell[0] += flags[q]["DF4"]
                cell[1] += 1
        df4 = {"lt1": tuple(lt), "ge2": tuple(ge)}
    elif bocr is not None:
        raise SystemExit(f"pv.u_rule {pv['u_rule']!r} not registered")
    return {"kill_f": kf, "run": True, "f0": f0, "f7": f7, "f28": f28, "f_ratio_hi": ratio[2], "n_away": len(away),
            "n_border_or_no_box": len(elig) - len(away), "df4": df4, "vlock": vlock}


def matched(ctx, r: R, q: str, a: str, bocr) -> float | None:
    """B-OCR's matched word-box height on q's image (descriptive height; manifest bocr.height_multi_match)."""
    from .jobs import matched_height

    return matched_height(r.l1a, a, bocr["words"].get(ctx.file_of[q], []), ctx.m["bocr"]["height_multi_match"])


def labels(ctx, r: R, first, v1, v1_final, v4, elig, bocr) -> dict:
    """C20: descriptive labels; none changes an outcome of C14."""
    out, rng = {}, {}
    if first.get(plan.I8):  # CC-551: I8's T-F5 range from F0' by the registered formula
        downI = {q for q in r.ids if min(ctx.pil_size(q)) > 0 and ctx.pil_size(q)[0] > geom.I8_TILE}
        cI = core.downscaled_ceiling(r.cls(r.ids, first[plan.I8]), elig[plan.I8], downI, len(r.ids))
        rng[plan.I8] = core.tf5_range(cI)
        out["T-F5 I8 range from F0' (ceiling points, range)"] = [cI, list(rng[plan.I8])]
    for b, s in v1.items():
        if s != NA:
            out[f"T-F5 {b}"] = core.tf5_label(b, s["delta_pts"], s["net"], s["n"], rng.get(b))
    if plan.I8 in v1_final:
        a = first[plan.I8]
        c0, c1 = r.cls(r.ids, a), r.cls(r.ids, v1_final[plan.I8])
        lt = [q for q in r.ids if c0[q] == "diac" and min(ctx.pil_size(q)) > 0 and ctx.pil_size(q)[0] > geom.I8_TILE]
        ge = [q for q in r.ids if c0[q] == "diac" and min(ctx.pil_size(q)) > 0 and ctx.pil_size(q)[0] <= geom.I8_TILE]
        fx = lambda ids: sum(c1[q] == "correct" for q in ids)
        out["T-F4 I8"] = core.tf4_label(fx(lt), len(lt), fx(ge), len(ge))
    if v4 != NA and v1.get(plan.Q7, NA) != NA:
        out["T-F7 Q7"] = core.tf7_label(v4["broken"], v1[plan.Q7]["broken"])
    if bocr is not None and ctx.m["bocr"]["height_multi_match"] in ("none", "first"):
        for b in (plan.Q7, plan.I8):
            if b not in v1_final:
                continue
            c0, c1 = r.cls(r.ids, first[b]), r.cls(r.ids, v1_final[b])
            rows = []
            for q in r.ids:
                h = matched(ctx, r, q, first[b][q], bocr)
                hw = ctx.pil_size(q)
                if h is None or min(hw) <= 0:
                    continue
                k = geom.smart_resize(*hw)[0] / hw[0] if b == plan.Q7 else geom.I8_TILE / hw[0]
                rows.append((h * k, c0[q], c0[q] != "correct" and c1[q] == "correct"))
            out[f"dose rows {b} (descriptive, B-OCR height)"] = {"n_with_height": len(rows), **core.dose_rows(rows)}
    if first.get(plan.G4):
        c0 = r.cls(r.ids, first[plan.G4])
        down = {q for q in r.ids if min(ctx.pil_size(q)) > 0 and ctx.pil_size(q)[0] > geom.G4_VIEW}
        out["G4 downscaled-only ceiling (points)"] = core.downscaled_ceiling(c0, elig[plan.G4], down, len(r.ids))
    return out


def main() -> None:
    if os.environ.get("HF_HUB_OFFLINE") != "1":
        raise SystemExit("HF_HUB_OFFLINE=1 is required in every process")
    from .jobs import Ctx

    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("rd1", "decide"))
    for k in ("manifest", "stage", "repo", "out", "train"):
        ap.add_argument(f"--{k}", type=Path)
    a = ap.parse_args()
    ctx = Ctx(a.manifest, a.stage, a.repo, a.out)
    print(rd1(ctx) if a.cmd == "rd1" else decide(ctx, a.train)["TONE-FIX"]["outcome"])


if __name__ == "__main__":
    main()
