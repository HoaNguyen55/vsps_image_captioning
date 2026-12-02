#!/usr/bin/env python3
"""A-FAM self-tests (SELFTEST_PLAN.md of registration 2026-12-02_a_fam): synthetic worlds only, plus code mutants.

  python3 -I -B scripts/a_family/test_family.py RECORD.json            all synthetic groups, then every mutant
  python3 -I -B scripts/a_family/test_family.py RECORD.json --no-mutants
  python3 -I -B scripts/a_family/test_family.py --mutant M07           one mutant (child process; rc 1 = killed)
  python3 -I -B scripts/a_family/test_family.py RECORD.json --real REG.json --images NCS_DATA
        the real-data checks S1, S2, S3 (HEAD), S4a, S5, S6 (real list), S8 (real JSON): laptop at G1 only, under
        their own licence (S1 and S2 read references, golds and committed results); never on the PC

No synthetic group reads a reference, label, caption output or result file of the project. A mutant is killed only
when a named check of its group fails (an exception inside a check fails that check); an exception that escapes a
group is a CRASH, never a kill.
"""
from __future__ import annotations

import os
import sys

REC = {"on": False, "opens": []}


def _rec(event, args):
    if REC["on"] and event == "open" and isinstance(args[0], (str, bytes, os.PathLike)):
        REC["opens"].append((os.fsdecode(args[0]), args[1] if len(args) > 1 else None))


sys.addaudithook(_rec)

import argparse  # noqa: E402
import ast  # noqa: E402
import copy  # noqa: E402
import hashlib  # noqa: E402
import importlib.util  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import random  # noqa: E402
import re  # noqa: E402
import shutil  # noqa: E402
import subprocess  # noqa: E402
import tempfile  # noqa: E402
from pathlib import Path  # noqa: E402
from types import SimpleNamespace  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NEW = ("decode_family.py", "score_family.py", "push_family.py")


def install_mutant(spec: tuple | None) -> None:
    """Load the package modules, one of them from mutated source (its __file__ is the original path)."""
    sys.path[:0] = [str(HERE)]
    if spec is None:
        return
    _mid, fname, old, new = spec[:4]
    src = (HERE / fname).read_text(encoding="utf-8")
    if src.count(old) != 1:
        print(f"BAD_TARGET {spec[0]}: target occurs {src.count(old)} times")
        sys.exit(3)
    mod = importlib.util.module_from_spec(importlib.util.spec_from_loader(fname[:-3], loader=None))
    mod.__file__ = str(HERE / fname)
    sys.modules[fname[:-3]] = mod
    exec(compile(src.replace(old, new), str(HERE / fname), "exec"), mod.__dict__)


ARGS = sys.argv[1:]
MUTANT_ID = ARGS[ARGS.index("--mutant") + 1] if "--mutant" in ARGS else None

# ------------------------------------------------------------------------------------------------ mutants
MUTANTS = [
    ("M01", "score_family.py", '"parts": [{**p, "verdict": None} for p in r["parts"]]}', '"parts": r["parts"]}',
     "pure", "S7k R3-7"),
    ("M02", "score_family.py", 'return {**r, "verdict": "NOT_EVALUABLE", "nulled": why,', 'return {**r, "nulled": why,',
     "pure", "S7k R3-7"),
    ("M03", "score_family.py", 'hit = [k for k, x in enumerate(e.get("parts") or []) if x.get("verdict") == "FAIL"]',
     "hit = []", "pure", "S7k order"),
    ("M04", "score_family.py", 'work["runs"] = [r for r in reg["runs"] if r["run_id"] not in not_dec]',
     'work["runs"] = list(reg["runs"])', "load", "S7f"),
    ("M05", "score_family.py", "    g.PREREG = Path(path)\n", "    pass\n", "load", "S7g"),
    ("M06", "score_family.py", "    bracket.g = g\n", "    pass\n", "world", "S7"),
    ("M07", "score_family.py", 'REFUSE_COMPONENTS = frozenset({"vsps_labels", ".vsps_sealed", "topup1"})',
     "REFUSE_COMPONENTS = frozenset()", "hook", "S7i"),
    ("M08", "score_family.py", "p = os.path.realpath(os.fsdecode(args[0]))", "p = os.path.abspath(os.fsdecode(args[0]))",
     "hook", "S7i"),
    ("M09", "score_family.py", 'if reg_sha is not None and rec.get("prereg_sha256") != reg_sha:', "if False:",
     "stop", "S15"),
    ("M10", "score_family.py", "side.read_bytes().split()[:1] != [sha(f).encode()]:",
     "side.read_bytes().split()[:1] != [sha(f).encode()] or not g.jload(f):", "stop", "S15"),
    ("M11", "score_family.py", 'unplanned = sum(not s["planned_stop"] and s["last_index"] < n_img for s in segs)',
     'unplanned = sum(s["last_index"] < n_img for s in segs)', "stop", "S15"),
    ("M12", "score_family.py", '"rows_short": rs, "rows_detailed": rd}',
     '"rows_short": rs, "rows_detailed": rd, "first": rs[0]["captions"][0]}', "gates", "S11"),
    ("M13", "decode_family.py", 'if sums_text((p, e["sha256"]) for p, e in ents.items()) != text:', "if False:",
     "bind", "S14"),
    ("M14", "push_family.py", "if any(fnmatch.fnmatchcase(c.lower(), pat.lower()) for c in parts):", "if False:",
     "push", "S6"),
    ("M15", "score_family.py", '"not_evaluable": two_plus < coll}}', '"not_evaluable": False}}', "trunc", "S9"),
    ("M16", "score_family.py", "        r = with_min(r, share, len(ds.ids))\n        if out", "        if out",
     "trunc", "S9"),
    ("M17", "score_family.py", 'probs = [f"{k}: {d.get(k)!r} != {v!r}" for k, v in want.items() if d.get(k) != v]',
     "probs = []", "load", "S7c"),
    ("M18", "decode_family.py", "            if n != len(lines) - 1:\n                raise SystemExit(f\"{part}: corrupt",
     "            if True:\n                raise SystemExit(f\"{part}: corrupt", "bind", "S12"),
    ("M19", "decode_family.py", 'segs[-1]["last_index"] = rec["first_index"] - 1',
     'segs[-1]["last_index"] = rec["first_index"]', "bind", "S12"),
    ("M20", "score_family.py", 'n = len(failed) if rid == "R-AF1" else int(bool(failed))', "n = int(bool(failed))",
     "pure", "S7k"),
    ("M21", "score_family.py", 'return "TQ-O1F although positive" if e2 == "PASS" else "TQ-O1F"',
     'return "TQ-O1F"', "pure", "S13 followup"),
    ("M22", "score_family.py", 'if all(state[("cv295", p)] == "PASS" for p in PRIMARY):',
     'if all(state[("cv295", p)] == "PASS" for p in PRIMARY[:3]):', "pure", "S7k"),
    ("M23", "score_family.py", '"decode" if share >= reg["gates"]["C1"]["min_hit_max_share"]',
     '"decode" if share > reg["gates"]["C1"]["min_hit_max_share"]', "gates", "S11"),
    ("M24", "score_family.py", '"fires": cb < gate["min_clean_both"]', '"fires": cb <= gate["min_clean_both"]',
     "gates", "S11"),
    ("M25", "decode_family.py", 'if e.get("pin") != pin or have != pin["hash"]:', "if False:", "bind", "S14"),
    ("M26", "decode_family.py", '    if mode not in reg["decode"]["prompts"]:\n        raise SystemExit',
     '    if False:\n        raise SystemExit', "prompts", "S8"),
    ("M27", "score_family.py", 'REFUSE.update(os.path.realpath(ROOT / p) for p in reg["audit_hook"]["refuse_paths"])',
     "REFUSE.update([])", "hook", "S7i"),
    ("M28", "score_family.py", "if not pairs <= allowed or pairs & dropped or (pairs | dropped) != allowed:",
     "if False:", "truncq", "S13"),
    ("M29", "score_family.py", 'if rec["second_ks3_stop"] and not cv295_ladder_complete(reg, outputs):',
     'if rec["second_ks3_stop"]:', "stop", "S15"),
]
SPEC = next((m for m in MUTANTS if m[0] == MUTANT_ID), None)
if MUTANT_ID and SPEC is None:
    print(f"BAD_TARGET {MUTANT_ID}: unknown mutant")
    sys.exit(3)
install_mutant(SPEC)

import numpy as np  # noqa: E402
import decode_family as dfam  # noqa: E402
import score_family as sf  # noqa: E402  installs the scorer's audit hook before score_g2b, bracket, controls, numpy
import push_family as pf  # noqa: E402

g, dq, controls = sf.g, dfam.dq, sf.controls

# ------------------------------------------------------------------------------------------------ check registry
CHECKS: list[dict] = []


def check(name: str, cond, detail: str = "") -> bool:
    try:
        ok = bool(cond() if callable(cond) else cond)
    except BaseException as e:  # noqa: BLE001  a failing check, named; never swallowed silently
        ok, detail = False, f"{detail} raised {type(e).__name__}: {e}"
    CHECKS.append({"name": name, "ok": ok, "detail": detail})
    return ok


def refuses(fn) -> bool:
    try:
        fn()
    except SystemExit:
        return True
    return False


def sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def write_side(path: Path, obj) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    h = sha(path)
    Path(str(path) + ".sha256").write_text(f"{h}  {path.name}\n", encoding="utf-8")
    return h


# ------------------------------------------------------------------------------------------------ registration shape
SETS = sf.SETS
PKGS = {"torch": "2.5.1+cu121", "torchvision": "0.20.1+cu121", "transformers": "4.57.6", "accelerate": "1.15.0"}
FREEZE = "685ffe2a0100ce2489cccd77313d366fb1dce4455871a9d82f65aa139fa85784"
MNT = {"short": 60, "two": 160, "detailed": 160, "detailed320": 320}
P_PREFIX = {"short": "8870589c4a32307c", "two": "5e634d4ee5e037c8", "detailed": "0addb5dd720e4f24"}
DC = {"n_boot": {"value": 1000}, "equiv_delta_b": {"value": 0.05}, "intercept_delta_P": {"value": 2},
      "rmse_max_P": {"value": 3}, "n_random_subsets": {"value": 20}, "top_p": {"value": 0.95}, "top_k": {"value": 0},
      "sampling_seed": {"value": 42}, "ci_lo_percentile": {"value": 2.5}, "ci_hi_percentile": {"value": 97.5},
      "tp_floor": {"value": 1e-09}, "set_by_this_registration": {"bootstrap_seed": 0, "subset_seed": 1},
      "min_clean_share": {"value": 0.5}, "collapse_min_share": {"value": 0.5}}
L = "LADDER"
PREDS = [
    {"id": "G2B-E1", "datasets": list(SETS), "parts": [{"stat": f"slope[refs1_randk]({L})", "rule": "sign_lt_0"}]},
    {"id": "G2B-E2", "datasets": list(SETS), "parts": [{"stat": f"slope[complete]({L})", "rule": "sign_gt_0"}]},
    {"id": "G2B-O1", "datasets": list(SETS), "parts": [
        {"stat": f"slope[refs_all]({L}) - slope[refs1_randk]({L})", "rule": "sign_gt_0"},
        {"stat": f"slope[complete]({L}) - slope[refs_all]({L})", "rule": "sign_gt_0"}]},
    {"id": "G2B-P1", "datasets": list(SETS), "parts": [
        {"stat": f"b[refs_all]({L}) - b[refs1_randk]({L})", "rule": "sign_gt_0"},
        {"stat": f"b[complete]({L}) - b[refs_all]({L})", "rule": "sign_gt_0"}]},
    {"id": "G2B-NS", "datasets": list(SETS), "parts": []},
    {"id": "G2B-O2", "datasets": ["cv295", "uv231"], "parts": [
        {"stat": f"slope[refs{k + 1}_randk]({L}) - slope[refs{k}_randk]({L})", "rule": "sign_gt_0"} for k in (1, 2, 3)]
        + [{"stat": f"slope[refs_all]({L}) - slope[refs4_randk]({L})", "rule": "sign_gt_0"}]},
    {"id": "G2B-P3b", "datasets": list(SETS), "parts": [
        {"stat": "b[complete](T05_PAIR) - b[complete](GREEDY_VI)", "rule": "equiv_abs_le", "delta": 0.05},
        {"stat": "b[complete](T08_PAIR) - b[complete](GREEDY_VI)", "rule": "equiv_abs_le", "delta": 0.05},
        {"stat": "mres[complete](T08_PAIR | GREEDY_VI)", "rule": "sign_lt_0"}]},
    {"id": "G2B-P4", "datasets": list(SETS), "parts": [
        {"stat": "b[complete](GREEDY_VI) - b[complete](Q25_GREEDY)", "rule": "equiv_abs_le", "delta": 0.05},
        {"stat": "mres[complete](GREEDY_VI | Q25_GREEDY)", "rule": "diff_abs_gt", "delta": 2}]},
] + [{"id": i, "datasets": d, "parts": []} for i, d in (("AF-B1", ["xm600"]), ("AF-T1", list(SETS)),
                                                       ("AF-R1", ["cv295", "xm600"]), ("AF-TQ1", list(SETS)))]
KILL = [{"id": "K1", "rule": "G2B-P1 is FAIL on 2 or more of the 3 datasets (uv231 counts; primary lexicon)"},
        {"id": "K3", "rule": "rmse"}, {"id": "KN1", "rule": "E1"}, {"id": "KL", "rule": "clean"}, {"id": "KD", "rule": "KD"}]
GOLDS = {s: {"complete": "inst", "variants": ["refs1_randk", "refs2_randk", "refs3_randk", "refs4_randk", "refs_all",
                                              "inst", "inst+refs_all"]} for s in ("cv295", "uv231")}
GOLDS["xm600"] = {"complete": "oiv7_verified", "variants": ["refs1_randk", "refs_all", "oiv7_verified"]}
REFUSE_SYN = ["data/results/a_cert/labels/A_CERT_LABELS.json", "data/results/a_cert/keys/A_CERT_KEY.json",
              "manuscript/prereg/2026-11-11_xm600_gold_completion/assignment.json",
              "manuscript/prereg/2026-11-11_xm600_gold_completion/overlap_images.txt",
              "manuscript/prereg/2026-11-11_xm600_gold_completion/overlap_r2/assignment.json",
              "manuscript/prereg/2026-11-11_xm600_gold_completion/practice.json",
              "manuscript/prereg/2026-11-12_b_fecert/results/b_work/PLANT_KEY.json"]
TQ_PATHS = {"TRUNC_Q3": {s: f".session_backup/2026-10-20/g2b_score/outputs/g2b_q3_{s}-detailed-T0.preds.json"
                         for s in SETS}, "TRUNC_Q25": {"xm600": "data/results/xm3600/xm3600_zeroshot-detailed.preds.json"}}
REQUIRED = {  # PREREG 13.3: the v3 never-pushed list and the UML "never" rows, as the registration text names them
    "paths": ["data/datasets/*/test_data.json", "data/xm3600/oiv7_labels.json", "data/xm3600/vi_oiv7_map.json",
              "data/coco_probe/instance_gold.json", "data/uitviic/instance_gold.json",
              "data/results/a_dchecks/freeze/instance_gold_full5000.json", "data/xm3600/manifest.json",
              "manuscript/prereg/2026-11-12_a_e3_arm/topup1/assignment.json",
              "manuscript/prereg/2026-11-12_a_e3_arm/topup1/practice.json",
              "manuscript/prereg/2026-11-12_a_e3_arm/topup1/overlap_images_topup1.txt",
              "data/results/a_n2/a_n2_run.json"] + [p for d in TQ_PATHS.values() for p in d.values()],
    "components": ["vsps_labels*", ".vsps_sealed", "topup1", ".git", "*gold*"],
    "names": ["dataset_coco.json", "captions_*.json", "ae3_*", "g2b_q3_*", "xm3600_zeroshot-*", "*.preds.json",
              "*.samples.jsonl"]}
NEVER = {"paths": REQUIRED["paths"] + REFUSE_SYN, "components": REQUIRED["components"], "names": REQUIRED["names"],
         "name_except": ["af_aya_*"]}
ALLOW_PATHS = ["scripts/a_family/decode_family.py", "scripts/lb/decode_hf_vlm.py", "scripts/g2b/decode_qwen3vl.py",
               "scripts/evaluate.py", "rescap/__init__.py", "rescap/metrics.py", "rescap/repro.py", "rescap/vocab.py",
               "rescap/vlm/__init__.py", "rescap/vlm/base.py", "rescap/vlm/mock.py", "rescap/vlm/qwen_vl.py",
               "rescap/vlm/registry.py", "rescap/vlm/vintern.py"]
MANIFESTS = {"cv295": "data/lb/sets/cv295.tsv", "uv231": "data/lb/sets/uitviic_test.tsv",
             "xm600": "manuscript/prereg/2026-11-12_a_e3_arm/xm600.tsv"}
REUSED_NAMES = {  # PREREG 14.2: called and not-called functions of the reused files
    "matchers", "rows", "oiv7_rows", "scores", "stat_slope", "stat_b", "residuals", "verdict", "compound", "Dataset",
    "evaluate_prediction", "descriptive", "guard_shares", "kill_rules", "load_runs", "read_captions", "is_clean",
    "provenance_problems", "check_pins", "prompt_text", "generation_kwargs", "decode_items", "open_partial", "run_key",
    "sha256_file", "utc", "load_prereg", "dataset_items", "provenance", "write_output", "load", "check_snapshot",
    "manifest_items", "packages", "make_generate", "decode_run", "git", "fetch", "g2b_scores", "g2b_bracket",
    "load_modules", "gate", "run", "sentences", "truncate", "PROMPTS"}


def prompt_shas() -> dict:
    tree = ast.parse((ROOT / "scripts/evaluate.py").read_text(encoding="utf-8"))
    table = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
                 and any(getattr(t, "id", "") == "PROMPTS" for t in n.targets))
    out = {m: hashlib.sha256(table[m].encode("utf-8")).hexdigest() for m in ("short", "two", "detailed")}
    return {**{m: {"text_sha256": h} for m, h in out.items()},
            "detailed320": {"text_sha256": out["detailed"], "prompt_of": "detailed"}}


def run_ids(prefix: str, s: str) -> list[str]:
    return [f"{prefix}{s}-{m}-T{t}" for t in ("0", "05", "08") for m in ("short", "detailed")]


def synthetic_reg(root: Path, pins: dict, n: int) -> dict:
    runs, fams = [], {}
    for s in SETS:
        for t in ("0", "05", "08"):
            for m in ("short", "detailed"):
                runs.append({"run_id": f"af_aya_{s}-{m}-T{t}", "dataset": s, "prompt_mode": m,
                             "temperature": {"0": 0.0, "05": 0.5, "08": 0.8}[t], "sequences_per_image": 1})
        lad = run_ids("af_aya_", s)
        fams[s] = {"LADDER": lad, "GREEDY_VI": lad[:2], "T05_PAIR": lad[2:4], "T08_PAIR": lad[4:6],
                   "Q25_GREEDY": [f"q25/{s}-short.preds.json", f"q25/{s}-detailed.preds.json"],
                   "Q3_LADDER": run_ids("g2b_q3_", s)}
        if s != "uv231":
            for m in ("two", "detailed320"):
                runs.append({"run_id": f"af_aya_{s}-{m}-T0", "dataset": s, "prompt_mode": m, "temperature": 0.0,
                             "sequences_per_image": 1})
            fams[s]["RUNG"] = [f"af_aya_{s}-short-T0", f"af_aya_{s}-two-T0", f"af_aya_{s}-detailed-T0",
                               f"af_aya_{s}-detailed320-T0"]
    return {
        "schema": dfam.REG_SCHEMA, "prereg_id": "2026-12-02_a_fam", "reused": {},
        "decoder": {"path": "scripts/a_family/decode_family.py", "sha256": sha(HERE / "decode_family.py")},
        "model": {"hub_id": "CohereLabs/aya-vision-8b", "revision": "d7601ac8fd3baf6f59c5fc9514c618ef0f24268f",
                  "registry_block": {"files": pins, "processor_kwargs": {}, "attn_implementation": "sdpa",
                                     "dtype": "bfloat16"}, "run_overrides": {"batch_size": 1},
                  "checksum_manifest": {"sha256": None, "from_record": "data/results/a_family/g1s_snapshot.json",
                                        "rule": "PREREG Section 4"}, "venv": {"packages": PKGS, "freeze_sha256": FREEZE}},
        "decode": {"max_new_tokens": MNT, "prompts": prompt_shas()}, "design_constants": DC,
        "datasets": {s: {"n_images": n, "manifest": {"path": f"data/lb/sets/{s}.tsv", "sha256": sha(
            root / f"data/lb/sets/{s}.tsv")}, "image_dir": s} for s in SETS},
        "golds": GOLDS, "runs": runs, "families": fams,
        "comparators": {s: {m: {"path": f"q25/{s}-{m}.preds.json", "sha256": sha(root / f"q25/{s}-{m}.preds.json")}
                            for m in ("short", "detailed")} for s in SETS},
        "q3_ladder": {"dir": "q3", "score_file": {"path": "q3/g2b_score.json", "sha256": sha(root / "q3/g2b_score.json")},
                      "files": json.loads((root / "q3/g2b_score.json").read_text())["outputs_sha256"]},
        "analysis_plan": {"analysis_set_families": {
            "G2B-E1, G2B-E2, G2B-O1, G2B-P1, G2B-NS, G2B-O2, G2B-P3b, K3, descriptive LADDER tables": ["LADDER"],
            "G2B-P4": ["GREEDY_VI", "Q25_GREEDY"]}},
        "predictions": [{**p, "registration": "2026-12-02_a_fam"} for p in PREDS], "kill_rules": KILL,
        "gates": {"KS1": {"n": 10, "min_clean_both": 8}, "KS1b": {"min_share": 0.65},
                  "KS1c": {"n": 10, "min_clean_both": 7}, "C1": {"min_hit_max_share": 0.5},
                  "KS2": {"cap_h": {"without_rung": 10, "with_rung": 13},
                          "captions": {"short": 3378, "detailed": 3378, "two": 895, "detailed320": 895},
                          "per_caption": {"short": ["short", 1], "detailed": ["detailed", 1], "two": ["detailed", 1],
                                          "detailed320": ["detailed", 2]}}},
        "queue": [{"step": "first_slice", "runs": ["af_aya_cv295-short-T0", "af_aya_cv295-detailed-T0"],
                   "stop_after": 10, "planned_stop": True}],
        "truncq": {"sources": {"TRUNC_Q3": {s: {"run_id": f"g2b_q3_{s}-detailed-T0",
                                                "path": f"q3/g2b_q3_{s}-detailed-T0.preds.json",
                                                "sha256": sha(root / f"q3/g2b_q3_{s}-detailed-T0.preds.json")}
                                            for s in SETS},
                               "TRUNC_Q25": {"xm600": {"run_id": "xm3600_zeroshot-detailed",
                                                       "path": "q25/xm600-detailed.preds.json",
                                                       "sha256": sha(root / "q25/xm600-detailed.preds.json")}}},
                   "dropped": [], "label_form": "first"},
        "audit_hook": {"refuse_paths": REFUSE_SYN}, "custody": {"never_on_run_host": NEVER}, "push_allowlist": []}


# ------------------------------------------------------------------------------------------------ synthetic world
VOC = [f"obj_{c}{d}" for c in "abcdefgh" for d in "0123"]
MAPPED = set(VOC[:-4])


def lex(c: str) -> set:
    return set(re.findall(r"obj_[a-z0-9]+", c or ""))


def caption(order: list[str], m: int, english: bool = False) -> str:
    if english:
        return "A photo of " + " and ".join(order[:max(m, 1)]) + "."
    return "Ảnh đẹp." if m == 0 else f"Ảnh có {order[0]}." + "".join(f" Có {x}." for x in order[1:m])


AYA_M = {"short-T0": lambda k: 1, "short-T05": lambda k: 0 if k % 10 == 0 else 2, "short-T08": lambda k: 1 + k % 2,
         "detailed-T0": lambda k: 4, "detailed-T05": lambda k: 4 + k % 2, "detailed-T08": lambda k: 5 + k % 3,
         "two-T0": lambda k: 2, "detailed320-T0": lambda k: 7}
Q3_M = {"short-T0": lambda k: 1, "short-T05": lambda k: 1 + k % 2, "short-T08": lambda k: 2,
        "detailed-T0": lambda k: 3 + k % 2, "detailed-T05": lambda k: 4, "detailed-T08": lambda k: 5}


def make_images(s: str, n: int, rnd: random.Random) -> dict:
    ids = [f"{k:016x}" for k in range(1, n + 1)] if s == "xm600" else [str(100 + k) for k in range(n)]
    imgs = []
    for _ in ids:
        objs = rnd.sample(VOC, 7)
        true, false = objs[:4], objs[4:]
        n_refs = rnd.choice([2, 3]) if s == "xm600" else 5
        imgs.append({"true": set(true), "order": [true[0], true[1], false[0], true[2], false[1], true[3], false[2]],
                     "refs": [set(rnd.sample(true, rnd.randint(1, 3))) for _ in range(n_refs)],
                     "status": {true[0]: "present", true[1]: "present", true[2]: "present", false[0]: "absent",
                                false[1]: "absent"}})
    return {"ids": ids, "imgs": imgs}


def context(s: str, w: dict) -> dict:
    refs, comp = [im["refs"] for im in w["imgs"]], [im["true"] for im in w["imgs"]]
    if s == "xm600":
        return {"ids": w["ids"], "lexicons": {"objects_in": {"refs": refs, "oiv7": [im["status"] for im in w["imgs"]],
                                                             "mapped": set(MAPPED)}}}
    lx = {"coco80": {"refs": refs, "complete": comp}}
    if s == "uv231":
        lx["objects_in"] = {"refs": refs, "complete": comp}
    return {"ids": w["ids"], "lexicons": lx}


def patch_g(root: Path, ctx: dict) -> None:
    """Synthetic matchers and contexts; score_g2b looks these up at call time."""
    g.MATCH["coco80"] = {"vi": lex, "en": lex}
    g.MATCH["objects_in"] = {"vi": lex}
    g.ROOT = root
    sf.ROOT = root
    g.coco_context = lambda _ids: ctx["cv295"]
    g.uitviic_context = lambda: ctx["uv231"]
    g.xm3600_context = lambda: ctx["xm600"]


def prov_for(reg: dict, reg_sha: str, run: dict, sums: str, n: int) -> dict:
    sampled = run["temperature"] != 0
    mode = run["prompt_mode"]
    seg = {"first_index": 1, "last_index": n, "machine_id": "m1", "gpu": "RTX 3090", "started_utc": "a",
           "finished_utc": "b", "planned_stop": False}
    return {"schema": dfam.SCHEMA, "prereg_id": reg["prereg_id"], "prereg_sha256": reg_sha,
            "decoder_sha256": reg["decoder"]["sha256"], "run_id": run["run_id"], "backbone": reg["model"]["hub_id"],
            "revision": reg["model"]["revision"], "dataset": run["dataset"], "prompt_mode": mode,
            "temperature": run["temperature"], "sequences_per_image": 1, "max_new_tokens": MNT[mode],
            "top_p": 0.95 if sampled else None, "top_k": 0 if sampled else None, "seed": 42 if sampled else None,
            "packages": PKGS, "snapshot_SHA256SUMS": sums, "n_images": n,
            "prompt_text_sha256": reg["decode"]["prompts"][mode]["text_sha256"], "batch_size": 1,
            "manifest_sha256": reg["datasets"][run["dataset"]]["manifest"]["sha256"], "venv_freeze_sha256": FREEZE,
            "python_version": "3.10.12", "generation_config": {"bos_token_id": 2}, "generation_config_sha256": "c" * 64,
            "generate_kwargs": {}, "template_first": "t", "template_first_sha256": "t" * 64, "git_head": "h",
            "code_SHA256SUMS_sha256": "s" * 64, "snapshot_record_sha256": "r" * 64, "machine_id": "m1",
            "gpu": "RTX 3090", "resumed": False, "segments": [seg], "started_utc": "a", "finished_utc": "b"}


def aya_rows(s: str, run_id: str, w: dict) -> list[dict]:
    key = run_id.split("-", 1)[1]
    cap = MNT[key.split("-")[0]]
    out = []
    for k, i in enumerate(w["ids"]):
        m = AYA_M[key](k)
        nt = cap if ("detailed" in key and k % 2 == 0) else min(100, cap - 1)
        out.append({"image_id": i, "captions": [caption(w["imgs"][k]["order"], m)], "image_sha256": "0" * 64,
                    "n_tokens": {"n_tokens": nt, "hit_max": nt == cap, "eos_found": nt < cap, "gen_s": 0.5}})
    return out


WORLD: dict = {}


def build_world(n: int = 30) -> dict:
    """A temp project root: manifests, Q25 and Q3 outputs, a synthetic 13-file snapshot, the registration, the
    pre-decode record, Aya outputs (cv295 RUNG complete; xm600 detailed320 not decoded by C1), C1 and KS3 records."""
    if WORLD:
        return WORLD
    root = Path(tempfile.mkdtemp(prefix="afam_world_"))
    rnd = random.Random(7)
    worlds = {s: make_images(s, n, rnd) for s in SETS}
    ctx = {s: context(s, worlds[s]) for s in SETS}
    for s in SETS:
        p = root / f"data/lb/sets/{s}.tsv"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("".join(f"{i}\t{i}.jpg\t{'0' * 64}\n" for i in worlds[s]["ids"]), encoding="utf-8")
        for m, c in (("short", 1), ("detailed", 3)):
            write_side(root / f"q25/{s}-{m}.preds.json", {"predictions": {
                i: caption(worlds[s]["imgs"][k]["order"], c) for k, i in enumerate(worlds[s]["ids"])}})
    (root / "data/coco_probe").mkdir(parents=True, exist_ok=True)
    (root / "data/coco_probe/probe_val2017_ids.txt").write_text("\n".join(worlds["cv295"]["ids"]) + "\n")
    outs = {}
    for s in SETS:
        for rid in run_ids("g2b_q3_", s):
            key = rid.split("-", 1)[1]
            fn = f"{rid}.preds.json"
            outs[fn] = write_side(root / "q3" / fn, {"predictions": {
                i: caption(worlds[s]["imgs"][k]["order"], Q3_M[key](k)) for k, i in enumerate(worlds[s]["ids"])}})
    (root / "q3/g2b_score.json").write_text(json.dumps({"outputs_sha256": outs}), encoding="utf-8")
    snap = root / "snap"
    snap.mkdir()
    pins = {}
    for k in range(13):
        name = f"f{k:02d}.{'safetensors' if k < 5 else 'json'}"
        (snap / name).write_bytes(f"synthetic snapshot file {k}".encode())
        pins[name] = {"kind": "sha256", "hash": sha(snap / name)} if k < 5 else \
            {"kind": "git_blob", "hash": dfam.hv.git_blob_sha1(snap / name)}
    reg = synthetic_reg(root, pins, n)
    reg_path = root / "reg/A_FAM_REG.json"
    reg_path.parent.mkdir(parents=True)
    reg_path.write_text(json.dumps(reg, indent=1, ensure_ascii=False), encoding="utf-8")
    reg_sha = sha(reg_path)
    record = root / reg["model"]["checksum_manifest"]["from_record"]
    record.parent.mkdir(parents=True, exist_ok=True)
    rec_sha = dfam.snapshot_record(reg_path, snap, record, "fetched", defaults=lambda _s: {"fields": {}})
    sums = json.loads(record.read_text())["SHA256SUMS_sha256"]
    out_dir = root / "out"
    out_dir.mkdir()
    for r in reg["runs"]:
        if r["run_id"] == "af_aya_xm600-detailed320-T0":
            continue
        dfam.write_af_output(out_dir / f"{r['run_id']}.preds.json", prov_for(reg, reg_sha, r, sums, n),
                             aya_rows(r["dataset"], r["run_id"], worlds[r["dataset"]]))
    rec_dir = root / "rec"
    c1 = {"schema": "vsps.a_family_c1.v1", "prereg_sha256": reg_sha,
          "sets": {"cv295": {"share": 0.5}, "uv231": {"share": 0.5}, "xm600": {"share": 0.3}},
          "runs": {"af_aya_cv295-detailed320-T0": "decode", "af_aya_xm600-detailed320-T0": "not_decoded_by_C1"}}
    write_side(rec_dir / "C1_DECISION.json", c1)
    write_side(rec_dir / "KS3_RECORD.json", {"schema": "vsps.a_family_ks3.v1", "prereg_sha256": reg_sha, "runs": [],
                                             "second_ks3_stop": []})
    patch_g(root, ctx)
    WORLD.update(root=root, reg=reg, reg_path=reg_path, reg_sha=reg_sha, record=record, rec_sha=rec_sha, sums=sums,
                 out=out_dir, rec=rec_dir, worlds=worlds, ctx=ctx, snap=snap, n=n)
    return WORLD


def ns(w: dict, **kw) -> SimpleNamespace:
    base = dict(outputs_dir=w["out"], snapshot_record=w["record"], snapshot_record_sha256=w["rec_sha"],
                c1=w["rec"] / "C1_DECISION.json", rec_dir=w["rec"], out=w["root"] / f"res/AF_{random.random()}.json")
    return SimpleNamespace(**{**base, **kw})


def bound_reg(w: dict) -> tuple[dict, str]:
    reg, reg_sha = sf.load_reg(w["reg_path"])
    dfam.bind_snapshot_record(reg, reg_sha, w["record"], w["rec_sha"])
    return reg, reg_sha


def copy_outputs(w: dict) -> Path:
    d = Path(tempfile.mkdtemp(prefix="afam_out_", dir=w["root"]))
    for f in w["out"].iterdir():
        shutil.copy2(f, d / f.name)
    return d


def ols(x, y) -> float:
    mx, my = sum(x) / len(x), sum(y) / len(y)
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / sum((a - mx) ** 2 for a in x)


def hand(ment: dict, gold, systems: list[str], oiv7: list | None = None, mapped=None, mode: str = "registered"):
    """Plain reference: per system P, R, F1 (mixed F1 for one gold variant; F1_pos for OIV7), M; slope of 100 F1 on
    ln M and the exponent b (ln TP on ln M)."""
    xs, fs, ts = [], [], []
    for s in systems:
        m = ment[s]
        msum = sum(len(a) for a in m)
        if oiv7 is None:
            tp = sum(len(a & gg) for a, gg in zip(m, gold))
            rec = [len(a & gg) / len(gg) for a, gg in zip(m, gold) if gg]
            P, R = tp / msum, sum(rec) / len(rec)
        else:
            pres = [{c for c, v in st.items() if v == "present"} for st in oiv7]
            absn = [{c for c, v in st.items() if v == "absent"} for st in oiv7]
            pm = sum(len(a & mapped & p) for a, p in zip(m, pres))
            am = sum(len(a & mapped & q) for a, q in zip(m, absn))
            mp = sum(len(a & mapped) for a in m)
            R = pm / sum(len(p) for p in pres)
            P = {"registered": pm / (pm + am), "lower": pm / mp, "upper": (mp - am) / mp}[mode]
        F = 2 * P * R / (P + R) if P + R else 0.0
        M = msum / len(m)
        xs.append(math.log(M))
        fs.append(100 * F)
        ts.append(math.log(max(P * M, 1e-9)))
    return ols(xs, fs), ols(xs, ts)


# ------------------------------------------------------------------------------------------------ verdict fixtures
def ent(v="PASS", parts=None, point=0.5):
    parts = parts or [v]
    return {"verdict": v, "parts": [{"verdict": p, "point": point, "ci95": [point - 1, point + 1]} for p in parts]}


NPARTS = {"G2B-E1": 1, "G2B-E2": 1, "G2B-O1": 2, "G2B-P1": 2, "G2B-O2": 4, "G2B-P3b": 3, "G2B-P4": 2}


def vt_pass() -> dict:
    prim = {s: {p: ent("PASS", ["PASS"] * NPARTS[p]) for p in NPARTS if s in next(
        x["datasets"] for x in PREDS if x["id"] == p)} for s in SETS}
    sec = {"uv231": {p: ent("PASS", ["PASS"] * NPARTS[p]) for p in sf.SECONDARY_LEX}}
    tri = {"verdicts": {k: ent("PASS", ["PASS"] * (2 if k == "O1" else 1)) for k in ("E1", "E2", "O1")}}
    af = {"AF-B1": {"xm600": ent("PASS")}, "AF-T1": {s: copy.deepcopy(tri) for s in SETS},
          "AF-R1": {s: copy.deepcopy(tri) for s in ("cv295", "xm600")}}
    return {"primary": prim, "secondary_lexicon": sec, "af": af}


def setv(vt: dict, s: str, p: str, parts: list, kind: str = "primary") -> None:
    vt[kind][s][p] = ent(g.compound(parts) if all(parts) else "NOT_EVALUABLE", parts)


def branch_of(vt: dict, **kw) -> dict:
    kill = g.kill_rules(WORLD["reg"], {s: {p: e.get("verdict") for p, e in vt["primary"][s].items()} for s in SETS},
                        {}, {})
    return {"h": sf.headline_branch(vt["primary"], kn1_sets=kill["KN1"]["datasets_with_E1_FAIL"], **kw),
            "t": sf.table1_rows(vt, "score", kn1_sets=kill["KN1"]["datasets_with_E1_FAIL"]), "kill": kill}


def ids_of(h: dict) -> list[str]:
    return [x["id"] for x in h["sentences"]]


# ------------------------------------------------------------------------------------------------ groups
def group_pure() -> None:
    """S7(j), S7(k) headline branch and Table 1 rows, S7(l) cap shares, S13 Table 1 rows and TQ follow-up."""
    build_world()
    r = branch_of(vt_pass())
    check("S7k all PASS -> B0 with the replacement; Table 1 +0", r["h"]["branch"] == "B0" and r["h"]["replacement"]
          == {"clauses": []} and r["t"]["increment"] == 0 and all(x["verdict_cell"] == "PASS" for x in r["t"]["rows"])
          and len(r["t"]["rows"]) == 12)
    cases = [("cv295 PASS, xm600 E2 FAIL -> MIXED, BM names xm600 E2 first, +1", [("xm600", "G2B-E2", ["FAIL"])],
              "MIXED", "G2B-E2@xm600", 1),
             ("cv295 P1 FAIL -> MIXED (no B0), +1", [("cv295", "G2B-P1", ["PASS", "FAIL"])], "MIXED",
              "G2B-P1, step 2@cv295", 1),
             ("uv231 P1 step 2 FAIL -> MIXED, +1", [("uv231", "G2B-P1", ["PASS", "FAIL"])], "MIXED",
              "G2B-P1, step 2@uv231", 1),
             ("uv231 O1 step 1 FAIL only -> MIXED, +1", [("uv231", "G2B-O1", ["FAIL", "PASS"])], "MIXED",
              "G2B-O1, step 1@uv231", 1),
             ("two FAILs (cv295 O1 step 1, xm600 E2) -> BM orders xm600 E2 first, +2",
              [("cv295", "G2B-O1", ["FAIL", "PASS"]), ("xm600", "G2B-E2", ["FAIL"])], "MIXED", "G2B-E2@xm600", 2),
             ("E2 FAIL on uv231 and xm600 counts once (A10), +1",
              [("uv231", "G2B-E2", ["FAIL"]), ("xm600", "G2B-E2", ["FAIL"])], "MIXED", "G2B-E2@uv231", 1)]
    for name, edits, br, first, inc in cases:
        vt = vt_pass()
        for s, p, parts in edits:
            setv(vt, s, p, parts)
        r = branch_of(vt)
        bm = next((x for x in r["h"]["sentences"] if x["id"] == "BM"), {"failures": [{}]})
        got = [f"{f['label']}@{f['set']}" for f in bm["failures"]] if bm.get("failures") and bm["failures"][0] else []
        check(f"S7k {name}", r["h"]["branch"] == br and got[:1] == [first] and r["h"]["replacement"] is None
              and r["t"]["increment"] == inc and {"BM", "S1-MIX", "MA-MIX"} <= set(ids_of(r["h"])),
              f"branch {r['h']['branch']} first {got[:1]} inc {r['t']['increment']}")
    vt = vt_pass()
    setv(vt, "cv295", "G2B-O1", ["FAIL", "PASS"])
    setv(vt, "xm600", "G2B-E2", ["FAIL"])
    bm = next(x for x in branch_of(vt)["h"]["sentences"] if x["id"] == "BM")
    check("S7k order: failures listed at part level in the registered order",
          [f"{f['label']}@{f['set']}" for f in bm["failures"]] == ["G2B-E2@xm600", "G2B-O1, step 1@cv295"])
    vt = vt_pass()
    setv(vt, "uv231", "G2B-E2", ["INCONCLUSIVE"])
    r = branch_of(vt)
    check("S7k uv231 E2 INCONCLUSIVE -> B0 with the clause", r["h"]["branch"] == "B0" and r["h"]["replacement"][
        "clauses"] == [{"set": "uv231", "prediction": "G2B-E2", "state": "INCONCLUSIVE"}] and r["t"]["increment"] == 0)
    # R3-7, M4-2: xm600 below the clean minimum with would-be FAILs of E1 and P1
    vt = vt_pass()
    for p, parts in (("G2B-E1", ["FAIL"]), ("G2B-P1", ["PASS", "FAIL"]), ("G2B-E2", ["PASS"]), ("G2B-O1", ["PASS"] * 2)):
        raw = {**ent(g.compound(parts), parts), "n_images": 200}
        vt["primary"]["xm600"][p] = sf.with_min(raw, 0.5, 600)
    r = branch_of(vt, b3_sets=["xm600"])
    check("S7k R3-7 xm600 below the minimum: parts null, compounds NOT_EVALUABLE, B0 with B3, KN1 and K1 do not fire,"
          " no B2, +0", r["h"]["branch"] == "B0" and "B3" in ids_of(r["h"]) and "B2" not in ids_of(r["h"])
          and not r["kill"]["KN1"]["fires"] and not r["kill"]["K1"]["fires"] and r["t"]["increment"] == 0
          and r["t"]["abstract"] == {"count_word_changes": False, "b2": None}
          and all(x["verdict"] is None for x in vt["primary"]["xm600"]["G2B-E1"]["parts"]))
    setv(vt, "uv231", "G2B-P1", ["PASS", "FAIL"])
    r = branch_of(vt, b3_sets=["xm600"])
    check("S7k R3-7 plus a real uv231 P1 FAIL -> MIXED from uv231 P1 only; K1 does not fire",
          r["h"]["branch"] == "MIXED" and not r["kill"]["K1"]["fires"] and [f["set"] for f in next(
              x for x in r["h"]["sentences"] if x["id"] == "BM")["failures"]] == ["uv231"])
    vt = vt_pass()
    setv(vt, "cv295", "G2B-P1", ["PASS", "INCONCLUSIVE"])
    r = branch_of(vt)
    check("S7k cv295 P1 INCONCLUSIVE and no FAIL -> OPEN, no replacement", r["h"]["branch"] == "OPEN"
          and r["h"]["replacement"] is None and "MA-OPEN" in ids_of(r["h"]))
    vt = vt_pass()
    setv(vt, "xm600", "G2B-E1", ["FAIL"])
    r = branch_of(vt)
    b2 = r["t"]["abstract"]["b2"]
    check("S7k xm600 E1 FAIL -> MIXED plus B2 (20 words, net +12)", r["h"]["branch"] == "MIXED"
          and "B2" in ids_of(r["h"]) and b2 and b2["words"] == 20 and b2["net_words"] == 12)
    check("S7k B2 word counts 20/22/23, net +12/+14/+15 (wc -w)", [len(sf.b2_sentence(x).split()) for x in (
        ["xm600"], ["uv231", "xm600"], list(SETS))] == [20, 22, 23] and len(sf.B2_OLD.split()) == 8)
    h = sf.headline_branch({}, stop={"rule": "KS1c", "counts": {"clean_both": 6}, "archived": []})
    t = sf.table1_rows({}, "stop", "KS1c")
    check("S7k KS1c stop record -> STOP; every row 'not evaluated (stopped at KS1c)', +0", h["branch"] == "STOP"
          and ids_of(h) == ["B4", "MA-STOP"] and t["increment"] == 0
          and all(x["verdict_cell"] == "not evaluated (stopped at KS1c)" for x in t["rows"]))
    for name, mutate, inc in (
            ("secondary-lexicon E2 FAIL on uv231 -> +1", lambda v: setv(v, "uv231", "G2B-E2", ["FAIL"],
                                                                         "secondary_lexicon"), 1),
            ("G2B-P3b FAIL -> +1", lambda v: setv(v, "xm600", "G2B-P3b", ["PASS", "FAIL", "PASS"]), 1),
            ("AF-T1 E2 FAIL on two sets -> +1", lambda v: [v["af"]["AF-T1"][s]["verdicts"].update(E2=ent("FAIL"))
                                                           for s in ("cv295", "xm600")], 1)):
        vt = vt_pass()
        mutate(vt)
        check(f"S7k table1 {name}", branch_of(vt)["t"]["increment"] == inc)
    vt = vt_pass()
    vt["secondary_lexicon"]["uv231"]["G2B-E2"] = sf.with_min({**ent("FAIL"), "n_images": 100}, 0.5, 231)
    check("S7k table1 M4-1 uv231 below the minimum, would-be secondary E2 FAIL -> null, +0",
          branch_of(vt)["t"]["increment"] == 0)
    vt = vt_pass()
    vt["af"]["AF-R1"]["cv295"]["verdicts"]["E2"] = sf.with_min({**ent("FAIL"), "n_images": 140}, 0.5, 295)
    check("S7k table1 M4-1 AF-R1 RUNG intersection below 50% on cv295, would-be E2 FAIL -> null, +0",
          branch_of(vt)["t"]["increment"] == 0 and "NOT EVALUABLE" in next(
              x for x in branch_of(vt)["t"]["rows"] if x["row"] == "R-AF12")["verdict_cell"])
    vt = vt_pass()
    vt["af"]["AF-R1"]["xm600"] = {"not_run": True}
    row = next(x for x in branch_of(vt)["t"]["rows"] if x["row"] == "R-AF12")
    check("S7f RUNG absent -> AF-R1 'not run' (never FAIL, never omitted)", "not run (E1: xm600" in row["verdict_cell"]
          and row["count"] == 0)
    t = sf.table1_rows({}, "not_run")
    check("sentence N: every row 'registered, not run', +0", all(x["verdict_cell"] == "registered, not run"
                                                                 for x in t["rows"]) and t["increment"] == 0)
    # S7(j) counting
    k = g.kill_rules(WORLD["reg"], {"cv295": {"G2B-P1": "PASS"}, "uv231": {}, "xm600": {"G2B-E1": "FAIL",
                                                                                         "G2B-P1": "FAIL"}}, {}, {})
    k2 = g.kill_rules(WORLD["reg"], {"cv295": {"G2B-P1": "FAIL"}, "uv231": {}, "xm600": {"G2B-P1": "FAIL"}}, {}, {})
    check("S7j an xm600 FAIL counts toward KN1 and K1", k["KN1"]["fires"] and not k["K1"]["fires"] and k2["K1"]["fires"])
    # S7(l) cap shares
    cs = sf.cap_shares({"r": {"n_tokens": {"1": 160, "2": 159, "3": 100}, "hit_max": {"1": True, "2": False, "3": False},
                              "eos_found": {"1": False, "2": True, "3": True}, "max_new_tokens": 160}})["r"]
    check("S7l cap shares: EOS-excluded 1/3, EOS-included 2/3", abs(cs["hit_max_share"] - 1 / 3) < 1e-12
          and abs(cs["capped_incl_eos_share"] - 2 / 3) < 1e-12)
    # S13 Table 1 rows of TRUNC-Q and the TQ follow-up rule
    tri = lambda **kv: {"verdicts": {k: kv.get(k, ent("PASS", ["PASS"] * (2 if k == "O1" else 1)))  # noqa: E731
                                     for k in ("E1", "E2", "O1")}}
    base = {"TRUNC_Q3": {s: tri() for s in SETS}, "TRUNC_Q25": {"xm600": tri()}}
    for name, edit, inc in (("no FAIL -> +0", {}, 0), ("TRUNC_Q3 E2 FAIL on xm600 -> +1",
                                                       {("TRUNC_Q3", "xm600"): {"E2": ent("FAIL")}}, 1),
                            ("TRUNC_Q3 O1 step 2 FAIL on cv295 and uv231 -> +1",
                             {("TRUNC_Q3", s): {"O1": ent("FAIL", ["PASS", "FAIL"])} for s in ("cv295", "uv231")}, 1),
                            ("TRUNC_Q3 and TRUNC_Q25 each one FAIL -> +2", {("TRUNC_Q3", "cv295"): {"E1": ent("FAIL")},
                                                                            ("TRUNC_Q25", "xm600"): {"E2": ent("FAIL")}},
                             2)):
        vt = copy.deepcopy(base)
        for (f, s), sub in edit.items():
            vt[f][s]["verdicts"].update(sub)
        t = sf.table1_truncq(vt, "LIC-x-truncq", "2026-12-02_a_fam")
        check(f"S13 table1 {name}", t["increment"] == inc and [x["row"] for x in t["rows"]] == ["R-AF13", "R-AF14"]
              and "LIC-x-truncq" in t["rows"][0]["status"])
    fu = [("E2 FAIL -> TQ-E2F", {"E2": ent("FAIL")}, "TQ-E2F"),
          ("E2 PASS, O1 step 2 FAIL -> TQ-O1F with 'although'", {"O1": ent("FAIL", ["PASS", "FAIL"])},
           "TQ-O1F although positive"),
          ("E2 INCONCLUSIVE, O1 step 2 FAIL -> TQ-O1F without it", {"E2": ent("INCONCLUSIVE"),
                                                                     "O1": ent("FAIL", ["PASS", "FAIL"])}, "TQ-O1F"),
          ("E2 PASS, O1 step 2 INCONCLUSIVE -> TQ-OPEN", {"O1": ent("INCONCLUSIVE", ["PASS", "INCONCLUSIVE"])},
           "TQ-OPEN"), ("both PASS -> TQ-PASS", {}, "TQ-PASS")]
    for name, sub, want in fu:
        e = tri()
        e["verdicts"].update(sub)
        check(f"S13 followup {name}", sf.tq_followup(e) == want)
    check("S13 followup collapse -> TQ-OPEN", sf.tq_followup({**tri(), "collapse": {"not_evaluable": True}}) == "TQ-OPEN")


def group_hook() -> None:
    """S7(i): the scorer's audit hook, installed before the scorer import chain."""
    w = build_world()
    src = (HERE / "score_family.py").read_text(encoding="utf-8").splitlines()
    first_import = min(k for k, x in enumerate(src) if re.match(r"(import numpy|import score_g2b|import bracket|"
                                                               r"from o31|import json)", x))
    check("S7i hook installed before the scorer import chain (source order) and the chain imported",
          src.index("sys.addaudithook(_audit)") < first_import and all(m in sys.modules for m in (
              "score_g2b", "bracket", "o31.controls", "numpy", "rescap.chair", "xm3600_oiv7")))
    sf.load_reg(w["reg_path"])
    t = Path(tempfile.mkdtemp(prefix="afam_hook_", dir=w["root"]))
    refused = [t / "vsps_labels/x.json", t / ".vsps_sealed", t / "topup1/assignment.json"] + \
        [w["root"] / p for p in REFUSE_SYN]
    allowed = [t / "assignment_helper.py", t / "practice_notes.txt", w["root"] / "data/xm3600/oiv7_labels.json",
               w["root"] / "data/coco_probe/instance_gold.json"] + [w["root"] / p for d in TQ_PATHS.values()
                                                                   for p in d.values()]
    for p in allowed:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("{}", encoding="utf-8")

    def opens(p):
        """False only when the audit hook refuses; a missing file that the hook lets through counts as opened."""
        try:
            with open(p, "rb"):
                return True
        except PermissionError:
            return False
        except FileNotFoundError:
            return True
    check("S7i refused: vsps_labels, .vsps_sealed, topup1 components and every audit_hook.refuse_paths file",
          not any(opens(p) for p in refused), str([str(p) for p in refused if opens(p)]))
    check("S7i allowed: assignment_helper.py, practice_notes.txt, synthetic OIV7 and COCO golds, TRUNC-Q source paths",
          all(opens(p) for p in allowed))
    link = t / "innocent.json"
    link.symlink_to(w["root"] / REFUSE_SYN[1])
    check("S7i a symlink to a refused path is refused (realpath)", not opens(link))


def group_load() -> None:
    """S7(a)-(d), (f), (g) through load_af_runs (score_g2b.load_runs, the added KD fields, kill_rules) and core_set."""
    w = build_world()
    reg, reg_sha = bound_reg(w)
    got: dict = {}
    check("S7g outputs of write_af_output load through score_g2b.load_runs with PREREG rebound: none excluded",
          lambda: got.update(r=sf.load_af_runs(reg, reg_sha, w["out"], w["rec"] / "C1_DECISION.json")) or (
              got["r"][2] == {} and len(got["r"][1]) == len(reg["runs"]) - 1))
    if "r" not in got:
        return
    work, caps, exc, meta, dev, c1, nd = got["r"]
    check("S7f detailed320 not_decoded_by_C1 and absent: not excluded, KD does not fire, listed",
          lambda: nd == ["af_aya_xm600-detailed320-T0"] and not g.kill_rules(work, {}, {}, exc)["KD"]["fires"])
    c1 = json.loads((w["rec"] / "C1_DECISION.json").read_text())
    c1["runs"]["af_aya_xm600-detailed320-T0"] = "decode"
    d = Path(tempfile.mkdtemp(prefix="afam_c1_", dir=w["root"]))
    write_side(d / "C1_DECISION.json", c1)
    _w, _c, exc2, *_ = sf.load_af_runs(reg, reg_sha, w["out"], d / "C1_DECISION.json")
    check("S7f marked decode in C1 but absent -> a deviation, KD fires",
          exc2.get("af_aya_xm600-detailed320-T0") == ["output or sidecar missing"]
          and g.kill_rules(work, {}, {}, exc2)["KD"]["fires"])
    f = d / "C1_DECISION.json"
    before = f.read_bytes()  # both runs are "decode" here; "not_decoded" no longer occurs (round 1: a no-op)
    f.write_bytes(before.replace(b'"decode"', b'"Decode"', 1))
    check("S7f the C1 record changed by one byte is refused by its sha check",
          lambda: f.read_bytes() != before and refuses(lambda: sf.load_af_runs(reg, reg_sha, w["out"], f)))
    run0 = "af_aya_cv295-short-T0"
    excl = {"prereg_sha256": "0" * 64, "revision": "x", "prompt_text_sha256": "0" * 64, "max_new_tokens": 61,
            "packages": {**PKGS, "torch": "2.6.0"}, "snapshot_SHA256SUMS": "0" * 64, "schema": "vsps.other.v1",
            "decoder_sha256": "0" * 64, "batch_size": 2, "manifest_sha256": "0" * 64}
    rec_only = {"venv_freeze_sha256": "1" * 64, "python_version": "3.10.22",
                "generation_config_sha256": "d" * 64}
    for field, val in list(excl.items()) + list(rec_only.items()):
        od = copy_outputs(w)
        p = od / f"{run0}.preds.json"
        dd = json.loads(p.read_text(encoding="utf-8"))
        dd[field] = val
        write_side(p, dd)
        _w, _c, e3, _m, dv, *_ = sf.load_af_runs(reg, reg_sha, od, w["rec"] / "C1_DECISION.json")
        if field in excl:
            check(f"S7c KD field {field} changed -> that run excluded", run0 in e3 and len(e3) == 1, str(e3)[:200])
        else:
            check(f"S7c record-only field {field} changed -> a deviation, not excluded", run0 not in e3 and any(
                x.get("field") == field or x.get("run") == run0 for x in dv), str(dv)[:200])
    od = copy_outputs(w)
    p = od / f"{run0}.preds.json"
    dd = json.loads(p.read_text(encoding="utf-8"))
    dd["segments"] = [{**dd["segments"][0], "last_index": 10, "planned_stop": True},
                      {**dd["segments"][0], "first_index": 11, "gpu": "RTX 4090"}]
    write_side(p, dd)
    _w, _c, e4, _m, dv, *_ = sf.load_af_runs(reg, reg_sha, od, w["rec"] / "C1_DECISION.json")
    check("P4c/S7c a resume on another GPU model is a deviation, not an exclusion", run0 not in e4 and any(
        x.get("field") == "segments.gpu" for x in dv))
    od = copy_outputs(w)
    (od / f"{run0}.preds.json.sha256").write_text("0" * 64 + "\n")
    _w, _c, e5, *_ = sf.load_af_runs(reg, reg_sha, od, w["rec"] / "C1_DECISION.json")
    check("S7d a sidecar mismatch -> that run excluded", e5.get(run0) == ["sha256 differs from its sidecar"])
    # (a) a LADDER system missing; (b) clean n below 50%
    od = copy_outputs(w)
    (od / "af_aya_cv295-detailed-T05.preds.json").unlink()
    wk, cp, e6, *_ = sf.load_af_runs(reg, reg_sha, od, w["rec"] / "C1_DECISION.json")
    mine = {k: v for k, v in cp.items() if k.startswith("af_aya_cv295-")}
    mine.update(sf.load_comparators(reg))
    _ds, block, _v, _r = sf.core_set(wk, "cv295", mine, {}, g.analysis_families(wk))
    check("S7a a LADDER system missing -> NOT_EVALUABLE", block["predictions"]["G2B-E1"]["verdict"] == "NOT_EVALUABLE"
          and "missing" in block["predictions"]["G2B-E1"]["reason"])
    od = copy_outputs(w)
    p = od / "af_aya_cv295-short-T05.preds.json"
    dd = json.loads(p.read_text(encoding="utf-8"))
    for k, i in enumerate(w["worlds"]["cv295"]["ids"][:16]):
        dd["predictions"][i] = caption(w["worlds"]["cv295"]["imgs"][k]["order"], 2, english=True)
    write_side(p, dd)
    wk, cp, *_ = sf.load_af_runs(reg, reg_sha, od, w["rec"] / "C1_DECISION.json")
    mine = {k: v for k, v in cp.items() if k.startswith("af_aya_cv295-")}
    mine.update(sf.load_comparators(reg))
    _ds, block, v, _r = sf.core_set(wk, "cv295", mine, {}, g.analysis_families(wk))
    e1 = block["predictions"]["G2B-E1"]
    check("S7b clean n 14 of 30 (below 50%) -> NOT_EVALUABLE, every part verdict null, registration on it",
          e1["verdict"] == "NOT_EVALUABLE" and e1["n_images"] == 14 and all(x["verdict"] is None for x in e1["parts"])
          and e1["registration"] == "2026-12-02_a_fam" and v["G2B-E1"] == "NOT_EVALUABLE")


def group_world() -> None:
    """S7 hand values, (e), (h), (l) and the base score run (no stop, every run present but the C1 one)."""
    w = build_world()
    a = ns(w)
    got: dict = {}
    if not check("S7 base score run completes (PREREG and bracket.g rebound)",
                 lambda: got.update(s=sf.score_af(w["reg_path"], a)) or True):
        return
    summ = got["s"]
    res = json.loads(a.out.read_text(encoding="utf-8"))
    check("S7 base run: none excluded, KD does not fire, a headline branch and 12 Table 1 rows",
          res["excluded_runs"] == {} and not res["kill_rules"]["KD"]["fires"] and summ["branch"] in (
              "MIXED", "B0", "OPEN") and len(res["table1"]["rows"]) == 12)
    check("S7 every prediction carries registration", all(
        e.get("registration") == "2026-12-02_a_fam" for s in SETS for e in res["datasets"][s]["predictions"].values()))
    for s, comp in (("cv295", "inst"), ("uv231", "inst")):
        ctx = w["ctx"][s]["lexicons"]["coco80"]
        lad = res["datasets"][s]["descriptive"]
        ment = {}
        for r in run_ids("af_aya_", s):
            preds = json.loads((w["out"] / f"{r}.preds.json").read_text(encoding="utf-8"))["predictions"]
            ment[r] = [lex(preds[i]) for i in w["worlds"][s]["ids"]]
        for gold, gl in (("refs_all", [set().union(*r) for r in ctx["refs"]]), (comp, ctx["complete"])):
            hs, hb = hand(ment, gl, run_ids("af_aya_", s))
            got = lad["golds"][gold]
            check(f"S7 hand slope and b, {s} {gold}", abs(got["slope_F1_per_lnM"][0] - hs) < 1e-9
                  and abs(got["b"][0] - hb) < 1e-9, f"{got['slope_F1_per_lnM'][0]} vs {hs}")
        check(f"S7 clean n and E2 point, {s}", res["datasets"][s]["predictions"]["G2B-E2"]["n_images"] == w["n"]
              and abs(res["datasets"][s]["predictions"]["G2B-E2"]["parts"][0]["point"] - hand(
                  ment, ctx["complete"], run_ids("af_aya_", s))[0]) < 1e-9)
    xctx = w["ctx"]["xm600"]["lexicons"]["objects_in"]
    ment = {r: [lex(json.loads((w["out"] / f"{r}.preds.json").read_text(encoding="utf-8"))["predictions"][i])
                for i in w["worlds"]["xm600"]["ids"]] for r in run_ids("af_aya_", "xm600")}
    lad = run_ids("af_aya_", "xm600")
    hreg = hand(ment, None, lad, xctx["oiv7"], MAPPED, "registered")[0]
    check("S7 hand slope, xm600 OIV7 label gold (E2 point)", abs(res["datasets"]["xm600"]["predictions"]["G2B-E2"][
        "parts"][0]["point"] - hreg) < 1e-9)
    b1 = res["af"]["xm600"]["AF-B1"]
    lo, up = (hand(ment, None, lad, xctx["oiv7"], MAPPED, m)[0] for m in ("lower", "upper"))
    check("S7h bracket.g rebound: AF-B1 lower and upper slopes equal hand values", abs(b1["parts"][0]["point"] - lo)
          < 1e-9 and abs(b1["upper"]["point"] - up) < 1e-9, f"{b1['parts'][0]['point']} vs {lo}")
    check("S7e bracket lower and upper differ (a swap would show)", abs(lo - up) > 1e-6)
    cov = res["datasets"]["cv295"]["af_descriptive"]["matcher_coverage"]["coco80"]
    check("S7l zero-mention share per run equals the hand count", abs(cov["af_aya_cv295-short-T05"] - 0.1) < 1e-12
          and cov["af_aya_cv295-short-T0"] == 0.0)
    caps = res["datasets"]["cv295"]["af_descriptive"]["cap_shares"]["af_aya_cv295-detailed-T0"]
    check("S7l cap shares of a run: hit_max 0.5 and EOS-included 0.5", caps == {"hit_max_share": 0.5,
                                                                              "capped_incl_eos_share": 0.5})
    check("S7f xm600 AF-R1 uses {short, two, detailed}; cv295 four RUNG runs", len(res["af"]["xm600"]["AF-R1"][
        "systems"]) == 3 and len(res["af"]["cv295"]["AF-R1"]["systems"]) == 4 and res["not_decoded_by_C1"] == {
        "af_aya_xm600-detailed320-T0": 0.3})
    check("S7 detailed320 begins with detailed-T0 on every image (share 1.0)", res["datasets"]["cv295"][
        "af_descriptive"]["detailed320_begins_with_detailed_T0"] == 1.0)
    t1 = res["af"]["cv295"]["AF-T1"]
    check("S9 AF-T1 three verdicts per set with parts, no compound key; LADDER-intersection variant printed",
          set(t1["verdicts"]) == {"E1", "E2", "O1"} and "verdict" not in t1 and all(
              "parts" in v for v in t1["verdicts"].values()) and "ladder_intersection" in t1 and all(
              "verdict" not in v for k, v in t1["ladder_intersection"].items() if k != "n_images"))
    u = res["af"]["uv231"]["AF-T1"]["secondary_lexicon"]
    check("S9 uv231: AF-T1 verdicts on COCO-80; vi_objects_in rows have points and no verdict key",
          all("verdict" not in v and all("verdict" not in p and "point" in p for p in v["parts"]) for v in u.values()))
    check("S7j counting: an xm600 or uv231 PASS is not unseen-output support", res["counting"]["xm600"] == {
        "fail_counts": True, "pass_is_unseen_output_support": False} and res["counting"]["cv295"][
        "pass_is_unseen_output_support"])


def mini_ds(reg: dict, imgs: list[dict], caps: dict, name: str = "uv231"):
    ids = [str(100 + k) for k in range(len(imgs))]
    ctx = context(name, {"ids": ids, "imgs": imgs})
    old = g.uitviic_context
    g.uitviic_context = lambda: ctx
    try:
        return g.Dataset(reg, name, {k: dict(zip(ids, v)) for k, v in caps.items()}, {}), ids
    finally:
        g.uitviic_context = old


def mini_imgs(n: int, seed: int) -> list[dict]:
    return make_images("uv231", n, random.Random(seed))["imgs"]


def group_trunc() -> None:
    """S9: the splitter on fixtures, per-k shares, collapse rule, clean minimum (M4-1)."""
    w = build_world()
    reg = json.loads(w["reg_path"].read_text(encoding="utf-8"))
    fx = {"seven": "Một. Hai. Ba. Bốn. Năm. Sáu. Bảy.", "two": "Câu một. Câu hai.",
          "cap": "Câu một. Câu hai bị cắt", "break": "Dòng một\nDòng hai.", "ellipsis": "Ảnh có mèo… Và chó.",
          "heading": "Trong ảnh:\nCó obj_a0. Có obj_b0."}
    want = {"seven": ["Một.", "Một. Hai.", "Một. Hai. Ba.", "Một. Hai. Ba. Bốn.", "Một. Hai. Ba. Bốn. Năm."],
            "two": ["Câu một.", "Câu một. Câu hai.", fx["two"], fx["two"], fx["two"]],
            "cap": ["Câu một.", "Câu một. Câu hai bị cắt", fx["cap"], fx["cap"], fx["cap"]],
            "break": ["Dòng một", "Dòng một Dòng hai.", fx["break"], fx["break"], fx["break"]],
            "ellipsis": ["Ảnh có mèo…", "Ảnh có mèo… Và chó.", fx["ellipsis"], fx["ellipsis"], fx["ellipsis"]],
            "heading": ["Trong ảnh:", "Trong ảnh: Có obj_a0.", "Trong ảnh: Có obj_a0. Có obj_b0.", fx["heading"],
                        fx["heading"]]}
    check("S9 o31.controls.truncate k = 1..5 on the fixtures equals hand values",
          all([controls.truncate(fx[k], j) for j in range(1, 6)] == want[k] for k in fx),
          str({k: [controls.truncate(fx[k], j) for j in range(1, 6)] for k in fx}))
    check("S9 the six TRUNC systems have non-decreasing M on the fixtures", all(
        [len(lex(controls.truncate(c, j))) for j in range(1, 6)] + [len(lex(c))] == sorted(
            [len(lex(controls.truncate(c, j))) for j in range(1, 6)] + [len(lex(c))]) for c in fx.values()))
    imgs = mini_imgs(30, 11)
    caps = [caption(im["order"], 4) for im in imgs]
    caps[0] = fx["heading"]
    ds, ids = mini_ds(reg, imgs, {"src": caps})
    tb = sf.trunc_block(reg, ds, "src", None)
    check("S9 per-k shares printed; the heading caption's trunc1 is the heading alone and counts as zero mentions",
          tb["per_k"][1]["share_cut_with_zero_mentions"] == 1 / 30 and tb["per_k"][5][
              "share_fewer_than_k_sentences"] == 1.0 and tb["per_k"][1]["share_fewer_than_k_sentences"] == 0.0)
    ment = {f"t{k}": [lex(controls.truncate(c, k)) for c in caps] for k in range(1, 6)}
    ment["full"] = [lex(c) for c in caps]
    hs = hand(ment, [im["true"] for im in imgs], [f"t{k}" for k in range(1, 6)] + ["full"])[0]
    check("S9/S13 TRUNC E2 point equals the hand slope over trunc1..trunc5, full on the source clean subset",
          abs(tb["verdicts"]["E2"]["parts"][0]["point"] - hs) < 1e-9 and tb["verdicts"]["E2"]["n_images"] == 30)
    for n2, ne in ((49, True), (50, False)):
        imgs = mini_imgs(100, 13)
        caps = [caption(im["order"], 2 if k < n2 else 1) for k, im in enumerate(imgs)]
        ds, _ = mini_ds(reg, imgs, {"src": caps})
        tb = sf.trunc_block(reg, ds, "src", None)
        nulls = all(v["verdict"] == "NOT_EVALUABLE" and all(p["verdict"] is None for p in v["parts"])
                    for v in tb["verdicts"].values())
        check(f"S9 collapse rule: {n2}% with two or more sentences -> {'NOT_EVALUABLE' if ne else 'evaluated'}",
              tb["collapse"]["not_evaluable"] is ne and nulls is ne and (sf.tq_followup(tb) == "TQ-OPEN" or not ne))
    imgs = mini_imgs(30, 17)
    caps = [caption([im["order"][0], im["order"][2], im["order"][4], im["order"][6]], 4, english=k < 16)
            for k, im in enumerate(imgs)]
    ds, _ = mini_ds(reg, imgs, {"src": caps})
    tb = sf.trunc_block(reg, ds, "src", None)
    e2 = tb["verdicts"]["E2"]
    vt = vt_pass()
    vt["af"]["AF-T1"]["uv231"] = tb
    check("S9 M4-1 source clean subset 14 of 30 with a would-be E2 FAIL: verdicts null, Table 1 +0",
          e2["n_images"] == 14 and e2["parts"][0]["point"] <= 0 and e2["verdict"] == "NOT_EVALUABLE"
          and e2["parts"][0]["verdict"] is None and branch_of(vt)["t"]["increment"] == 0)


def group_truncq() -> None:
    """S13: truncq end to end on synthetic sources, no record and no snapshot; mutants of the sources."""
    w = build_world()
    calls = []
    saved = (g.provenance_problems, g.load_runs, dfam.bind_snapshot_record)

    def spy(name):
        def f(*_a, **_k):
            calls.append(name)
            raise AssertionError(f"{name} called")
        return f
    g.provenance_problems, g.load_runs, dfam.bind_snapshot_record = (spy("provenance_problems"), spy("load_runs"),
                                                                     spy("bind_snapshot_record"))
    hidden = w["record"].with_suffix(".hidden")
    w["record"].rename(hidden)
    try:
        a = SimpleNamespace(licence="LIC-x-truncq", out=w["root"] / "res/AF_TRUNCQ.json", rec_dir=w["rec"])
        summ = sf.truncq(w["reg_path"], a)
        res = json.loads(a.out.read_text(encoding="utf-8"))
        check("S13 truncq runs to the end with no record and a null checksum value; provenance_problems, load_runs "
              "and bind_snapshot_record never called", not calls and summ["increment"] in (0, 1, 2) and json.loads(
                  w["reg_path"].read_text())["model"]["checksum_manifest"]["sha256"] is None)
        check("S13 families and sets: TRUNC_Q3 on three sets, TRUNC_Q25 on xm600; three verdicts, no compound",
              set(res["families"]["TRUNC_Q3"]) == set(SETS) and set(res["families"]["TRUNC_Q25"]) == {"xm600"}
              and all(set(x["verdicts"]) == {"E1", "E2", "O1"} and "verdict" not in x
                      for f in res["families"].values() for x in f.values()))
        check("S13 LADDER-intersection variant for TRUNC_Q3 only; per-k shares; uv231 secondary rows without verdict",
              all("ladder_intersection" in x for x in res["families"]["TRUNC_Q3"].values())
              and "ladder_intersection" not in res["families"]["TRUNC_Q25"]["xm600"]
              and all("verdict" not in v for v in res["families"]["TRUNC_Q3"]["uv231"]["secondary_lexicon"].values())
              and len(res["families"]["TRUNC_Q3"]["cv295"]["per_k"]) == 5)
        check("S13 AF_TRUNCQ.json is separate; cv295 label omits the D3(b) clause; Table 1 rows R-AF13, R-AF14",
              res["schema"] == "vsps.a_family_truncq.v1" and res["label"]["d3b_clause"] == {
                  "cv295": False, "uv231": True, "xm600": True} and [x["row"] for x in res["table1"]["rows"]] == [
                  "R-AF13", "R-AF14"])
        s = "xm600"
        ids = w["worlds"][s]["ids"]
        cap = json.loads((w["root"] / f"q3/g2b_q3_{s}-detailed-T0.preds.json").read_text())["predictions"]
        ment = {f"t{k}": [lex(controls.truncate(cap[i], k)) for i in ids] for k in range(1, 6)}
        ment["full"] = [lex(cap[i]) for i in ids]
        oi = w["ctx"][s]["lexicons"]["objects_in"]
        hs = hand(ment, None, [f"t{k}" for k in range(1, 6)] + ["full"], oi["oiv7"], MAPPED, "registered")[0]
        check("S13 AF-TQ1/Q3 xm600 E2 point equals the hand value", abs(res["families"]["TRUNC_Q3"][s]["verdicts"][
            "E2"]["parts"][0]["point"] - hs) < 1e-9)
        reg = json.loads(w["reg_path"].read_text())
        for name, mut in (("a fifth, unregistered source -> refused", lambda r: r["truncq"]["sources"][
                "TRUNC_Q25"].update(cv295=r["truncq"]["sources"]["TRUNC_Q3"]["cv295"])),
                          ("a source whose bytes differ from its pin -> refused by its sha check", lambda r: r["truncq"]["sources"][
                              "TRUNC_Q3"]["cv295"].update(sha256="0" * 64))):
            r2 = copy.deepcopy(reg)
            mut(r2)
            p2 = w["root"] / f"reg/mut_{random.random()}.json"
            p2.write_text(json.dumps(r2), encoding="utf-8")
            check(f"S13 {name}", lambda: refuses(lambda: sf.truncq(p2, SimpleNamespace(
                licence="L", out=w["root"] / f"res/tq_{random.random()}.json", rec_dir=w["rec"]))))
        r2 = copy.deepcopy(reg)
        r2["truncq"]["dropped"] = [{"family": "TRUNC_Q25", "set": "xm600", "reason": "G1 item 9 sha mismatch"}]
        del r2["truncq"]["sources"]["TRUNC_Q25"]
        p2 = w["root"] / "reg/dropped.json"
        p2.write_text(json.dumps(r2), encoding="utf-8")
        a2 = SimpleNamespace(licence="L", out=w["root"] / "res/tq_dropped.json", rec_dir=w["rec"])
        sf.truncq(p2, a2)
        r = json.loads(a2.out.read_text())
        check("S13 a source dropped at G1 -> absent and stated", r["families"]["TRUNC_Q25"] == {} and r["dropped"][0][
            "family"] == "TRUNC_Q25")
    finally:
        g.provenance_problems, g.load_runs, dfam.bind_snapshot_record = saved
        hidden.rename(w["record"])


def group_gates() -> None:
    """S11: KS1, KS2, KS1b, C1, KS1c on synthetic partial files and outputs; counts only."""
    w = build_world()
    reg, reg_sha = sf.load_reg(w["reg_path"])
    t = Path(tempfile.mkdtemp(prefix="afam_gate_", dir=w["root"]))
    vi, en = "Ảnh có obj_a0. Có obj_b0.", "A photo of obj_a0."

    def partial(path: Path, n_clean: int, gen_s: float = 1.0, n: int = 10) -> Path:
        rows = [{"image_id": str(k), "image_file": f"{k}.jpg", "image_sha256": "0" * 64,
                 "captions": [vi if k < n_clean else en], "rng_after": None,
                 "n_tokens": {"n_tokens": 160, "hit_max": k % 2 == 0, "eos_found": False, "gen_s": gen_s}}
                for k in range(n)]
        path.write_text(json.dumps({"run_key": "k"}) + "\n" + "".join(json.dumps(r, ensure_ascii=False) + "\n"
                                                                      for r in rows), encoding="utf-8")
        return path

    def run(step, **kw):
        d = Path(tempfile.mkdtemp(dir=t))
        a = SimpleNamespace(**{"step": step, "rec_dir": d, "archive": [], "short": None, "detailed": None,
                               "t0_dir": None, **kw})
        return sf.run_gate(reg, reg_sha, a), d

    outs = []
    for n_clean, fires in ((7, True), (8, False), (10, False)):
        o, d = run("first_slice", short=partial(t / f"s{n_clean}", 10), detailed=partial(t / f"d{n_clean}", n_clean))
        outs.append(o)
        check(f"S11 KS1 with {n_clean} of 10 clean in both runs: fires {fires}", o["KS1"]["fires"] is fires and (
            (d / "STOP_RECORD.json").exists() is fires))
    o, d = run("first_slice", short=partial(t / "sx", 10, 50.0), detailed=partial(t / "dx", 10, 50.0))
    check("S11 KS2 fires on a projection above the cap (STOP_RECORD rule KS2)", o["KS2"]["fires"] and json.loads(
        (d / "STOP_RECORD.json").read_text())["rule"] == "KS2")
    for n_clean, fires in ((6, True), (7, False)):
        o, d = run("sampled_slice", short=partial(t / f"s8_{n_clean}", 10), detailed=partial(t / f"d8_{n_clean}",
                                                                                              n_clean))
        outs.append(o)
        check(f"S11 KS1c with {n_clean} of 10 clean in both T08 slices: fires {fires}", o["KS1c"]["fires"] is fires)

    def t0(dirp: Path, clean: int, hits: int) -> Path:
        for s in SETS:
            for m in ("short", "detailed"):
                write_side(dirp / f"af_aya_{s}-{m}-T0.preds.json", {
                    "predictions": {str(k): vi if (m == "short" or k < clean) else en for k in range(100)},
                    "hit_max": {str(k): k < hits for k in range(100)}})
        return dirp
    for clean, hits, ks1b, dec in ((64, 50, True, "decode"), (65, 49, False, "not_decoded_by_C1"),
                                   (65, 50, False, "decode")):
        o, d = run("c1", t0_dir=t0(Path(tempfile.mkdtemp(dir=t)), clean, hits))
        outs.append(o)
        c1 = json.loads((d / "C1_DECISION.json").read_text())
        check(f"S11 C1 clean-both share {clean / 100} -> KS1b fires {ks1b}; hit_max share {hits / 100} -> {dec}",
              c1["ks1b_fires"] is ks1b and c1["runs"]["af_aya_cv295-detailed320-T0"] == dec
              and (d / "STOP_RECORD.json").exists() is ks1b)
        check("S11 C1_DECISION.json holds counts and decisions only", "Ảnh" not in json.dumps(c1, ensure_ascii=False)
              and "photo" not in json.dumps(c1))
    text = json.dumps(outs, ensure_ascii=False)
    check("S11 gate output holds counts only (no caption text)", "Ảnh" not in text and "photo" not in text)


def group_stop() -> None:
    """S15: the stop fate, the stop records and ks3-record."""
    w = build_world()
    reg, reg_sha = sf.load_reg(w["reg_path"])

    def recdir(**files):
        d = Path(tempfile.mkdtemp(prefix="afam_rec_", dir=w["root"]))
        shutil.copy2(w["rec"] / "C1_DECISION.json", d)
        shutil.copy2(w["rec"] / "C1_DECISION.json.sha256", d)
        for name, obj in files.items():
            write_side(d / f"{name}.json", obj)
        return d

    def stop_rec(rule, prereg=None):
        return {"schema": "vsps.a_family_stop.v1", "prereg_sha256": prereg or reg_sha, "rule": rule,
                "counts": {"n": 10}, "threshold": 8, "archived": [{"file": "x.partial.jsonl", "sha256": "0" * 64}]}

    def ks3(second):
        return {"schema": "vsps.a_family_ks3.v1", "prereg_sha256": reg_sha, "runs": [], "second_ks3_stop": second}

    def score_with(d, outputs=None):
        a = ns(w, rec_dir=d, outputs_dir=outputs or w["out"], c1=d / "C1_DECISION.json")
        REC["opens"].clear()
        REC["on"] = True
        try:
            sf.score_af(w["reg_path"], a)
        finally:
            REC["on"] = False
        # The "open" audit event carries FileIO's raw mode, "r" for "rb" too (round 1: the sidecars, read only by
        # read_bytes, were listed), so every af_aya_* open is listed and compared with the sha check's exact reads.
        opens = [Path(p).name for p, _m in REC["opens"] if "af_aya_" in p]
        return json.loads(a.out.read_text(encoding="utf-8")), opens

    def sha_reads(runs):
        """The opens of cv295_ladder_complete over `runs`: sidecar, then output, once each; nothing parsed."""
        return [n for r in runs for n in (f"{r}.preds.json.sha256", f"{r}.preds.json")]

    lad = reg["families"]["cv295"]["LADDER"]
    k08 = lad.index("af_aya_cv295-short-T08")
    for rule in ("KS1", "KS1b", "KS1c", "KS2"):
        res, op = score_with(recdir(STOP_RECORD=stop_rec(rule)))
        check(f"S15 STOP_RECORD {rule} -> only the headline STOP, counts and archive listing; no output opened",
              res["headline"]["branch"] == "STOP" and res["stop"]["rule"] == rule and "datasets" not in res
              and res["stop"]["archived"] and not op, str(op[:3]))
    inc = copy_outputs(w)
    (inc / "af_aya_cv295-short-T08.preds.json").unlink()
    res, op = score_with(recdir(KS3_RECORD=ks3(["af_aya_xm600-short-T05"])), inc)
    check("S15 second KS3 stop, cv295 LADDER five of six -> STOP; completeness by sha only", res["headline"][
        "branch"] == "STOP" and res["stop"]["rule"] == "KS3" and op == sha_reads(lad[:k08]), str(op))
    inc = copy_outputs(w)
    (inc / "af_aya_cv295-short-T08.preds.json.sha256").write_text("0" * 64 + "\n")
    res, op = score_with(recdir(KS3_RECORD=ks3(["af_aya_xm600-short-T05"])), inc)
    check("S15 second KS3 stop, six cv295 outputs with one sidecar not matching -> STOP; no output opened",
          res["headline"]["branch"] == "STOP" and op == sha_reads(lad[:k08 + 1]), str(op))
    part = copy_outputs(w)
    for t in ("05", "08"):
        for m in ("short", "detailed"):
            (part / f"af_aya_xm600-{m}-T{t}.preds.json").unlink()
    res, _ = score_with(recdir(KS3_RECORD=ks3(["af_aya_xm600-short-T05"])), part)
    check("S15 second KS3 stop after the cv295 LADDER was complete -> scored; missing predictions NOT_EVALUABLE; "
          "second form of B5", lambda: res["headline"]["branch"] != "STOP" and res["datasets"]["xm600"]["predictions"][
              "G2B-E1"]["verdict"] == "NOT_EVALUABLE" and any(
              x["id"] == "B5" and x.get("form") == "after the cv295 LADDER was complete"
              for x in res["headline"]["sentences"]))
    check("S15 no second KS3 stop -> the score runs as registered",
          sf.stop_inputs(reg, reg_sha, w["rec"], w["out"])["stop"] is None)
    d = recdir(STOP_RECORD=stop_rec("KS1"))
    f = d / "STOP_RECORD.json"
    f.write_bytes(f.read_bytes().replace(b'"KS1"', b'"KS2"'))
    check("S15 one byte of a stop record changed -> refused by its sidecar", lambda: refuses(lambda: sf.stop_inputs(
        reg, reg_sha, d, w["out"])))
    d = recdir()
    check("S15 no STOP_RECORD.json and KS3_RECORD.json missing -> refused", lambda: refuses(lambda: sf.stop_inputs(
        reg, reg_sha, d, w["out"])))
    d = recdir(STOP_RECORD=stop_rec("KS1", prereg="9" * 64), KS3_RECORD=ks3([]))
    check("S15 a STOP_RECORD.json of another registration (before an amendment) -> refused", lambda: refuses(
        lambda: sf.stop_inputs(reg, reg_sha, d, w["out"])))
    pf.archive([d / "STOP_RECORD.json", d / "STOP_RECORD.json.sha256"], d / "archive")
    check("S15 the same record archived -> scored as registered", sf.stop_inputs(reg, reg_sha, d, w["out"])[
        "stop"] is None)
    # ks3-record from segments files
    rd = Path(tempfile.mkdtemp(prefix="afam_ks3_", dir=w["root"]))
    plan = {"af_aya_cv295-short-T0": ([("start", 1), ("end", 10, True)], 10),
            "af_aya_cv295-detailed-T0": ([("start", 1)], 12),
            "af_aya_cv295-short-T05": ([("start", 1), ("start", 13)], 20)}
    for rid, (lines, n_rows) in plan.items():
        out = rd / f"{rid}.preds.json"
        Path(str(out) + ".partial.jsonl").write_text(json.dumps({"run_key": "k"}) + "\n" + "".join(
            json.dumps({"image_id": str(k)}) + "\n" for k in range(n_rows)), encoding="utf-8")
        for ln in lines:
            dfam.seg_append(dfam.seg_path(out), {"event": "start", "first_index": ln[1], "machine_id": "m", "gpu": "g",
                                                 "started_utc": "a"} if ln[0] == "start" else
                            {"event": "end", "last_index": ln[1], "finished_utc": "b", "planned_stop": ln[2]})
    recd = Path(tempfile.mkdtemp(dir=rd))
    r = sf.ks3_record(reg, reg_sha, rd, recd)
    rec = json.loads((recd / "KS3_RECORD.json").read_text())
    got = {x["run"]: x["unplanned_stops"] for x in rec["runs"] if x["run"] in plan}
    check("S15 ks3-record: a planned stop 0, one unplanned 1, two unplanned 2; second_ks3_stop lists only the last",
          got == {"af_aya_cv295-short-T0": 0, "af_aya_cv295-detailed-T0": 1, "af_aya_cv295-short-T05": 2}
          and r["second_ks3_stop"] == ["af_aya_cv295-short-T05"], str(got))


def rewrite(path: Path, mutate) -> str:
    rec = json.loads(path.read_text(encoding="utf-8"))
    mutate(rec)
    return write_side(path, rec)


def group_bind() -> None:
    """S14 (binding, synthetic) and S12 (amendment restart, partial repair, segments)."""
    w = build_world()
    base = json.loads(w["reg_path"].read_text(encoding="utf-8"))
    reg_sha = w["reg_sha"]
    mem = copy.deepcopy(base)
    val = dfam.check_snapshot_af(mem, reg_sha, w["snap"], w["record"], w["rec_sha"])
    sums = (w["snap"] / "SHA256SUMS").read_text()
    lines = [re.fullmatch(r"[0-9a-f]{64}  (\S+)\n", x) for x in sums.splitlines(keepends=True)]
    check("S14 SHA256SUMS byte form: 13 sorted lines, two spaces, final newline, no blank line",  # sorted by path
          lambda: len(lines) == 13 and all(lines) and [m[1] for m in lines] == sorted(m[1] for m in lines))
    check("S14 binding sets the in-memory value; the registration file is unchanged",
          val == mem["model"]["checksum_manifest"]["sha256"] and sha(w["reg_path"]) == reg_sha
          and json.loads(w["reg_path"].read_text())["model"]["checksum_manifest"]["sha256"] is None)
    run = base["runs"][0]
    prov = prov_for(base, reg_sha, run, val, w["n"])
    old = g.PREREG
    g.PREREG = w["reg_path"]
    check("S14 provenance_problems passes for an output carrying the bound value",
          g.provenance_problems(mem, run, prov, w["n"]) == [])
    check("S14 an output whose snapshot_SHA256SUMS differs -> excluded by KD",
          g.provenance_problems(mem, run, {**prov, "snapshot_SHA256SUMS": "0" * 64}, w["n"]) != [])
    g.PREREG = old

    def case(name, mutate=None, licence=None, sums_bytes=None):
        t = Path(tempfile.mkdtemp(prefix="afam_bind_", dir=w["root"]))
        rec = t / "g1s_snapshot.json"
        shutil.copy2(w["record"], rec)
        shutil.copy2(str(w["record"]) + ".sha256", str(rec) + ".sha256")
        h = rewrite(rec, mutate) if mutate else w["rec_sha"]
        snap = t / "snap"
        shutil.copytree(w["snap"], snap)
        if sums_bytes is not None:
            (snap / "SHA256SUMS").write_bytes(sums_bytes)
        check(f"S14 refused: {name}", lambda: refuses(lambda: dfam.check_snapshot_af(copy.deepcopy(base), reg_sha, snap, rec,
                                                                             licence or h)))
    t = Path(tempfile.mkdtemp(prefix="afam_bind_", dir=w["root"]))
    rec = t / "g1s_snapshot.json"
    rec.write_bytes(w["record"].read_bytes().replace(b'"fetched"', b'"fetchez"'))
    shutil.copy2(str(w["record"]) + ".sha256", str(rec) + ".sha256")
    check("S14 refused: one byte of the record changed (sidecar and licence)", lambda: refuses(
        lambda: dfam.bind_snapshot_record(copy.deepcopy(base), reg_sha, rec, w["rec_sha"])))
    case("the licence sha256 given wrong", licence="0" * 64)
    case("the record's registration sha256 differs", lambda r: r.update(prereg_sha256="1" * 64))
    case("one pin entry differs from registry_block.files", lambda r: r["files"][0]["pin"].update(hash="2" * 64))
    case("the SHA256SUMS text with one line reordered", lambda r: r.update(SHA256SUMS="".join(
        [r["SHA256SUMS"].splitlines(keepends=True)[1], r["SHA256SUMS"].splitlines(keepends=True)[0]]
        + r["SHA256SUMS"].splitlines(keepends=True)[2:])))
    case("a trailing blank line in the SHA256SUMS text", lambda r: r.update(SHA256SUMS=r["SHA256SUMS"] + "\n"))
    case("a snapshot SHA256SUMS file that differs from the record", sums_bytes=b"x")
    gi = next(k for k, e in enumerate(json.loads(w["record"].read_text())["files"]) if e["pin"]["kind"] == "git_blob")
    case("(A4-2) a git-blob entry with another sha256, the record's text kept (only check (vi))",
         lambda r: r["files"][gi].update(sha256="3" * 64))
    # S12 and the partial and segment rules (no model)
    items = [(str(k), f"{k}.jpg") for k in range(5)]
    image_sha = {f: "0" * 64 for _, f in items}
    calls = []

    def gen(i, _f):
        calls.append(i)
        return [f"cap {i}"], {"n_tokens": 1, "hit_max": False, "eos_found": True, "gen_s": 0.0}
    t = Path(tempfile.mkdtemp(prefix="afam_s12_", dir=w["root"]))
    out = t / "af_aya_cv295-short-T0.preds.json"
    where = {"machine_id": "m", "gpu": "g"}
    rows, segs, _ = dfam.decode_loop(items, image_sha, gen, out, "key-A", None, where, 2, True, log=dfam.hv.quiet)
    part = Path(str(out) + ".partial.jsonl")
    check("S12 a partial file of registration A is refused under amended key B", lambda: rows is None and refuses(
        lambda: dq.open_partial(part, "key-B")))
    lst = pf.archive([part, dfam.seg_path(out)], t / "archive")
    calls.clear()
    rows, segs, _ = dfam.decode_loop(items, image_sha, gen, out, "key-B", None, where, None, False, log=dfam.hv.quiet)
    check("S12 the operator helper archives it with its sha256 listed; the restarted run begins at image 1",
          lst["n"] == 2 and all(len(x["sha256"]) == 64 for x in lst["archived"]) and calls == [i for i, _ in items]
          and segs[0]["first_index"] == 1 and len(rows) == 5)
    part.write_text(part.read_text() + '{"image_id": "x", "capt', encoding="utf-8")
    check("S12/P4d a torn last partial line is dropped", lambda: dfam.repair_partial(part) == 5)
    p2 = t / "bad.partial.jsonl"
    p2.write_text('{"run_key": "k"}\n{"ima\n{"image_id": "1"}\n', encoding="utf-8")
    check("S12 a corrupt middle line refuses", lambda: refuses(lambda: dfam.repair_partial(p2)))
    segs = dfam.segments_from([{"event": "start", "first_index": 1, "machine_id": "m", "gpu": "g", "started_utc": "a"},
                               {"event": "start", "first_index": 5, "machine_id": "m", "gpu": "g2", "started_utc": "b"}],
                              9)
    check("S12 segments: a start with no end ends unplanned at the next start's first image - 1",
          [(s["first_index"], s["last_index"], s["planned_stop"]) for s in segs] == [(1, 4, False), (5, 9, False)])


def group_push() -> None:
    """S6: the named allowlist, the never list (one object), the PC count check and the superset report."""
    t = Path(tempfile.mkdtemp(prefix="afam_push_"))
    src = t / "src"
    reg = {"datasets": {}, "custody": {"never_on_run_host": copy.deepcopy(NEVER)},
           "audit_hook": {"refuse_paths": list(REFUSE_SYN)}, "model": {"checksum_manifest": {}}}
    rows = []
    for k, rel in enumerate(ALLOW_PATHS + list(MANIFESTS.values()) + ["scripts/host_bundle/install_system.sh",
                                                                       "scripts/host_bundle/SYSTEM_PACKAGES.txt"]):
        p = src / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(f"synthetic {rel}".encode())
        rows.append({"row": str(k + 1), "path": rel, "sha256": sha(p)})
    rows.append({"row": "15", "path": "manuscript/prereg/2026-12-02_a_fam/A_FAM_REG.json", "self": True})
    reg["push_allowlist"] = rows
    regp = t / "A_FAM_REG.json"
    regp.write_text(json.dumps(reg), encoding="utf-8")
    read = lambda rel: (src / rel).read_bytes()  # noqa: E731
    staged = pf.stage(reg, regp, t / "stage", read)
    want = {f"tree/{r['path']}" for r in rows}
    check("S6 the staged tree holds exactly the allowlist", set(staged) == want and {
        str(p.relative_to(t / "stage")) for p in (t / "stage").rglob("*") if p.is_file()} == want | {"PUSH_SHA256SUMS"})
    check("S6 PUSH_SHA256SUMS verifies", all(sha(t / "stage" / ln.split("  ", 1)[1]) == ln.split("  ", 1)[0] for ln in (
        t / "stage/PUSH_SHA256SUMS").read_text().splitlines()))
    extras = ["data/datasets/xm3600/test_data.json", "data/datasets/uitviic/test_data.json",
              "data/xm3600/oiv7_labels.json", "data/xm3600/vi_oiv7_map.json", "data/coco_probe/instance_gold.json",
              "data/uitviic/instance_gold.json", "data/results/a_dchecks/freeze/instance_gold_full5000.json",
              "data/results/p1-gold-short.json", "data/object_gold/sample.json", "data/xm3600/manifest.json",
              "data/datasets/karpathy/dataset_coco.json", "data/coco/annotations/captions_val2014.json",
              "manuscript/prereg/2026-11-12_a_e3_arm/topup1/assignment.json",
              "manuscript/prereg/2026-11-12_a_e3_arm/topup1/practice.json",
              "manuscript/prereg/2026-11-12_a_e3_arm/topup1/overlap_images_topup1.txt", ".git/HEAD",
              "x/vsps_labels/x.json", "x/.vsps_sealed", "data/results/a_e3/ae3_aya_vision_8b_xm600-short.preds.json",
              "data/results/a_n2/a_n2_run.json", "data/results/xm3600/xm3600_zeroshot-detailed.preds.json",
              ".session_backup/2026-10-20/g2b_score/outputs/g2b_q3_xm600-detailed-T0.preds.json",
              ".session_backup/x/g2b_q3_cv295-short-T05.samples.jsonl"] + REFUSE_SYN
    hooked = [e for e in extras if set(e.split("/")) & sf.REFUSE_COMPONENTS]
    subprocess.run([sys.executable, "-I", "-B", "-c", "import pathlib, sys\nfor p in sys.argv[1:]:\n"
                    "    pathlib.Path(p).parent.mkdir(parents=True, exist_ok=True)\n"
                    "    pathlib.Path(p).write_bytes(b'synthetic')", *[str(src / e) for e in hooked]], check=True)
    for e in extras:
        p = src / e
        if e not in hooked:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(b"synthetic")
        r2 = copy.deepcopy(reg)
        r2["push_allowlist"].append({"row": "x", "path": e, "sha256": "0" * 64 if e in hooked else sha(p)})
        check(f"S6 refused even when added to the allowlist: {e}", lambda: refuses(lambda: pf.stage(
            r2, regp, t / f"stage_{random.random()}", read)))
    r2 = copy.deepcopy(reg)
    r2["push_allowlist"].append({"row": "x", "path": "scripts/a_family/", "sha256": None})
    check("S6 a folder entry in the list is refused", lambda: refuses(lambda: pf.stage(r2, regp, t / "stage_f", read)))
    check("S6 the PC count check reads the same list: the synthetic tree with the extras counts > 0, the clean "
          "staged tree 0", pf.count_never(reg, src)["total"] >= len(extras)
          and pf.count_never(reg, t / "stage/tree")["total"] == 0)
    check("S6 the registration JSON file name does not match the never list (CC-602r W6)",
          pf.never_reason("manuscript/prereg/2026-12-02_a_fam/A_FAM_REG.json", NEVER) is None)
    rep = pf.never_superset(reg, REQUIRED)
    check("S6 g1_never_list: superset of the v3 list, refuse_paths and the UML never rows", rep["superset"])
    for k in ("paths", "components", "names"):
        for x in NEVER[k]:
            r2 = copy.deepcopy(reg)
            r2["custody"]["never_on_run_host"][k].remove(x)
            check(f"S6 removing {k} entry {x} from the list is reported", not pf.never_superset(r2, REQUIRED)[
                "superset"])


def group_prompts() -> None:
    """S8: prompts through the lookup; a changed text and an unknown mode are refused."""
    reg = {"decode": {"prompts": prompt_shas()}}
    texts = {m: dfam.prompt_for(reg, m) for m in ("short", "two", "detailed", "detailed320")}
    check("S8 prompt shas (16) through the lookup: short, two, detailed, detailed320", {
        m: hashlib.sha256(t.encode()).hexdigest()[:16] for m, t in texts.items()} == {**P_PREFIX, "detailed320":
                                                                                      P_PREFIX["detailed"]})
    t = Path(tempfile.mkdtemp(prefix="afam_s8_"))
    ev = t / "evaluate.py"
    src = (ROOT / "scripts/evaluate.py").read_text(encoding="utf-8")
    ev.write_text(src.replace("bức ảnh", "buc ảnh", 1), encoding="utf-8")  # the first "bức ảnh" is the detailed text
    check("S8 one diacritic changed in a copy of evaluate.py -> refused",
          lambda: ev.read_text(encoding="utf-8") != src and all(refuses(lambda m=m: dfam.prompt_for(reg, m, ev))
                                                                for m in ("detailed", "detailed320")))
    check("S8 a mode with no decode.prompts entry -> refused", lambda: refuses(lambda: dfam.prompt_for(reg, "medium")))


def group_static() -> None:
    """S3 (name part) and S10 (allowlist closure in a tree built from the allowlist alone)."""
    names = {n.name for f in ("decode_family.py", "score_family.py") for n in ast.walk(ast.parse(
        (HERE / f).read_text(encoding="utf-8"))) if isinstance(n, ast.FunctionDef)}
    clash = sorted(names & REUSED_NAMES - {"selftest", "main"})
    check("S3 no def in the two new files shares a name with a reused function", not clash, str(clash))
    t = Path(tempfile.mkdtemp(prefix="afam_s10_"))
    tree = t / "tree"
    for rel in ALLOW_PATHS:
        (tree / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / rel, tree / rel)
    for rel in MANIFESTS.values():
        (tree / rel).parent.mkdir(parents=True, exist_ok=True)
        (tree / rel).write_text("1\t1.jpg\t" + "0" * 64 + "\n2\t2.jpg\t" + "0" * 64 + "\n", encoding="utf-8")
    p = subprocess.run([sys.executable, "-I", "-B", str(tree / "scripts/a_family/decode_family.py"), "selftest",
                        "--cpu"], cwd=t, capture_output=True, text=True, timeout=280,
                       env={"PATH": os.environ.get("PATH", "/usr/bin"), "HOME": str(t)})
    check("S10 decode_family.py selftest --cpu passes in a tree of the allowlist alone (no ModuleNotFoundError, no "
          "file opened outside the tree, the Python install and the temp folder)",
          p.returncode == 0 and "selftest ok" in p.stdout and "ModuleNotFoundError" not in p.stderr,
          (p.stdout[-400:] + p.stderr[-800:]))


GROUPS = {"pure": group_pure, "hook": group_hook, "load": group_load, "world": group_world, "trunc": group_trunc,
          "truncq": group_truncq, "gates": group_gates, "stop": group_stop, "bind": group_bind, "push": group_push,
          "prompts": group_prompts, "static": group_static}


# ------------------------------------------------------------------------------------------------ real data (G1)
def real_checks(reg_path: Path, images: Path | None) -> None:
    """Laptop at G1 under a licence: S1, S2, S3, S4a, S5, S6 (real list), S8 (real JSON). Reads references and golds
    (S1, S2) and committed results (g2b_score.json, bracket_result.json); prints only equality booleans."""
    reg = dfam.load_af_reg(reg_path)
    g2b = ROOT / "manuscript/prereg/2026-10-18_g2b_qwen3vl_ladder.json"
    bk = ROOT / ".session_backup/2026-10-20/g2b_score/outputs"
    t = Path(tempfile.mkdtemp(prefix="afam_real_"))
    out = t / "replay.json"
    sf.replay_g2b(g2b, bk, out)
    mine, ref = json.loads(out.read_text()), json.loads((ROOT / "data/results/g2b/g2b_score.json").read_text())

    def strip(x):
        if isinstance(x, dict):
            return {k: strip(v) for k, v in x.items() if k != "registration"}
        return [strip(v) for v in x] if isinstance(x, list) else x
    check("S1 driver replay of G2-B equals g2b_score.json (predictions, descriptive, kill_rules)",
          all(strip(mine["datasets"][s][k]) == ref["datasets"][s][k] for s in SETS for k in ref["datasets"][s])
          and mine["kill_rules"] == ref["kill_rules"] and mine["verdicts"] == ref["verdicts"])
    cp = t / "bk"
    shutil.copytree(bk, cp)
    f = next(cp.glob("g2b_q3_cv295-short-T0.preds.json"))
    f.write_bytes(f.read_bytes()[:-2] + b" \n")
    check("S1 mutant: one backup byte changed -> the loader refuses it", lambda: refuses(lambda: sf.replay_g2b(g2b, cp, t / "m")))
    greg = g.jload(g2b)
    g.PREREG = g2b
    caps, exc = g.load_runs({**greg, "runs": [r for r in greg["runs"] if r["dataset"] == "xm600"]}, bk,
                            {"xm600": 600})
    ds = g.Dataset(greg, "xm600", caps, {})
    b = sf.bracket_af_b1(greg, ds, greg["families"]["xm600"]["LADDER"], "objects_in")
    br = json.loads((ROOT / "data/results/n_f1/bracket_result.json").read_text())["sets"]["xm600"]["slopes"]
    check("S2 bracket replay equals bracket_result.json (lower and upper, point and CI)",
          b["parts"][0]["point"] == br["lower"]["point"] and b["parts"][0]["ci95"] == br["lower"]["ci95"]
          and b["upper"]["point"] == br["upper"]["point"] and b["upper"]["ci95"] == br["upper"]["ci95"])
    head = {p: hashlib.sha256(subprocess.run(["git", "-C", str(ROOT), "show", f"HEAD:{p}"], capture_output=True)
                              .stdout).hexdigest() for p in reg["reused"]}
    check("S3 reused files equal their pins at HEAD and on disk", all(
        head[p] == h and sha(ROOT / p) == h for p, h in reg["reused"].items()))
    a3 = json.loads((ROOT / "manuscript/prereg/2026-10-30_a_t3/a_t3_registry.json").read_text())["models"][
        "aya_vision_8b"]
    m = reg["model"]
    kinds = [x["kind"] for x in m["registry_block"]["files"].values()]
    check("S4a model block equals a_t3_registry models.aya_vision_8b; checksum_manifest form; batch 1; 13 pins (5/8)",
          m["registry_block"] == a3 and m["checksum_manifest"]["sha256"] is None and m["checksum_manifest"][
              "from_record"] == "data/results/a_family/g1s_snapshot.json" and m["run_overrides"]["batch_size"] == 1
          and m["revision"] == "d7601ac8fd3baf6f59c5fc9514c618ef0f24268f" and len(kinds) == 13
          and kinds.count("sha256") == 5 and kinds.count("git_blob") == 8)
    lists = {"cv295": "data/coco_probe/probe_val2017_ids.txt", "uv231": "data/results/a_dchecks/freeze/uitviic231_ids.txt",
             "xm600": "data/xm3600_subset.txt"}
    for s, spec in reg["datasets"].items():
        p = ROOT / spec["manifest"]["path"]
        rows = [x.split("\t") for x in p.read_text(encoding="utf-8").splitlines()]
        idset = set((ROOT / lists[s]).read_text().split())
        ok = sha(p) == spec["manifest"]["sha256"] and all(len(r) == 3 for r in rows) and len(rows) == spec[
            "n_images"] and len({r[0] for r in rows}) == len(rows) and {r[0] for r in rows} == idset and not any(
            len(c.split(" ")) >= 3 for r in rows for c in r)
        if images is not None:
            ok = ok and all(sha(images / "datasets" / spec["image_dir"] / r[1]) == r[2] for r in rows)
        check(f"S5 manifest {s}: pin, three columns, rows, distinct ids, id set, no caption text"
              + (", image sha256" if images else ""), ok)
    st = pf.stage(reg, reg_path, t / "stage", lambda rel: subprocess.run(
        ["git", "-C", str(ROOT), "show", f"HEAD:{rel}"], capture_output=True, check=True).stdout)
    check("S6 real list: the allowlist stages and PUSH_SHA256SUMS verifies", len(st) == len(reg["push_allowlist"]))
    check("S8 real JSON: prompts through the lookup", {m: hashlib.sha256(dfam.prompt_for(reg, m).encode()).hexdigest()[
        :16] for m in ("short", "two", "detailed", "detailed320")} == {**P_PREFIX, "detailed320": P_PREFIX["detailed"]})


# ------------------------------------------------------------------------------------------------ main
def run_groups(names) -> None:
    for n in names:
        try:
            GROUPS[n]()
        except BaseException as e:  # noqa: BLE001
            CHECKS.append({"name": f"GROUP {n}", "ok": False, "detail": f"CRASH {type(e).__name__}: {e}"})


def child(mid: str) -> int:
    spec = SPEC
    run_groups([spec[4]])
    crash = [c for c in CHECKS if c["name"].startswith("GROUP ")]
    killed = [c for c in CHECKS if not c["ok"] and c["name"].startswith(spec[5]) and c not in crash]
    if killed:
        print(f"KILLED {mid} by: {killed[0]['name']} | {killed[0]['detail'][:200]}")
        return 1
    print(f"CRASH {mid}: {crash[0]['detail'][:300]}" if crash else f"SURVIVED {mid}")
    return 2 if crash else 0


def main() -> int:
    if MUTANT_ID:
        return child(MUTANT_ID)
    ap = argparse.ArgumentParser()
    ap.add_argument("record", type=Path)
    ap.add_argument("--no-mutants", action="store_true")
    ap.add_argument("--groups", nargs="*")
    ap.add_argument("--real", type=Path)
    ap.add_argument("--images", type=Path)
    a = ap.parse_args()
    if a.real:
        real_checks(a.real, a.images)
    else:
        run_groups(a.groups or list(GROUPS))
    fails = [c for c in CHECKS if not c["ok"]]
    for c in fails:
        print(f"FAIL {c['name']} | {c['detail'][:400]}")
    print(f"unmutated source: {'PASS' if not fails else 'FAIL'} ({len(CHECKS) - len(fails)} of {len(CHECKS)} checks)")
    results = []
    if not a.no_mutants and not a.real and not fails:
        for m in MUTANTS:
            p = subprocess.run([sys.executable, "-I", "-B", str(Path(__file__)), "--mutant", m[0]], capture_output=True,
                               text=True, timeout=1800)
            last = (p.stdout.strip().splitlines() or [f"no output rc {p.returncode}"])[-1]
            results.append({"id": m[0], "file": m[1], "group": m[4], "expected_check": m[5], "rc": p.returncode,
                            "line": last})
            print(last)
        print(f"mutants killed: {sum(r['rc'] == 1 for r in results)} of {len(results)}")
    rec = {"schema": "vsps.a_family_selftest.v1", "python": sys.version.split()[0], "numpy": np.__version__,
           "test_sha256": sha(Path(__file__)), "scripts_sha256": {f: sha(HERE / f) for f in NEW},
           "mode": "real" if a.real else "synthetic", "checks": CHECKS, "n_checks": len(CHECKS),
           "n_fail": len(fails), "mutants": results,
           "mutants_killed": sum(r["rc"] == 1 for r in results), "n_mutants": len(results)}
    a.record.parent.mkdir(parents=True, exist_ok=True)
    a.record.write_text(json.dumps(rec, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"record {a.record} sha256 {sha(a.record)}")
    ok = not fails and all(r["rc"] == 1 for r in results)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
