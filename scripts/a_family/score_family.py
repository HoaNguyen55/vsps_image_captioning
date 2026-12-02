#!/usr/bin/env python3
"""A-FAM scorer and gates (Paper A; registration manuscript/prereg/2026-12-02_a_fam/, PREREG Sections 6-10, 12, 14).

Laptop only. The audit hook below is installed before anything else is imported (PREREG 14.3, N-10): it refuses any
open of a path with a component vsps_labels, .vsps_sealed or topup1, or of a file of audit_hook.refuse_paths.

  gate --step first_slice  --short P --detailed P [--archive F ...]   KS1 and KS2 (counts and timing only)
  gate --step c1           --t0-dir D [--archive F ...]               KS1b and the detailed320 decision; C1_DECISION.json
  gate --step sampled_slice --short P --detailed P [--archive F ...]  KS1c
        a rule that fires writes STOP_RECORD.json (+ .sha256) in --rec-dir; output is counts only, never a caption
  ks3-record --dir D                        KS3_RECORD.json from the segments of the pulled runs (counts only)
  score --outputs-dir D --snapshot-record P --snapshot-record-sha256 H --c1 P --out AF_SCORE.json
        stop records first (STOP_RECORD.json, KS3_RECORD.json, sha-only cv295 LADDER check); then the registered score
  truncq --licence LIC --out AF_TRUNCQ.json  TRUNC-Q on the four Qwen sources (no run host, no record, no load_runs)
  not-run --out AF_NOT_RUN.json             sentence N: "registered, not run"
  replay-g2b --outputs-dir D --out OUT      SELFTEST S1: the driver on the G2-B registration (prefix g2b_q3_)
All subcommands take --reg (the registration JSON) and, except replay-g2b, --rec-dir (default data/results/a_family).
"""
from __future__ import annotations

import os
import sys

REFUSE_COMPONENTS = frozenset({"vsps_labels", ".vsps_sealed", "topup1"})
REFUSE: set[str] = set()  # realpaths of the registration's audit_hook.refuse_paths (filled by load_reg)


def _audit(event, args):
    if event != "open" or not isinstance(args[0], (str, bytes, os.PathLike)):
        return
    p = os.path.realpath(os.fsdecode(args[0]))
    if REFUSE_COMPONENTS.intersection(p.split(os.sep)) or p in REFUSE:
        raise PermissionError(f"A-FAM audit hook: refused {p}")


sys.addaudithook(_audit)

import argparse  # noqa: E402
import copy  # noqa: E402
import json  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts"), str(ROOT / "scripts/g2b"), str(ROOT / "scripts/n_f1"),
                str(ROOT / "scripts/o31/src"), str(ROOT / "scripts/a_family")]
import numpy as np  # noqa: E402
import score_g2b as g  # noqa: E402  pinned G2-B scorer, reused unchanged
import bracket  # noqa: E402  pinned N-F1 bracket (g2b_scores, g2b_bracket)
from o31 import controls  # noqa: E402  pinned sentence rule (sentences, truncate)
import decode_family as dfam  # noqa: E402  bind_snapshot_record, segments (one rule, PREREG 14.1)

SCHEMA = "vsps.a_family_score.v1"
SETS = ("cv295", "uv231", "xm600")
PRIMARY = ("G2B-E1", "G2B-E2", "G2B-O1", "G2B-P1")
SECONDARY_LEX = ("G2B-E1", "G2B-E2", "G2B-O1", "G2B-O2", "G2B-P1")
DERIVED = ("G2B-E1", "G2B-E2", "G2B-O1")
TQ_SOURCES = {"TRUNC_Q3": ("cv295", "uv231", "xm600"), "TRUNC_Q25": ("xm600",)}
PART_RANK = {("G2B-E2", 0): 0, ("G2B-O1", 1): 1, ("G2B-P1", 1): 2, ("G2B-E1", 0): 3, ("G2B-O1", 0): 4,
             ("G2B-P1", 0): 5}
SET_NAMES = {"cv295": "COCO-295", "uv231": "UIT-ViIC-231", "xm600": "XM3600-600"}
B2_OLD = "A second backbone reproduced it (537 of them)."
K_MAX = 5


def stamp() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def sha(path: Path) -> str:
    return g.sha256_file(path)


def write_once(path: Path, obj: dict) -> str:
    """Written once; a .sha256 sidecar next to it."""
    if path.exists():
        raise SystemExit(f"refused: {path} exists (written once)")
    path.parent.mkdir(parents=True, exist_ok=True)
    return dfam.write_with_sidecar(path, json.dumps(obj, indent=1, ensure_ascii=False) + "\n")


def read_checked(path: Path, reg_sha: str | None = None) -> dict:
    """A record whose bytes equal its sidecar (and, if given, whose prereg_sha256 is the loaded registration's)."""
    data = Path(path).read_bytes()
    side = Path(str(path) + ".sha256")
    if not side.is_file() or side.read_text(encoding="utf-8").split()[:1] != [dfam.sha256_bytes(data)]:
        raise SystemExit(f"refused: {path} differs from its sidecar")
    rec = json.loads(data)
    if reg_sha is not None and rec.get("prereg_sha256") != reg_sha:
        raise SystemExit(f"refused: {path} belongs to another registration")
    return rec


def load_reg(path: Path) -> tuple[dict, str]:
    """The A-FAM registration; score_g2b.PREREG rebound to it (provenance_problems hashes PREREG); hook paths set."""
    reg = dfam.load_af_reg(path)
    g.PREREG = Path(path)
    REFUSE.clear()
    REFUSE.update(os.path.realpath(ROOT / p) for p in reg["audit_hook"]["refuse_paths"])
    return reg, sha(path)


def check_reused(reg: dict) -> None:
    """PREREG 14.2: every reused file equals its registration pin (sha256 on disk; no git)."""
    bad = [p for p, h in reg["reused"].items() if not (ROOT / p).is_file() or sha(ROOT / p) != h]
    if bad:
        raise SystemExit(f"refused: reused files differ from their pins: {bad}")


# ------------------------------------------------------------------------------------------------ verdict reading
def entry_state(e: dict | None) -> str:
    if e is None or e.get("not_run"):
        return "not run"
    v = e.get("verdict")
    return "NOT_EVALUABLE" if v is None else v


def fail_parts(e: dict | None) -> list:
    """Indices of FAIL parts of a verdict entry ([None] when only the compound is FAIL); [] for none or not run."""
    if e is None or e.get("not_run"):
        return []
    hit = [k for k, x in enumerate(e.get("parts") or []) if x.get("verdict") == "FAIL"]
    return hit or ([None] if e.get("verdict") == "FAIL" else [])


def part_label(pid: str, k, n_parts: int) -> str:
    return pid if k is None or n_parts < 2 else f"{pid}, step {k + 1}"


def failures(vt: dict, preds=PRIMARY) -> list[dict]:
    """Every FAIL part of the given predictions, in the registered order (Section 12: E2, O1 step 2, P1 step 2, E1,
    O1 step 1, P1 step 1; sets cv295, uv231, xm600). A null part verdict is never a FAIL."""
    out = []
    for s in SETS:
        for p in preds:
            e = vt.get(s, {}).get(p)
            for k in fail_parts(e):
                part = e["parts"][k] if k is not None else {}
                out.append({"prediction": p, "part": k, "label": part_label(p, k, len(e.get("parts") or [])),
                            "set": s, "point": part.get("point"), "ci95": part.get("ci95")})
    return sorted(out, key=lambda f: (PART_RANK.get((f["prediction"], f["part"] or 0), 6), SETS.index(f["set"])))


def headline_branch(vt: dict, stop: dict | None = None, ks3_second: list | None = None,
                    kn1_sets: list | None = None, b3_sets: list | None = None, facts: dict | None = None) -> dict:
    """The total headline rule of PREREG Section 12 (N-1), first match wins: STOP, MIXED, B0, OPEN. vt[set][pred] is
    the verdict entry ({verdict, parts}) of the primary lexicon; a missing entry is "not run"."""
    facts = facts or {}
    if stop:
        return {"branch": "STOP", "reasons": [f"stop record: {stop['rule']}"], "replacement": None,
                "sentences": [{"id": "B4" if stop["rule"] in ("KS1", "KS1b", "KS1c") else "B5", "form": "STOP",
                               **stop}, {"id": "MA-STOP", "rule": stop["rule"]}]}
    fails = failures(vt)
    state = {(s, p): entry_state(vt.get(s, {}).get(p)) for s in SETS for p in PRIMARY}
    tail = [{"id": "B3", "set": s} for s in (b3_sets or [])]
    if ks3_second:
        tail.append({"id": "B5", "form": "after the cv295 LADDER was complete", "runs": ks3_second})
    for s in SETS:
        tail += [{"id": "C", "set": s, **facts.get("cap", {}).get(s, {})},
                 {"id": "LX", "set": s, **facts.get("coverage", {}).get(s, {})}]
    tail += [{"id": "B6", **b} for b in facts.get("rung_not_run", [])]
    if facts.get("trunc_sources"):
        tail += [{"id": "B7", "sets": facts["trunc_sources"]}, {"id": "S-TQL", "trunc": True}]
    tail += [{"id": "X", "set": "xm600"}, {"id": "L"}]
    failed = {(f["set"], f["prediction"]) for f in fails}
    if fails:
        passed = [(s, p) for (s, p), v in state.items() if v == "PASS"]
        b1 = [{"id": "B1", "set": s, "prediction": p, "state": state[(s, p)]} for s in SETS for p in PRIMARY
              if (s, p) not in failed and state[(s, p)] != "PASS"]
        sent = [{"id": "BM", "failures": fails, "passed": passed}, {"id": "S1-MIX", "first": fails[0]}] + b1
        if kn1_sets:
            sent.append({"id": "B2", "sets": kn1_sets})
        return {"branch": "MIXED", "reasons": [f"{f['label']} FAIL on {f['set']}" for f in fails],
                "replacement": None, "sentences": sent + tail + [{"id": "MA-MIX", "first": fails[0]}]}
    if all(state[("cv295", p)] == "PASS" for p in PRIMARY):
        clauses = [{"set": s, "prediction": p, "state": state[(s, p)]} for s in SETS[1:] for p in PRIMARY
                   if state[(s, p)] != "PASS"]
        b1 = [{"id": "B1", "set": s, "prediction": p, "state": state[(s, p)]} for s in SETS[1:] for p in PRIMARY]
        return {"branch": "B0", "reasons": ["cv295 E1, E2, O1, P1 PASS; no primary FAIL on uv231 or xm600"],
                "replacement": {"clauses": clauses}, "sentences": [{"id": "B0", **facts.get("b0", {})}] + b1 + tail
                + [{"id": "MA-B0", "clauses": clauses}]}
    first = next(p for p in PRIMARY if state[("cv295", p)] != "PASS")
    b1 = [{"id": "B1", "set": s, "prediction": p, "state": state[(s, p)]} for s in SETS for p in PRIMARY]
    return {"branch": "OPEN", "reasons": [f"cv295 {first} {state[('cv295', first)]}"], "replacement": None,
            "sentences": b1 + tail + [{"id": "MA-OPEN", "prediction": first, "state": state[("cv295", first)]}]}


# ------------------------------------------------------------------------------------------------ Table 1 rows
ROWS = [("R-AF1", PRIMARY, "primary", SETS, "registered; COCO-295: outputs unseen when registered (discovery images); "
         "UIT-ViIC-231: COCO train2017 images, exposure during pre-training possible, a pass is not counted as support;"
         " XM3600-600: Aya's greedy captions scored in a development arm (A-E3), a pass is not counted as support")]
ROWS += [(f"R-AF{2 + j}", (p,), "secondary_lexicon", ("uv231",), "registered (secondary result; no withdrawal rule "
          "counts it; a UIT-ViIC-231 pass is not counted as support)") for j, p in enumerate(SECONDARY_LEX)]
ROWS += [("R-AF7", ("G2B-O2",), "primary", ("cv295", "uv231"), "registered (secondary)"),
         ("R-AF8", ("G2B-P3b",), "primary", SETS, "registered (secondary)"),
         ("R-AF9", ("G2B-P4",), "primary", SETS, "registered (secondary)"),
         ("R-AF10", ("AF-B1",), "af", ("xm600",), "registered (secondary result; no withdrawal rule counts it)"),
         ("R-AF11", ("AF-T1",), "af", SETS, "registered (secondary result; no withdrawal rule counts it); not blind "
          "to the expected direction"),
         ("R-AF12", ("AF-R1",), "af", ("cv295", "xm600"), "registered (secondary result; no withdrawal rule counts it)")]
TQ_ROWS = [("R-AF13", "TRUNC_Q3", TQ_SOURCES["TRUNC_Q3"]), ("R-AF14", "TRUNC_Q25", TQ_SOURCES["TRUNC_Q25"])]


def row_items(kind: str, preds, sets, vt: dict) -> list[tuple[str, str, dict | None]]:
    """(label, set, entry) per item; the AF families give their three sub-verdicts E1, E2, O1 per set (R3-5)."""
    out = []
    for p in preds:
        for s in sets:
            e = vt.get(kind, {}).get(s, {}).get(p)
            if kind == "af" and p != "AF-B1":
                for sub in ("E1", "E2", "O1"):
                    out.append((sub, s, None if e is None or e.get("not_run") else e["verdicts"][sub]))
            else:
                out.append((p, s, e))
    return out


def verdict_cell(items) -> tuple[str, set]:
    """The A10 / A24 cell form: FAIL items first, then INCONCLUSIVE, NOT EVALUABLE, not run, PASS; all PASS -> PASS.
    A null verdict is NOT EVALUABLE. Returns (cell, labels with a FAIL)."""
    fails: dict[str, list] = {}
    other: dict[str, dict] = {k: {} for k in ("INCONCLUSIVE", "NOT EVALUABLE", "not run", "PASS")}
    failed = set()
    for label, s, e in items:
        hit = fail_parts(e)
        if hit:
            failed.add(label)
            for k in hit:
                fails.setdefault(part_label(label, k, len(e.get("parts") or [])), []).append(s)
            continue
        st = entry_state(e)
        other["NOT EVALUABLE" if st == "NOT_EVALUABLE" else st].setdefault(label, []).append(s)
    if not fails and not any(other[k] for k in ("INCONCLUSIVE", "NOT EVALUABLE", "not run")):
        return "PASS", failed
    one = len({lab for lab, _, _ in items}) == 1

    def grp(d):
        return "; ".join(", ".join(v) if one else f"{k}: {', '.join(v)}" for k, v in d.items())
    cell = [f"**FAIL** ({k}: {', '.join(v)})" for k, v in fails.items()]
    cell += [f"{st} ({grp(other[st])})" for st in ("INCONCLUSIVE", "NOT EVALUABLE", "not run", "PASS") if other[st]]
    return "; ".join(cell), failed


def b2_sentence(sets: list[str]) -> str:
    names = [SET_NAMES[s] for s in SETS if s in sets]
    joined = names[0] if len(names) == 1 else " and ".join(names) if len(names) == 2 else \
        f"{', '.join(names[:-1])} and {names[-1]}"
    return ("A second Qwen backbone reproduced it (537 of them); Aya-Vision-8B (Command R7B language model) failed "
            f"its one-reference sign on {joined}.")


def table1_rows(vt: dict, mode: str = "score", rule: str | None = None, kn1_sets: list | None = None) -> dict:
    """R-AF1..R-AF12 (PREREG Section 12, R3-2): verdict cells and the count increment. vt = {"primary": {set: {pred:
    entry}}, "secondary_lexicon": {...}, "af": {set: {"AF-B1": entry, "AF-T1": {verdicts}, "AF-R1": ...}}}."""
    rows, inc = [], 0
    for rid, preds, kind, sets, status in ROWS:
        if mode == "stop":
            cell, n = f"not evaluated (stopped at {rule})", 0
        elif mode == "not_run":
            cell, n = "registered, not run", 0
        else:
            if kind == "af":
                vt_af = {"af": {s: {p: vt["af"].get(p, {}).get(s) for p in preds} for s in sets}}
                items = row_items("af", preds, sets, vt_af)
            else:
                items = row_items(kind, preds, sets, vt)
            cell, failed = verdict_cell(items)
            n = len(failed) if rid == "R-AF1" else int(bool(failed))
        inc += n
        rows.append({"row": rid, "predictions": list(preds), "sets": list(sets), "status": status,
                     "verdict_cell": cell, "count": n})
    b2 = None
    if kn1_sets and mode == "score":
        s = b2_sentence(kn1_sets)
        b2 = {"replaces": B2_OLD, "sentence": s, "words": len(s.split()), "net_words": len(s.split()) - len(
            B2_OLD.split())}
    return {"rows": rows, "increment": inc, "count_units": 15, "abstract": {"count_word_changes": inc > 0, "b2": b2}}


def table1_truncq(vt_tq: dict, licence: str, registration: str) -> dict:
    """R-AF13 (TRUNC_Q3) and R-AF14 (TRUNC_Q25); each counts once if any E1, E2 or O1 fails on any set."""
    rows, inc = [], 0
    for rid, fam, sets in TQ_ROWS:
        items = [(sub, s, None if vt_tq.get(fam, {}).get(s) is None else vt_tq[fam][s]["verdicts"][sub])
                 for s in sets for sub in ("E1", "E2", "O1")]
        cell, failed = verdict_cell(items)
        rows.append({"row": rid, "prediction": f"AF-TQ1/{fam.removeprefix('TRUNC_')}", "sets": list(sets),
                     "status": f"registered (secondary result; no withdrawal rule counts it; registration "
                               f"{registration}, licence {licence}; not blind to the expected direction)",
                     "verdict_cell": cell, "count": int(bool(failed))})
        inc += int(bool(failed))
    return {"rows": rows, "increment": inc, "count_units": 2}


def tq_followup(entry: dict) -> str:
    """TQ follow-up sentence, total over the states of E2 and of step 2 of O1 (collapse -> TQ-OPEN)."""
    if entry.get("collapse", {}).get("not_evaluable"):
        return "TQ-OPEN"
    e2 = entry_state(entry["verdicts"]["E2"])
    o1 = entry["verdicts"]["O1"].get("parts") or [{}, {}]
    o1s2 = o1[1].get("verdict") if len(o1) > 1 else None
    o1s2 = "NOT_EVALUABLE" if o1s2 is None else o1s2
    if e2 == "FAIL":
        return "TQ-E2F"
    if o1s2 == "FAIL":
        return "TQ-O1F although positive" if e2 == "PASS" else "TQ-O1F"
    return "TQ-PASS" if e2 == "PASS" and o1s2 == "PASS" else "TQ-OPEN"


# ------------------------------------------------------------------------------------------------ gates and records
def partial_rows(path: Path) -> list[dict]:
    """Rows of a pulled partial file (the header line and a torn last line skipped); captions are never printed."""
    out = []
    for line in Path(path).read_text(encoding="utf-8").splitlines()[1:]:
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            break
    return out


def clean_both(short: dict, detailed: dict, ids: list[str]) -> int:
    return sum(i in short and i in detailed and g.is_clean(short[i], "vi") and g.is_clean(detailed[i], "vi")
               for i in ids)


def stop_record(reg_sha: str, rec_dir: Path, rule: str, counts: dict, threshold, archive: list[Path]) -> str:
    return write_once(rec_dir / "STOP_RECORD.json", {
        "schema": "vsps.a_family_stop.v1", "prereg_sha256": reg_sha, "rule": rule, "counts": counts,
        "threshold": threshold, "archived": [{"file": Path(f).name, "sha256": sha(Path(f))} for f in archive],
        "created_utc": stamp()})


def slice_counts(reg: dict, rule: str, short: Path, detailed: Path) -> dict:
    gate = reg["gates"][rule]
    rs, rd = partial_rows(short)[:gate["n"]], partial_rows(detailed)[:gate["n"]]
    ids = [r["image_id"] for r in rs]
    if len(rs) < gate["n"] or [r["image_id"] for r in rd] != ids:
        raise SystemExit(f"{rule}: the two slices do not hold the same first {gate['n']} images")
    cb = clean_both({r["image_id"]: r["captions"][0] for r in rs}, {r["image_id"]: r["captions"][0] for r in rd}, ids)
    return {"rule": rule, "n": len(ids), "clean_both": cb, "min_clean_both": gate["min_clean_both"],
            "fires": cb < gate["min_clean_both"], "rows_short": rs, "rows_detailed": rd}


def run_gate(reg: dict, reg_sha: str, a) -> dict:
    """KS1 + KS2 (first slice), KS1b + C1 (after the T0 block), KS1c (sampled slice); counts only."""
    rec_dir = a.rec_dir
    if a.step in ("first_slice", "sampled_slice"):
        rule = "KS1" if a.step == "first_slice" else "KS1c"
        c = slice_counts(reg, rule, a.short, a.detailed)
        rs, rd = c.pop("rows_short"), c.pop("rows_detailed")
        out = {"step": a.step, rule: c}
        fired = [rule] if c["fires"] else []
        if a.step == "first_slice":
            k2 = reg["gates"]["KS2"]
            s_per = {m: float(np.mean([r["n_tokens"]["gen_s"] for r in rows])) for m, rows in
                     (("short", rs), ("detailed", rd))}
            hours = {m: sum(k2["captions"][x] * s_per[base] * mult for x, (base, mult) in k2["per_caption"].items()
                            if x in m_list) / 3600 for m, m_list in (("without_rung", ("short", "detailed")),
                                                                     ("with_rung", tuple(k2["per_caption"])))}
            ks2 = {"s_per_caption": s_per, "projection_h": hours, "cap_h": k2["cap_h"],
                   "hit_max_share_detailed": float(np.mean([r["n_tokens"]["hit_max"] for r in rd])),
                   "fires": hours["without_rung"] > k2["cap_h"]["without_rung"]
                   or hours["with_rung"] > k2["cap_h"]["with_rung"]}
            out["KS2"] = ks2
            fired += ["KS2"] if ks2["fires"] else []
    elif a.step == "c1":
        out, fired = {"step": "c1"}, []
        c1 = {"schema": "vsps.a_family_c1.v1", "prereg_sha256": reg_sha, "sets": {}, "runs": {}}
        for s in SETS:
            pre = f"af_aya_{s}-"
            sh, de = (read_checked(a.t0_dir / f"{pre}{m}-T0.preds.json") for m in ("short", "detailed"))
            ids = sorted(sh["predictions"])
            cb = clean_both(sh["predictions"], de["predictions"], ids)
            hm = sum(bool(de["hit_max"][i]) for i in de["hit_max"])
            share = hm / len(de["hit_max"])
            run320 = f"{pre}detailed320-T0"
            dec = None
            if run320 in {r["run_id"] for r in reg["runs"]}:
                dec = "decode" if share >= reg["gates"]["C1"]["min_hit_max_share"] else "not_decoded_by_C1"
                c1["runs"][run320] = dec
            c1["sets"][s] = {"detailed_T0_hit_max": hm, "n": len(de["hit_max"]), "share": share, "decision": dec,
                             "ks1b": {"clean_both": cb, "n": len(ids), "share": cb / len(ids)}}
        c1["ks1b_fires"] = any(v["ks1b"]["share"] < reg["gates"]["KS1b"]["min_share"] for v in c1["sets"].values())
        c1["created_utc"] = stamp()
        out["C1_DECISION_sha256"] = write_once(rec_dir / "C1_DECISION.json", c1)
        out["C1"] = {s: {k: v[k] for k in ("detailed_T0_hit_max", "n", "share", "decision", "ks1b")}
                     for s, v in c1["sets"].items()}
        fired = ["KS1b"] if c1["ks1b_fires"] else []
    else:
        raise SystemExit(f"unknown gate step {a.step}")
    if fired:
        counts = {k: v for k, v in out.items() if k != "step"}
        thr = {"KS1": reg["gates"]["KS1"], "KS1b": reg["gates"]["KS1b"], "KS1c": reg["gates"]["KS1c"],
               "KS2": reg["gates"]["KS2"]["cap_h"]}[fired[0]]
        out["STOP_RECORD_sha256"] = stop_record(reg_sha, rec_dir, fired[0], counts, thr, a.archive or [])
    out["fired"] = fired
    return out


def ks3_record(reg: dict, reg_sha: str, run_dir: Path, rec_dir: Path) -> dict:
    """KS3_RECORD.json from the segments files of the pulled runs (no output or caption is opened as text)."""
    runs, second = [], []
    for r in reg["runs"]:
        rid = r["run_id"]
        n_img = reg["datasets"][r["dataset"]]["n_images"]
        out = run_dir / f"{rid}.preds.json"
        part = Path(str(out) + ".partial.jsonl")
        n_rows = n_img if out.exists() else max(part.read_bytes().count(b"\n") - 1, 0) if part.exists() else 0
        segs = dfam.read_segments(out, n_rows)
        unplanned = sum(not s["planned_stop"] and s["last_index"] < n_img for s in segs)
        runs.append({"run": rid, "n_segments": len(segs), "unplanned_stops": unplanned,
                     "last_index": segs[-1]["last_index"] if segs else 0, "n_images": n_img})
        if unplanned >= 2:
            second.append(rid)
    rec = {"schema": "vsps.a_family_ks3.v1", "prereg_sha256": reg_sha, "runs": runs, "second_ks3_stop": second,
           "created_utc": stamp()}
    return {"KS3_RECORD_sha256": write_once(rec_dir / "KS3_RECORD.json", rec), "second_ks3_stop": second,
            "unplanned": {x["run"]: x["unplanned_stops"] for x in runs if x["unplanned_stops"]}}


def cv295_ladder_complete(reg: dict, outputs: Path) -> bool:
    """Six finished cv295 LADDER outputs, each equal to its sidecar: sha only (binary reads), no output parsed."""
    for rid in reg["families"]["cv295"]["LADDER"]:
        f = outputs / f"{rid}.preds.json"
        side = Path(str(f) + ".sha256")
        if not f.is_file() or not side.is_file() or side.read_bytes().split()[:1] != [sha(f).encode()]:
            return False
    return True


def stop_inputs(reg: dict, reg_sha: str, rec_dir: Path, outputs: Path) -> dict:
    """PREREG Section 10, the rule total over the cases (A4-3)."""
    sr = rec_dir / "STOP_RECORD.json"
    if sr.exists():
        rec = read_checked(sr, reg_sha)
        return {"stop": {"rule": rec["rule"], "counts": rec["counts"], "archived": rec["archived"]},
                "inputs": {"STOP_RECORD.json": sha(sr)}}
    ks = rec_dir / "KS3_RECORD.json"
    if not ks.exists():
        raise SystemExit("refused: no STOP_RECORD.json and no KS3_RECORD.json")
    rec = read_checked(ks, reg_sha)
    inputs = {"KS3_RECORD.json": sha(ks)}
    if rec["second_ks3_stop"] and not cv295_ladder_complete(reg, outputs):
        return {"stop": {"rule": "KS3", "counts": {"second_ks3_stop": rec["second_ks3_stop"]}, "archived": []},
                "inputs": inputs}
    return {"stop": None, "ks3_second": rec["second_ks3_stop"] or None, "inputs": inputs}


# ------------------------------------------------------------------------------------------------ scoring pieces
def boot(reg: dict, n: int) -> np.ndarray:
    dc = reg["design_constants"]
    return np.random.default_rng(dc["set_by_this_registration"]["bootstrap_seed"]).multinomial(
        n, np.full(n, 1.0 / n), size=dc["n_boot"]["value"]).astype(float)


def min_share(reg: dict):
    v = reg["design_constants"].get("min_clean_share")
    return None if v is None else v["value"]


def null_verdicts(r: dict, why: dict) -> dict:
    return {**r, "verdict": "NOT_EVALUABLE", "nulled": why, "parts": [{**p, "verdict": None} for p in r["parts"]]}


def with_min(r: dict, share, n_set: int) -> dict:
    """Clean minimum (PREREG Section 8, R3-7, M4-1): below it the compound is NOT_EVALUABLE, every part verdict null."""
    if share is None or "n_images" not in r or r["n_images"] >= share * n_set:
        return r
    return null_verdicts(r, {"rule": "clean minimum", "n_clean": r["n_images"], "n_set": n_set, "share": share})


def no_verdict(r: dict) -> dict:
    return {**{k: v for k, v in r.items() if k != "verdict"},
            "parts": [{k: v for k, v in p.items() if k != "verdict"} for p in r.get("parts", [])]}


def pred_by_id(reg: dict, pid: str) -> dict:
    return next(p for p in reg["predictions"] if p["id"] == pid)


def derived(reg: dict, ds, systems: list[str], lx: str, idx=None) -> dict:
    """G2B-E1, G2B-E2 and G2B-O1 with `systems` in place of LADDER; idx fixes the analysis set (TRUNC: the clean
    subset of the source run) by shadowing ds.clean_index for the call."""
    out = {}
    if idx is not None:
        ds.clean_index = lambda _systems, _clean: idx
    try:
        for pid in DERIVED:
            out[pid.removeprefix("G2B-")] = g.evaluate_prediction(reg, ds, pred_by_id(reg, pid), lx,
                                                                  {"LADDER": systems}, {pid: ["LADDER"]}, clean=True)
    finally:
        if idx is not None:
            del ds.clean_index
    return out


def fam_slope(reg: dict, ds, systems: list[str], gold: str, lx: str, idx: np.ndarray):
    dc = reg["design_constants"]
    n = len(idx)
    if n == 0 or any(s not in ds.caps for s in systems):
        return None
    gold = ds.complete if gold == "complete" else gold
    W = boot(reg, n)
    floor = dc["tp_floor"]["value"]
    pts = [g.scores(ds.rows(s, gold, lx), idx, np.ones((1, n))) for s in systems]
    reps = [g.scores(ds.rows(s, gold, lx), idx, W) for s in systems]
    return [float(g.stat_slope(pts, floor)[0]), g.ci(g.stat_slope(reps, floor), dc["ci_lo_percentile"]["value"],
                                                    dc["ci_hi_percentile"]["value"])]


def zero_share(ds, run: str, lx: str) -> float | None:
    """Share of the run's clean captions with no matched mention (N-6)."""
    caps = ds.caps.get(run, {})
    ment = ds.ment(run, lx)
    keep = [k for k, i in enumerate(ds.ids) if i in caps and g.is_clean(caps[i], "vi")]
    return None if not keep else sum(not ment[k] for k in keep) / len(keep)


def index_of(ds, ids: list[str]) -> np.ndarray:
    pos = {i: k for k, i in enumerate(ds.ids)}
    return np.array(sorted(pos[i] for i in ids if i in pos), int)


def trunc_block(reg: dict, ds, src: str, ladder_systems: list[str] | None) -> dict:
    """TRUNC / TRUNC-Q on one set: systems trunc1..trunc5 and full built in memory from `src` by o31.controls.truncate;
    three verdicts (E1, E2, O1) on the clean subset of the source run; clean minimum and collapse rule; per-k shares;
    the uv231 secondary lexicon and the LADDER-intersection variant without verdicts."""
    caps = ds.caps[src]
    systems = [f"{src}~trunc{k}" for k in range(1, K_MAX + 1)] + [f"{src}~full"]
    for k in range(1, K_MAX + 1):
        ds.caps[systems[k - 1]] = {i: controls.truncate(c, k) for i, c in caps.items()}
    ds.caps[systems[-1]] = dict(caps)
    lexes = list(ds.lex)
    lx = lexes[0]
    clean_ids = [i for i in ds.ids if i in caps and g.is_clean(caps[i], "vi")]
    idx = index_of(ds, clean_ids)
    nsent = {i: len(controls.sentences(caps[i])) for i in clean_ids}
    per_k = {}
    for k in range(1, K_MAX + 1):
        ment = dict(zip(ds.ids, ds.ment(systems[k - 1], lx)))
        cut = [i for i in clean_ids if nsent[i] > k]
        per_k[k] = {"share_fewer_than_k_sentences": sum(nsent[i] < k for i in clean_ids) / max(len(clean_ids), 1),
                    "n_cut": len(cut), "share_cut_with_zero_mentions": None if not cut else
                    sum(not ment[i] for i in cut) / len(cut)}
    two_plus = sum(nsent[i] >= 2 for i in clean_ids) / max(len(clean_ids), 1)
    coll = reg["design_constants"]["collapse_min_share"]["value"]
    out = {"source": src, "systems": systems, "n_clean_source": len(clean_ids), "n_set": len(ds.ids), "per_k": per_k,
           "collapse": {"share_two_or_more_sentences": two_plus, "threshold": coll, "not_evaluable": two_plus < coll}}
    res = derived(reg, ds, systems, lx, idx)
    share = min_share(reg)
    for sub, r in res.items():
        r = with_min(r, share, len(ds.ids))
        if out["collapse"]["not_evaluable"] and r.get("nulled") is None:
            r = null_verdicts(r, {"rule": "collapse", "share_two_or_more_sentences": two_plus})
        res[sub] = {**r, "registration": reg["prereg_id"]}
    out["verdicts"] = res
    if len(lexes) > 1:
        out["secondary_lexicon"] = {k: no_verdict(v) for k, v in derived(reg, ds, systems, lexes[1], idx).items()}
    if ladder_systems and all(s in ds.caps for s in ladder_systems):
        lidx = ds.clean_index(ladder_systems, True)
        out["ladder_intersection"] = {"n_images": len(lidx), **{k: no_verdict(v) for k, v in derived(
            reg, ds, systems, lx, lidx).items()}}
    return out


def bracket_af_b1(reg: dict, ds, lad: list[str], lx: str) -> dict:
    """AF-B1 (bracket "lower", verdict sign_gt_0) and the "upper" end, through bracket.g2b_bracket on the LADDER rows."""
    bracket.g = g
    dc = reg["design_constants"]
    idx = ds.clean_index(lad, True)
    mapped = ds.lex[lx]["mapped"]
    ctx = {"name": ds.name, "systems": lad, "idx": idx, "W": boot(reg, len(idx)), "scored": idx,
           "floor": dc["tp_floor"]["value"], "lo_q": dc["ci_lo_percentile"]["value"],
           "hi_q": dc["ci_hi_percentile"]["value"], "rows": {s: ds.rows(s, "oiv7_verified", lx) for s in lad},
           "mapped": {s: np.array([len(m & mapped) for m in ds.ment(s, lx)], float) for s in lad}}
    lo, up = bracket.g2b_bracket(ctx, "lower"), bracket.g2b_bracket(ctx, "upper")
    part = {"stat": "slope[oiv7_verified, bracket lower](LADDER)", "rule": "sign_gt_0", "delta": None,
            "point": lo["point"], "ci95": lo["ci95"], "verdict": g.verdict("sign_gt_0", lo["point"], lo["ci95"])}
    r = {"n_images": int(len(idx)), "n_images_full": len(ds.ids), "systems": lad, "parts": [part],
         "verdict": part["verdict"], "upper": {"point": up["point"], "ci95": up["ci95"]}}
    return {**with_min(r, min_share(reg), len(ds.ids)), "registration": reg["prereg_id"]}


def core_set(reg: dict, name: str, mine: dict, lang: dict, sets: dict, prefix_skip=("AF-",)) -> tuple:
    """score_g2b.score's per-set loop (lines 638-662), unchanged in order and keys; the clean minimum applied only
    when design_constants.min_clean_share exists; `registration` added to every prediction."""
    ds = g.Dataset(reg, name, mine, lang)
    fams = reg["families"][name]
    lexes = list(ds.lex)
    primary = lexes[0]
    share = min_share(reg)
    block = {"primary_lexicon": primary, "predictions": {}, "secondary_lexicon": {}, "sensitivity_full_set": {},
             "guard_shares": g.guard_shares(ds)}
    for pred in reg["predictions"]:
        if name not in pred["datasets"] or not pred["parts"] or pred["id"].startswith(prefix_skip):
            continue
        tag = {"registration": reg["prereg_id"]}
        block["predictions"][pred["id"]] = {**with_min(g.evaluate_prediction(
            reg, ds, pred, primary, fams, sets, clean=True), share, len(ds.ids)), **tag}
        block["sensitivity_full_set"][pred["id"]] = {**g.evaluate_prediction(reg, ds, pred, primary, fams, sets,
                                                                            clean=False), **tag}
        if len(lexes) > 1 and pred["id"] in SECONDARY_LEX:
            block["secondary_lexicon"][pred["id"]] = {**with_min(g.evaluate_prediction(
                reg, ds, pred, lexes[1], fams, sets, clean=True), share, len(ds.ids)), **tag}
    block["descriptive"] = g.descriptive(reg, ds, fams, primary, clean=True)
    if len(lexes) > 1:
        block["descriptive_secondary_lexicon"] = g.descriptive(reg, ds, fams, lexes[1], clean=True)
    verdicts = {k: v.get("verdict") for k, v in block["predictions"].items()}
    rmse = {gg: v["rmse_P"] for gg, v in block["descriptive"].get("golds", {}).items()}
    block["e1_e2_o1_all_pass"] = all(verdicts.get(k) == "PASS" for k in ("G2B-E1", "G2B-E2", "G2B-O1"))
    return ds, block, verdicts, rmse


def load_q3(reg: dict, names: list[str]) -> dict:
    """Qwen3-VL-8B G2-B outputs (sha-pinned backups, not committed): each equal to its registration pin, to its
    sidecar and to g2b_score.json outputs_sha256 (the S1 loader). Returns {run id: captions}."""
    q = reg["q3_ladder"]
    sf = ROOT / q["score_file"]["path"]
    if sha(sf) != q["score_file"]["sha256"]:
        raise SystemExit("refused: g2b_score.json differs from its pin")
    recorded = g.jload(sf)["outputs_sha256"]
    out = {}
    for rid in names:
        fn = f"{rid}.preds.json"
        f = ROOT / q["dir"] / fn
        h = sha(f)
        side = Path(str(f) + ".sha256")
        if h != q["files"][fn] or h != recorded.get(fn) or not side.is_file() \
                or side.read_text(encoding="utf-8").split()[:1] != [h]:
            raise SystemExit(f"refused: {fn} differs from its pin, its sidecar or g2b_score.json")
        out[rid] = g.read_captions(f)
    return out


def load_comparators(reg: dict) -> dict:
    caps = {}
    for recs in reg["comparators"].values():
        for rec in recs.values():
            if sha(ROOT / rec["path"]) != rec["sha256"]:
                raise SystemExit(f"comparator {rec['path']} differs from its pin")
            caps[rec["path"]] = g.read_captions(ROOT / rec["path"])
    return caps


def kd_extra(reg: dict, caps: dict, excluded: dict, outputs: Path) -> tuple[dict, list]:
    """The KD fields added to provenance_problems (PREREG Section 10): schema, decoder_sha256, batch_size,
    manifest_sha256 exclude; venv freeze, Python, generation config and multi-GPU segments are printed only."""
    meta, dev = {}, []
    seen: dict[str, dict] = {}
    for rid in [r["run_id"] for r in reg["runs"] if r["run_id"] in caps]:
        d = g.jload(outputs / f"{rid}.preds.json")
        ds_ = next(r["dataset"] for r in reg["runs"] if r["run_id"] == rid)
        want = {"schema": dfam.SCHEMA, "decoder_sha256": reg["decoder"]["sha256"],
                "batch_size": reg["model"]["run_overrides"]["batch_size"],
                "manifest_sha256": reg["datasets"][ds_]["manifest"]["sha256"]}
        probs = [f"{k}: {d.get(k)!r} != {v!r}" for k, v in want.items() if d.get(k) != v]
        if probs:
            excluded[rid] = probs
            del caps[rid]
            continue
        if d.get("venv_freeze_sha256") != reg["model"]["venv"]["freeze_sha256"]:
            dev.append({"run": rid, "field": "venv_freeze_sha256", "value": d.get("venv_freeze_sha256")})
        for k in ("python_version", "generation_config_sha256"):
            seen.setdefault(k, {}).setdefault(json.dumps(d.get(k)), []).append(rid)
        segs = d.get("segments") or []
        for k in ("gpu", "machine_id"):
            if len({s[k] for s in segs}) > 1:
                dev.append({"run": rid, "field": f"segments.{k}", "values": sorted({str(s[k]) for s in segs})})
        meta[rid] = {k: d[k] for k in ("n_tokens", "hit_max", "eos_found", "max_new_tokens")}
    for k, groups in seen.items():
        if len(groups) > 1:
            dev.append({"field": k, "runs_by_value": groups})
    return meta, dev


def cap_shares(meta: dict) -> dict:
    """N-7: share with hit_max (EOS excluded) and with n_tokens + eos_found = cap (the G2-B convention)."""
    out = {}
    for rid, m in meta.items():
        ids = list(m["hit_max"])
        out[rid] = {"hit_max_share": sum(bool(m["hit_max"][i]) for i in ids) / len(ids),
                    "capped_incl_eos_share": sum(m["n_tokens"][i] + bool(m["eos_found"][i]) == m["max_new_tokens"]
                                                 for i in ids) / len(ids)}
    return out


def load_af_runs(reg: dict, reg_sha: str, outputs: Path, c1_path: Path) -> tuple:
    """C1 record (sha-checked); runs marked not_decoded_by_C1 leave an in-memory copy of runs and RUNG before
    score_g2b.load_runs (R3-8), so KD fires only for real deviations; then the added KD fields."""
    c1 = read_checked(c1_path, reg_sha)
    not_dec = sorted(r for r, d in c1["runs"].items() if d == "not_decoded_by_C1")
    work = copy.deepcopy(reg)
    work["runs"] = [r for r in reg["runs"] if r["run_id"] not in not_dec]
    for s in SETS:
        if "RUNG" in work["families"][s]:
            work["families"][s]["RUNG"] = [x for x in work["families"][s]["RUNG"] if x not in not_dec]
    n_ids = {s: reg["datasets"][s]["n_images"] for s in SETS}
    caps, excluded = g.load_runs(work, outputs, n_ids)
    meta, deviations = kd_extra(work, caps, excluded, outputs)
    return work, caps, excluded, meta, deviations, c1, not_dec


def score_af(reg_path: Path, a) -> dict:
    reg, reg_sha = load_reg(reg_path)
    if a.out.exists():
        raise SystemExit(f"refused: {a.out} exists (one pass)")
    st = stop_inputs(reg, reg_sha, a.rec_dir, a.outputs_dir)
    base = {"schema": SCHEMA, "registration": reg["prereg_id"], "created_utc": stamp(), "prereg_sha256": reg_sha,
            "scorer_sha256": sha(Path(__file__)), "inputs": dict(st["inputs"])}
    if st["stop"]:
        result = {**base, "headline": headline_branch({}, stop=st["stop"]), "stop": st["stop"],
                  "table1": table1_rows({}, "stop", st["stop"]["rule"])}
        write_once(a.out, result)
        return {"branch": "STOP", "rule": st["stop"]["rule"]}
    check_reused(reg)
    dfam.bind_snapshot_record(reg, reg_sha, a.snapshot_record, a.snapshot_record_sha256)
    work, caps, excluded, meta, deviations, c1, not_dec = load_af_runs(reg, reg_sha, a.outputs_dir, a.c1)
    caps.update(load_comparators(reg))
    q3_names = [x for s in SETS for x in reg["families"][s]["Q3_LADDER"]]
    caps.update(load_q3(reg, q3_names))
    sets = g.analysis_families(reg)
    result = {**base, "inputs": {**base["inputs"], "snapshot_record": a.snapshot_record_sha256,
                                 "C1_DECISION.json": sha(a.c1),
                                 "outputs_sha256": {f.name: sha(f) for f in sorted(a.outputs_dir.glob("af_aya_*"))
                                                    if f.name.endswith(".preds.json")}},
              "excluded_runs": excluded, "not_decoded_by_C1": {r: c1["sets"][r.split("_")[2].split("-")[0]]["share"]
                                                               for r in not_dec},
              "deviations": deviations, "datasets": {}, "af": {}}
    verdicts, rmse, vt = {}, {}, {"primary": {}, "secondary_lexicon": {}, "af": {}}
    caps_meta = cap_shares(meta)
    facts: dict = {"cap": {}, "coverage": {}, "rung_not_run": [], "trunc_sources": []}
    for name in SETS:
        mine = {k: v for k, v in caps.items() if k.startswith(f"af_aya_{name}-") or k in
                {r["path"] for r in reg["comparators"][name].values()} or k in reg["families"][name]["Q3_LADDER"]}
        fams = work["families"][name]
        ds, block, verdicts[name], rmse[name] = core_set(work, name, mine, {}, sets)
        lexes = list(ds.lex)
        lad = fams["LADDER"]
        if name == "cv295":
            gd = block["descriptive"].get("golds", {})
            facts["b0"] = {"n_clean": block["descriptive"].get("n_images"), **{
                k: gd.get(v, {}).get("slope_F1_per_lnM") for k, v in (
                    ("s1", "refs1_randk"), ("s2", "refs_all"), ("s3", reg["golds"]["cv295"]["complete"]))}}
        vt["primary"][name] = block["predictions"]
        vt["secondary_lexicon"][name] = block["secondary_lexicon"]
        af: dict = {}
        if name == "xm600" and all(s in ds.caps for s in lad):
            af["AF-B1"] = bracket_af_b1(work, ds, lad, lexes[0])
        src = f"af_aya_{name}-detailed320-T0" if f"af_aya_{name}-detailed320-T0" in ds.caps else \
            f"af_aya_{name}-detailed-T0"
        if src in ds.caps:
            af["AF-T1"] = trunc_block(work, ds, src, lad)
            facts["trunc_sources"].append(name)
        if "RUNG" in fams:
            missing = [x for x in fams["RUNG"] if x not in ds.caps]
            if missing:
                af["AF-R1"] = {"not_run": True, "missing": {x: excluded.get(x, ["not decoded"]) for x in missing}}
                facts["rung_not_run"].append({"set": name, "reason": "runs missing", "missing": missing})
            else:
                r1 = derived(work, ds, fams["RUNG"], lexes[0])
                af["AF-R1"] = {"systems": fams["RUNG"], "verdicts": {
                    k: {**with_min(v, min_share(work), len(ds.ids)), "registration": reg["prereg_id"]}
                    for k, v in r1.items()}}
                for r in not_dec:
                    if r.startswith(f"af_aya_{name}-"):
                        facts["rung_not_run"].append({"set": name, "reason": "not decoded by C1",
                                                      "share": c1["sets"][name]["share"]})
        vt["af"][name] = af
        block["af_descriptive"] = describe(work, ds, fams, lad, lexes, meta, caps_meta)
        facts["cap"][name] = block["af_descriptive"]["cap_sentence"]
        facts["coverage"][name] = block["af_descriptive"]["coverage_sentence"]
        result["datasets"][name] = block
        result["af"][name] = af
    kill = g.kill_rules(work, verdicts, rmse, excluded)
    result["verdicts"] = verdicts
    result["kill_rules"] = kill
    result["counting"] = {s: {"fail_counts": True, "pass_is_unseen_output_support": s == "cv295"} for s in SETS}
    result["unseen_output_support"] = [p for p in PRIMARY if verdicts["cv295"].get(p) == "PASS"]
    kn1 = kill["KN1"]["datasets_with_E1_FAIL"]
    b3 = [s for s in SETS if any((vt["primary"][s].get(p) or {}).get("nulled", {}).get("rule") == "clean minimum"
                                 for p in PRIMARY)]
    vt_af = {"AF-B1": {s: vt["af"][s].get("AF-B1") for s in SETS}, "AF-T1": {s: vt["af"][s].get("AF-T1")
                                                                             for s in SETS},
             "AF-R1": {s: vt["af"][s].get("AF-R1") for s in SETS}}
    result["headline"] = headline_branch(vt["primary"], ks3_second=st["ks3_second"], kn1_sets=kn1, b3_sets=b3,
                                         facts=facts)
    result["table1"] = table1_rows({"primary": vt["primary"], "secondary_lexicon": vt["secondary_lexicon"],
                                    "af": vt_af}, "score", kn1_sets=kn1)
    write_once(a.out, result)
    return {"branch": result["headline"]["branch"], "verdicts": verdicts,
            "kill_rules": {k: v.get("fires") for k, v in kill.items()}, "increment": result["table1"]["increment"]}


def describe(reg: dict, ds, fams: dict, lad: list[str], lexes: list[str], meta: dict, caps_meta: dict) -> dict:
    """Descriptive outputs of PREREG Section 9 that score_g2b.descriptive does not give; printed whatever they show."""
    lx = lexes[0]
    out: dict = {"cap_shares": {r: caps_meta[r] for r in caps_meta if r in ds.caps},
                 "matcher_coverage": {lxx: {r: zero_share(ds, r, lxx) for r in lad + fams.get("Q3_LADDER", [])
                                            if r in ds.caps} for lxx in lexes}}
    golds = list(reg["golds"][ds.name]["variants"])
    if all(s in ds.caps for s in lad):
        idx = ds.clean_index(lad, True)
        out["jackknife"] = {gg: {left: fam_slope(reg, ds, [s for s in lad if s != left], gg, lx, idx) for left in lad}
                            for gg in golds}
        q3 = fams.get("Q3_LADDER", [])
        if q3 and all(s in ds.caps for s in q3):
            both = ds.clean_index(lad + q3, True)
            out["aya_vs_q3_same_intersection"] = {"n_images": len(both), "golds": {gg: {
                "aya": fam_slope(reg, ds, lad, gg, lx, both), "q3": fam_slope(reg, ds, q3, gg, lx, both)}
                for gg in golds}}
    rung = fams.get("RUNG", [])
    if rung and all(s in ds.caps for s in rung):
        ridx = ds.clean_index(rung, True)
        out["rung_without_short"] = {gg: fam_slope(reg, ds, [s for s in rung if "-short-" not in s], gg, lx, ridx)
                                     for gg in golds}
        d320, d0 = f"af_aya_{ds.name}-detailed320-T0", f"af_aya_{ds.name}-detailed-T0"
        if d320 in ds.caps:
            c320, c0 = ds.caps[d320], ds.caps[d0]
            both = [i for i in ds.ids if i in c320 and i in c0]
            out["detailed320_begins_with_detailed_T0"] = sum(c320[i].startswith(c0[i]) for i in both) / len(both)
    det = [r for r in lad if "-detailed-" in r and r in caps_meta]
    out["cap_sentence"] = {"runs": det, "p1": None if not det else 100 * float(np.mean(
        [caps_meta[r]["hit_max_share"] for r in det])), "p2": None if not det else 100 * float(np.mean(
            [caps_meta[r]["capped_incl_eos_share"] for r in det]))}
    out["cap_sentence"]["as_for_qwen3"] = out["cap_sentence"]["p2"] is not None and out["cap_sentence"]["p2"] >= 50
    cov = out["matcher_coverage"][lx]
    aya = [cov[r] for r in lad if cov.get(r) is not None]
    q3v = [cov[r] for r in fams.get("Q3_LADDER", []) if cov.get(r) is not None]
    out["coverage_sentence"] = {"aya_pct": 100 * float(np.mean(aya)) if aya else None,
                                "q3_pct": 100 * float(np.mean(q3v)) if q3v else None}
    return out


def truncq(reg_path: Path, a) -> dict:
    """TRUNC-Q (PREREG Section 6a): no run host, no snapshot record, no provenance_problems, no load_runs."""
    reg, reg_sha = load_reg(reg_path)
    if a.out.exists():
        raise SystemExit(f"refused: {a.out} exists (one pass)")
    check_reused(reg)
    tq = reg["truncq"]
    pairs = {(f, s) for f, d in tq["sources"].items() for s in d}
    dropped = {(d["family"], d["set"]) for d in tq.get("dropped", [])}
    allowed = {(f, s) for f, ss in TQ_SOURCES.items() for s in ss}
    if not pairs <= allowed or pairs & dropped or (pairs | dropped) != allowed:
        raise SystemExit("refused: TRUNC-Q sources differ from the registered four (or a dropped one is listed)")
    caps, inputs = {}, {}
    for f, s in sorted(pairs):
        src = tq["sources"][f][s]
        p = ROOT / src["path"]
        h = sha(p)
        if h != src["sha256"]:
            raise SystemExit(f"refused: TRUNC-Q source {src['path']} differs from its pin")
        if f == "TRUNC_Q3":
            load_q3(reg, [src["run_id"]])
        caps[(f, s)] = (src["run_id"], g.read_captions(p))
        inputs[src["path"]] = h
    out = {"schema": "vsps.a_family_truncq.v1", "registration": reg["prereg_id"], "licence": a.licence,
           "created_utc": stamp(), "prereg_sha256": reg_sha, "scorer_sha256": sha(Path(__file__)), "inputs": inputs,
           "dropped": tq.get("dropped", []), "families": {f: {} for f in TQ_SOURCES}, "followup": {},
           "label": {"form": tq["label_form"], "d3b_clause": {s: s != "cv295" for s in SETS}}}
    for (f, s), (rid, c) in sorted(caps.items()):
        mine = {rid: c}
        lad = None
        if f == "TRUNC_Q3":
            lad = reg["families"][s]["Q3_LADDER"]
            mine.update(load_q3(reg, [x for x in lad if x != rid]))
        ds = g.Dataset(reg, s, mine, {})
        out["families"][f][s] = trunc_block(reg, ds, rid, lad)
        out["followup"].setdefault(f, {})[s] = tq_followup(out["families"][f][s])
    out["table1"] = table1_truncq(out["families"], a.licence, reg["prereg_id"])
    write_once(a.out, out)
    return {"followup": out["followup"], "increment": out["table1"]["increment"]}


def not_run(reg_path: Path, a) -> dict:
    reg, reg_sha = load_reg(reg_path)
    out = {"schema": "vsps.a_family_not_run.v1", "registration": reg["prereg_id"], "prereg_sha256": reg_sha,
           "created_utc": stamp(), "statement": "registered, not run",
           "headline": {"branch": "N", "sentences": [{"id": "N"}]}, "table1": table1_rows({}, "not_run")}
    write_once(a.out, out)
    return {"branch": "N"}


def replay_g2b(reg_path: Path, outputs: Path, out_path: Path) -> dict:
    """SELFTEST S1: this driver on the G2-B registration (no from_record, no min_clean_share), prefix g2b_q3_, each
    output first checked against g2b_score.json outputs_sha256 and its sidecar."""
    reg = g.jload(reg_path)
    g.PREREG = Path(reg_path)
    ref = g.jload(ROOT / "data/results/g2b/g2b_score.json")["outputs_sha256"]
    for f in sorted(outputs.glob("g2b_q3_*")):
        if f.name.endswith((".sha256", ".partial.jsonl")):
            continue
        h = sha(f)
        side = Path(str(f) + ".sha256")
        if h != ref.get(f.name) or not side.is_file() or side.read_text(encoding="utf-8").split()[:1] != [h]:
            raise SystemExit(f"refused: {f.name} differs from g2b_score.json outputs_sha256 or its sidecar")
    lang = {r["run_id"]: ("en" if r["prompt_mode"].endswith("_en") else "vi") for r in reg["runs"]}
    n_ids = {s: reg["datasets"][s]["n_images"] for s in SETS}
    caps, excluded = g.load_runs(reg, outputs, n_ids)
    caps.update(load_comparators(reg))
    sets = g.analysis_families(reg)
    result = {"schema": g.SCHEMA, "created_utc": stamp(), "scorer_sha256": sha(Path(__file__)),
              "prereg_sha256": sha(reg_path), "outputs_sha256": {
                  f.name: sha(f) for f in sorted(outputs.glob("g2b_q3_*"))
                  if not f.name.endswith((".sha256", ".partial.jsonl"))}, "excluded_runs": excluded, "datasets": {}}
    verdicts, rmse = {}, {}
    for name in SETS:
        mine = {k: v for k, v in caps.items() if k.startswith(f"g2b_q3_{name}-") or k in
                {r["path"] for r in reg["comparators"][name].values()}}
        _, block, verdicts[name], rmse[name] = core_set(reg, name, mine, lang, sets, prefix_skip=())
        result["datasets"][name] = block
    result["verdicts"] = verdicts
    result["kill_rules"] = g.kill_rules(reg, verdicts, rmse, excluded)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return {"verdicts": verdicts}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    gp = sub.add_parser("gate")
    gp.add_argument("--step", required=True, choices=("first_slice", "c1", "sampled_slice"))
    gp.add_argument("--short", type=Path)
    gp.add_argument("--detailed", type=Path)
    gp.add_argument("--t0-dir", type=Path)
    gp.add_argument("--archive", type=Path, nargs="*")
    kp = sub.add_parser("ks3-record")
    kp.add_argument("--dir", type=Path, required=True)
    sp = sub.add_parser("score")
    sp.add_argument("--outputs-dir", type=Path, required=True)
    sp.add_argument("--snapshot-record", type=Path, required=True)
    sp.add_argument("--snapshot-record-sha256", required=True)
    sp.add_argument("--c1", type=Path, required=True)
    sp.add_argument("--out", type=Path, required=True)
    tp = sub.add_parser("truncq")
    tp.add_argument("--licence", required=True)
    tp.add_argument("--out", type=Path, required=True)
    np_ = sub.add_parser("not-run")
    np_.add_argument("--out", type=Path, required=True)
    rp = sub.add_parser("replay-g2b")
    rp.add_argument("--outputs-dir", type=Path, required=True)
    rp.add_argument("--out", type=Path, required=True)
    for p in (gp, kp, sp, tp, np_):
        p.add_argument("--reg", type=Path, required=True)
        p.add_argument("--rec-dir", type=Path, default=ROOT / "data/results/a_family")
    rp.add_argument("--reg", type=Path, default=g.PREREG)
    a = ap.parse_args()
    if a.cmd == "replay-g2b":
        print(json.dumps(replay_g2b(a.reg, a.outputs_dir, a.out)))
        return
    if a.cmd == "score":
        print(json.dumps(score_af(a.reg, a)))
    elif a.cmd == "truncq":
        print(json.dumps(truncq(a.reg, a)))
    elif a.cmd == "not-run":
        print(json.dumps(not_run(a.reg, a)))
    else:
        reg, reg_sha = load_reg(a.reg)
        print(json.dumps(run_gate(reg, reg_sha, a) if a.cmd == "gate" else ks3_record(reg, reg_sha, a.dir, a.rec_dir)))


if __name__ == "__main__":
    main()
