#!/usr/bin/env python3
"""A-GONOGO self-tests (registration 2026-12-03_a_gonogo, SELFTEST_PLAN T1-T13) on synthetic worlds only.

Runs on the investigator's PC or a rented host, never on the laptop. No test reads a caption, reference, label,
status, anchor key or result file of the project: every input is generated here.

  python3 -I -B scripts/a_gonogo/test_gonogo.py REC.json         all groups (unmutated), then every mutant in a child
  python3 -I -B scripts/a_gonogo/test_gonogo.py --mutant Mxx     one mutant (child process): its group only
  python3 -I -B scripts/a_gonogo/test_gonogo.py --world DIR --n N --code-root ROOT
                                                                   the synthetic generator only (smoke; no test)
Each run copies the code tree (PC_TEST_FILES.sha256 and this package) into a fresh temporary folder, so a mutant
never touches the staged bytes. A mutant is killed only when a check of its named group fails; an exception that
escapes a group is a CRASH, never a kill.
"""
from __future__ import annotations

import hashlib
import importlib.util
import itertools
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
import time
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
STAGE = HERE.parents[1]
CHECKS: list = []
MUTANT_ID = sys.argv[2] if len(sys.argv) > 2 and sys.argv[1] == "--mutant" else None

# ================================================================================================ HAND TABLES
# Copied unchanged from ~/vsps_out/a_gonogo_code/work/hand_tables_T7.py (sha256 968d8342..., written
# 2026-12-02T19:22:02Z, before gonogo.py existed; CC-608 N7).

# Step 2: state from (A_b, L_b). Rows: every A_b of the first-match list, both L_b values.
HAND_STATE = {
    ("NR", "PASS"): "NR", ("NR", "FAIL"): "NR",
    ("LEV0", "PASS"): "FALLS", ("LEV0", "FAIL"): "FALLS",
    ("SPLIT", "PASS"): "OPEN", ("SPLIT", "FAIL"): "FALLS",
    ("GOLD", "PASS"): "STANDS", ("GOLD", "FAIL"): "FALLS",
    ("AGAINST", "PASS"): "FALLS", ("AGAINST", "FAIL"): "FALLS",
    ("RULE", "PASS"): "FALLS", ("RULE", "FAIL"): "FALLS",
    ("UNSPLIT", "PASS"): "OPEN", ("UNSPLIT", "FAIL"): "FALLS",
    ("OTHER", "PASS"): "FALLS", ("OTHER", "FAIL"): "FALLS",
    ("NONE", "PASS"): "OPEN", ("NONE", "FAIL"): "FALLS",
}

# Step 3: verdict over the 16 ordered pairs of states (first backbone, second backbone).
HAND_VERDICT = {
    ("STANDS", "STANDS"): "GO",
    ("STANDS", "FALLS"): "CONDITIONAL-ONE", ("FALLS", "STANDS"): "CONDITIONAL-ONE",
    ("STANDS", "OPEN"): "CONDITIONAL-ONE", ("OPEN", "STANDS"): "CONDITIONAL-ONE",
    ("STANDS", "NR"): "CONDITIONAL-ONE", ("NR", "STANDS"): "CONDITIONAL-ONE",
    ("OPEN", "OPEN"): "CONDITIONAL-OPEN",
    ("OPEN", "NR"): "CONDITIONAL-OPEN", ("NR", "OPEN"): "CONDITIONAL-OPEN",
    ("FALLS", "FALLS"): "NO-GO",
    ("FALLS", "OPEN"): "NO-GO", ("OPEN", "FALLS"): "NO-GO",
    ("FALLS", "NR"): "NO-GO", ("NR", "FALLS"): "NO-GO",
    ("NR", "NR"): "NO VERDICT",
}


# Step 1, written as an independent rule (the hand version of the first-match list). Inputs are term outcomes:
#   rg: outcome of the recall-gold group (R_g alone), on its Holm-adjusted (a): "carries" | "against" | "neither"
#   sc: outcome of the scoring group {P_g, P_h} on its Holm-adjusted (a)
#   pg, ph: outcome of each scoring player on its own unadjusted interval
#   v, om: outcome of the vocabulary and pooling groups
#   lev0: sign(Delta without s*) differs from sign(Delta); nr: an anchor (or census, or M check) failed
def hand_A(rg, sc, pg, ph, v, om, lev0=False, nr=False):
    if nr:
        return "NR"
    if lev0:
        return "LEV0"
    pg_carries = sc == "carries" and pg == "carries"
    ph_carries = sc == "carries" and ph == "carries"
    rg_carries = rg == "carries"
    gold_carries = rg_carries or pg_carries
    gold_against = rg == "against" or pg == "against"
    if (rg_carries and pg == "against") or (pg_carries and rg == "against"):
        return "SPLIT"
    if gold_carries:
        return "GOLD"
    if gold_against:
        return "AGAINST"
    if ph_carries:
        return "RULE"
    if sc == "carries":
        return "UNSPLIT"
    if v == "carries" or om == "carries":
        return "OTHER"
    return "NONE"


# Explicit rows (rg, sc, pg, ph, v, om, lev0, nr) -> A_b, read off PREREG 7.8 by hand.
HAND_A_ROWS = [
    (("neither", "neither", "neither", "neither", "neither", "neither", False, True), "NR"),
    (("carries", "carries", "carries", "carries", "carries", "carries", True, False), "LEV0"),
    (("carries", "neither", "against", "neither", "neither", "neither", False, False), "SPLIT"),
    (("against", "carries", "carries", "neither", "neither", "neither", False, False), "SPLIT"),
    (("carries", "carries", "neither", "carries", "neither", "neither", False, False), "GOLD"),
    (("neither", "carries", "carries", "carries", "neither", "neither", False, False), "GOLD"),
    (("neither", "neither", "carries", "neither", "neither", "neither", False, False), "NONE"),
    (("against", "carries", "neither", "carries", "neither", "neither", False, False), "AGAINST"),
    (("neither", "neither", "against", "neither", "carries", "neither", False, False), "AGAINST"),
    (("neither", "carries", "neither", "carries", "carries", "neither", False, False), "RULE"),
    (("neither", "carries", "neither", "neither", "carries", "neither", False, False), "UNSPLIT"),
    (("neither", "against", "neither", "neither", "carries", "neither", False, False), "OTHER"),
    (("neither", "neither", "neither", "neither", "neither", "carries", False, False), "OTHER"),
    (("neither", "neither", "neither", "neither", "neither", "neither", False, False), "NONE"),
    (("neither", "neither", "neither", "carries", "neither", "neither", False, False), "NONE"),
]
# ================================================================================================ end of hand tables

# Registered sentence forms typed from PREREG 7.8 and 18.1 (the "part of" forms verbatim), for T7 (j)
PART_OF_GO = {
    "ABSTRACT-HEAD": "gold content carries part of the label step on both backbones, also without the most verbose "
                     "system;",
    "HIGHLIGHT-1": "On XM3600 gold content carries part of the label-step change on both backbones",
    "CONTRIBUTION-1": "; post hoc, gold content carries part of its label step on both backbones",
    "SEC1": "Post hoc, the gold's content carries part of the label step on both backbones, also without the most "
            "verbose system (Section 6.2).",
    "SEC10": "; post hoc, its gold content carries part of that step on both backbones"}
PLAIN_GO = {
    "ABSTRACT-HEAD": "gold content carries the label step on both backbones, also without the most verbose system;",
    "HIGHLIGHT-1": "On XM3600 gold content carries the label-step slope change on both backbones",
    "CONTRIBUTION-1": "; post hoc, gold content carries its label step on both backbones",
    "SEC1": "Post hoc, the gold's content carries the label step on both backbones, also without the most verbose "
            "system (Section 6.2).",
    "SEC10": "; post hoc, its gold content carries that step on both backbones"}
PART_OF_ONE = {
    "ABSTRACT-HEAD": "gold content carries part of the label step on the first backbone only;",
    "HIGHLIGHT-1": "On XM3600 gold content carries part of the label-step change on one backbone only",
    "SEC1": "Post hoc, the gold's content carries part of the label step on the first backbone only (Section 6.2)."}

# Registered input paths (PREREG 10.5), repeated here so that the generator runs without importing gonogo
B1_NAMES = ("fuse2_s42-detailed", "fuse2_s42-short", "p1_s43-detailed", "p1_s43-short", "zeroshot-detailed",
            "zeroshot-short")
OUT_G2B = ".session_backup/2026-10-20/g2b_score/outputs"
LADDER = [f"g2b_q3_xm600-{m}-{t}" for m, t in (("short", "T0"), ("detailed", "T0"), ("short", "T05"),
                                                ("detailed", "T05"), ("short", "T08"), ("detailed", "T08"))]
P = {"subset": "data/xm3600_subset.txt", "test_data": "data/datasets/xm3600/test_data.json",
     "labels": "data/xm3600/oiv7_labels.json", "desc": "data/datasets/xm3600/oiv7/oidv7-class-descriptions.csv",
     "vmap": "data/xm3600/vi_oiv7_map.json", "prereg_b1": "manuscript/prereg/2026-10-14_xm3600_predictions.json",
     "prereg_b2": "manuscript/prereg/2026-10-18_g2b_qwen3vl_ladder.json",
     "bracket": "data/results/n_f1/bracket_result.json",
     "verdict": ".session_backup/2026-10-14/r12_verify/xm3600_full_verdict.json",
     "g2b": "data/results/g2b/g2b_score.json", "a1": "data/results/a1_robustness/a1_system_robustness.json",
     "out": "data/results/a_gonogo"}
# Paths of the G2-B registration's frozen_files (names only; check_pins is a no-op in the synthetic tree)
G2B_FROZEN = ["scripts/evaluate.py", "scripts/coco_probe.py", "scripts/e5_sample.py", "scripts/score_coco_probe.py",
              "data/coco_probe/coco80_vi.json", "data/coco_probe/chair_synonyms.txt", "rescap/chair.py",
              "scripts/xm3600_oiv7.py", "rescap/vlm/mock.py", "rescap/vlm/base.py", "scripts/clean_supervision.py",
              "scripts/abs_halluc.py", "data/coco_probe/probe_val2017_ids.txt", "data/coco_probe/manifest.json",
              "data/coco_probe/instance_gold.json", "data/datasets/karpathy/dataset_coco.json",
              ".session_backup/2026-10-13/research_r9/C8_backbone/s0/val2017_names.txt",
              "data/datasets/uitviic/test_data.json", "data/uitviic/instance_gold.json",
              "data/datasets/xm3600/test_data.json", "data/xm3600_subset.txt", "data/xm3600/oiv7_labels.json",
              "data/xm3600/vi_oiv7_map.json", "data/datasets/xm3600/oiv7/oidv7-class-descriptions.csv"]

# Mutants: (id, old text in gonogo.py (exactly once), new text, group whose failing check counts as the kill)
MUTANTS = [
    ("M01", 'if o.index("Pg") < o.index("Ph")]', 'if o.index("Pg") != o.index("Ph")]', "T2"),
    ("M02", 'if o.index("Pg") < o.index("Ph")]', 'if o.index("Pg") < o.index("Ph")][1:]', "T2"),
    ("M03", "out[j].append(val[ckey(cell_of(sw))] - before)", "out[j].append(before - val[ckey(cell_of(sw))])",
     "T2"),
    ("M04", "return count != 0 and abs(count - cut) <= MC_WINDOW", "return abs(count - cut) <= MC_WINDOW", "T6"),
    ("M05", "(order.index(k) + 1)", "(sorted(counts, key=counts.get).index(g) + 1)", "T6"),
    ("M06", "big = abs(phi) >= SESOI and abs(phi_m) >= SESOI", "big = abs(phi) > SESOI and abs(phi_m) > SESOI",
     "T6"),
    ("M07", "if a and sd != 0 and sgn(phi) == sd and sgn(phi_m) == sgn(phi) and big and not lev0:",
     "if a and sd != 0 and sgn(phi) == sd and abs(phi) >= SESOI and not lev0:", "T6"),
    ("M08", "if a and sd != 0 and sgn(phi) == sd and sgn(phi_m) == sgn(phi) and big and not lev0:",
     "if a and sd != 0 and sgn(phi_m) == sgn(phi) and big and not lev0:", "T6"),
    ("M09", "a = ph[t] <= ALPHA and not flag", "a = p[t] <= ALPHA and not flag", "T6"),
    ("M10", "cut, flag = cuts[t], mc and mc_flag(k, cuts[t])", "cut, flag = cuts[t], False", "T6"),
    ("M11", 'if (rg and pg_against) or (pg and rg_against):\n        return "SPLIT"\n    if rg or pg:\n'
            '        return "GOLD"',
     'if rg or pg:\n        return "GOLD"\n    if (rg and pg_against) or (pg and rg_against):\n'
     '        return "SPLIT"', "T7"),
    ("M12", 'if L == "PASS" and A == "GOLD":', 'if L == "PASS" and A in ("GOLD", "SPLIT"):', "T7"),
    ("M13", 'if "FALLS" in pair:\n        return "NO-GO"\n    if "OPEN" in pair:\n        return "CONDITIONAL-OPEN"',
     'if "OPEN" in pair:\n        return "CONDITIONAL-OPEN"\n    if "FALLS" in pair:\n        return "NO-GO"', "T7"),
    ("M14", 'return "the most verbose system" if bbs and all(b.get("s_star_is_most_verbose") for b in bbs) else',
     'return "the most verbose system" if bbs else', "T7"),
    ("M15", 'part = any(bbs[b]["phi_point"]["Pg"] + bbs[b]["phi_point"]["Rg"] < bbs[b]["Delta"] for b in stands)',
     'part = any(bbs[b]["phi_point"]["Pg"] + bbs[b]["phi_point"]["Rg"] >= bbs[b]["Delta"] for b in stands)', "T7"),
    ("M16", "f\"({'one backbone' if one_nr else 'two backbones'})\"", '"(two backbones)"', "T7"),
    ("M17", '"pass": ci is not None and ci[0] > 0 and float(dm[0]) >= SESOI and not flag}',
     '"pass": float(dm[0]) >= SESOI and not flag}', "T5"),
    ("M18", 'if not (b["one_ref"] < b["c0"] < b["c1"])', 'if not (b["one_ref"] <= b["c0"] <= b["c1"])', "T5"),
    ("M19", "xm = np.delete(x, i, 0)\n        bm = {k: slope_fn(xm, np.delete(f, i, 0)) for k, f in F.items()}",
     "xm = x\n        bm = {k: slope_fn(xm, f) for k, f in F.items()}", "T5"),
    ("M20", "key=lambda k: (h[k], x[k], -k)", "key=lambda k: (h[k], -x[k], -k)", "T4"),
    ("M21", 'if not w and (_pinned_frame(frame, BRACKET_REL, "sha", "check_pins")\n'
            '                          or _pinned_frame(frame, G2B_REL, "sha256_file", "check_pins")):',
     "if not w:", "T8"),
    ("M22", 'return "executed-closure file opened outside the import system"', "return None", "T8"),
    ("M23", 'return None if ok else "subprocess other than git show HEAD:<hash-only path> from score_g2b.check_pins"',
     "return None", "T8"),
    ("M24", '            if any(t in o for t in texts):\n                bad.append(f"{path}: holds caption text")',
     "            pass", "T12"),
    ("M25", 'if p.exists() or Path(str(p) + ".sha256").exists():', "if False:", "T12"),
    ("M26", "    for p in written:\n        try:\n            os.remove(p)",
     "    for p in []:\n        try:\n            os.remove(p)", "P"),
    ("M27", '("L", "fed-err"): ("nOp", "nO")', '("L", "fed-err"): ("nOp", "nOo")', "T1"),
    ("M28", 'return (cols["nR"] > 0) & (cols["nRo"] > 0) & (cols["nG"] > 0)',
     'return (cols["nR"] > 0) & (cols["nRo"] > 0)', "T1"),
    ("M29", "TOL_A = 0.005", "TOL_A = 0.01", "T10"),
    ("M30", '"u_V": b - a,', '"u_V": a - b,', "T2"),
    ("M31", "return min(1.0, 2.0 * min(float((d <= 0).mean()), float((d >= 0).mean())))",
     "return min(1.0, min(float((d <= 0).mean()), float((d >= 0).mean())))", "T6"),
    ("M32", "(PREREG_B1, PREREG_B2, SUBSET)}", "(PREREG_B1, PREREG_B2, SUBSET, TEST_DATA)}", "T8"),
    ("M33", "lev0 = sgn(delta_m) != sgn(delta)", "lev0 = False", "T6"),
    ("M34", 'pg, ph, rg = sc and t["Pg"] == "carries", sc and t["Ph"] == "carries", t["recall"] == "carries"',
     'pg, ph, rg = t["Pg"] == "carries", sc and t["Ph"] == "carries", t["recall"] == "carries"', "T7"),
    # CC-610: J02 (refusal parse; changed code never executes), J03 (closure blob drift), J01 (AMENDMENT_01 lexicons)
    ("M35", 'return ast.literal_eval(s[s.index("["):])', 'return ast.literal_eval(s.split(": ", 1)[1])', "T12"),
    ("M36", "and disk.get(r) != pinned[r])", "and False)", "T12"),
    ("M37", '**{p: "r" for p in LEXICONS}, ', "", "T8"),
    ("M38", 'if any(p.endswith(".py") for p in bad):', "if False:", "T12"),
]


# ------------------------------------------------------------------------------------------------ harness
def check(name: str, ok, detail="") -> bool:
    CHECKS.append({"name": name, "ok": bool(ok), "detail": str(detail)[:400]})
    if not ok:
        print(f"FAIL {name} | {str(detail)[:300]}", flush=True)
    return bool(ok)


def guarded(name: str, fn) -> None:
    """A named check whose computation may raise: an exception fails the check (and kills a mutant)."""
    try:
        r = fn()
        ok, detail = (r if isinstance(r, tuple) else (r, ""))
    except Exception as e:  # noqa: BLE001
        ok, detail = False, f"exception {type(e).__name__}: {e}"
    check(name, ok, detail)


def sha_file(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def build_tree(dest: Path, mutant: tuple | None) -> Path:
    """A fresh code tree: the files of PC_TEST_FILES.sha256 and this package, sha-checked; gonogo.py mutated if
    asked (the old text must occur exactly once)."""
    for line in (HERE / "PC_TEST_FILES.sha256").read_text(encoding="utf-8").splitlines():
        h, rel = line.split(None, 1)
        src = STAGE / rel
        if sha_file(src) != h:
            raise SystemExit(f"staged file differs from PC_TEST_FILES.sha256: {rel}")
        (dest / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dest / rel)
    pkg = dest / "scripts/a_gonogo"
    pkg.mkdir(parents=True, exist_ok=True)
    for f in ("gonogo.py", "g1_pins.py", "test_gonogo.py"):
        shutil.copyfile(HERE / f, pkg / f)
    if mutant:
        src = (pkg / "gonogo.py").read_text(encoding="utf-8")
        if src.count(mutant[1]) != 1:
            print(f"BAD_TARGET {mutant[0]}: target occurs {src.count(mutant[1])} times", flush=True)
            raise SystemExit(3)
        (pkg / "gonogo.py").write_text(src.replace(mutant[1], mutant[2]), encoding="utf-8")
    (dest / "SYNTHETIC_TREE").write_text("synthetic test tree; no project data\n", encoding="utf-8")
    return dest


def import_gonogo(tree: Path):
    sys.path.insert(0, str(tree / "scripts/a_gonogo"))
    import gonogo  # noqa: E402
    return gonogo


def load_vg(G, tree: Path):
    """score_g2b and the v3 module as bracket.load_modules loads them, without check_pins (no registration here)."""
    sys.path.insert(0, str(tree / "scripts/g2b"))
    import score_g2b as g  # noqa: E402
    spec = importlib.util.spec_from_file_location("evaluate_xm3600_predictions_v3", tree / G.bracket.V3)
    v = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(v)
    G.bracket.g, G.bracket.v = g, v
    return g, v


# ------------------------------------------------------------------------------------------------ synthetic worlds
def vocabulary(code_root: Path, k: int = 24) -> list:
    """(surface word, class) pairs that the registered matcher finds one by one and together."""
    sys.path.insert(0, str(code_root))
    from rescap.chair import objects_in  # noqa: E402
    from rescap.vi.lexicon import NOUN_CLASSIFIER  # noqa: E402
    chosen: list = []
    for w in sorted(NOUN_CLASSIFIER):
        if len(chosen) == k:
            break
        c = objects_in("có " + w)
        if len(c) != 1 or c[0] in {x[1] for x in chosen}:
            continue
        both = objects_in("có " + " và ".join([x[0] for x in chosen] + [w]))
        if set(both) == {x[1] for x in chosen} | {c[0]}:
            chosen.append((w, c[0]))
    if len(chosen) < k:
        raise SystemExit(f"vocabulary: only {len(chosen)} words")
    return chosen


def jwrite(path: Path, obj) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = (json.dumps(obj, ensure_ascii=False, indent=1) + "\n").encode("utf-8")
    path.write_bytes(data)
    return hashlib.sha256(data).hexdigest()


def make_world(tree: Path, n: int, seed: int, code_root: Path) -> dict:
    """XM3600-shaped synthetic world at the registered paths: ids, references, OIV7 map and labels, both
    registrations, 6 + 6 caption sets (second backbone with sidecars and provenance), placeholder anchor keys."""
    rng = random.Random(seed)
    voc = vocabulary(code_root)
    word = {c: w for w, c in voc}
    classes = [c for _, c in voc]
    mapped = classes[:14]
    unmapped = classes[14:]
    ids = sorted(f"{rng.getrandbits(60):016x}" for _ in range(n))
    (tree / P["subset"]).parent.mkdir(parents=True, exist_ok=True)
    (tree / P["subset"]).write_text("\n".join(ids) + "\n", encoding="utf-8")
    mid = {c: f"/m/{k:05d}" for k, c in enumerate(mapped)}
    (tree / P["desc"]).parent.mkdir(parents=True, exist_ok=True)
    (tree / P["desc"]).write_text("".join(f"{mid[c]},Thing{k}\n" for k, c in enumerate(mapped))
                                  + "/m/99999,Unused\n", encoding="utf-8")
    jwrite(tree / P["vmap"], {"_note": "synthetic", **{c: {"pos": [f"Thing{k}"], "neg": [f"Thing{k}"]}
                                                       for k, c in enumerate(mapped)}})
    labels, anns, truth = {}, [], {}
    for i in ids:
        pos = [c for c in mapped if rng.random() < 0.35]
        ab = [c for c in mapped if c not in pos and rng.random() < 0.45]
        labels[i] = {"pos": [mid[c] for c in pos], "neg": [mid[c] for c in ab]}
        tr = set(pos) | set(rng.sample(unmapped, rng.randint(0, 3)))
        truth[i] = tr
        only_unmapped = rng.random() < 0.08
        for _ in range(rng.choice((2, 2, 2, 3))):
            pool = unmapped if only_unmapped else (sorted(tr) if tr and rng.random() < 0.6 else classes)
            ref = rng.sample(pool, min(len(pool), rng.randint(1, 3)))
            anns.append({"image_id": i, "caption": "có " + " và ".join(word[c] for c in ref)})
    jwrite(tree / P["labels"], labels)
    jwrite(tree / P["test_data"], {"annotations": anns})

    def caption(i, mu, q):
        k = max(1, min(8, round(rng.gauss(mu, 1.0))))
        tr = sorted(truth[i])
        out = []
        while len(out) < k:
            c = rng.choice(tr) if tr and rng.random() < q else rng.choice(classes)
            if c not in out:
                out.append(c)
            if len(out) >= len(classes):
                break
        return "có " + " và ".join(word[c] for c in out)

    b1 = [f"xm3600_{x}" for x in B1_NAMES]
    jwrite(tree / P["prereg_b1"], {"systems_queued_in_58_z": b1})
    for k, name in enumerate(b1):
        det = "detailed" in name
        jwrite(tree / f"data/results/xm3600/{name}.preds.json",
               {i: caption(i, (4.5 if det else 1.5) + 0.4 * (k % 3), 0.75 - 0.05 * k) for i in ids})
    reg = {"prereg_id": "synthetic_g2b", "model": {"hub_id": "synthetic/backbone", "revision": "r0",
                                                   "venv": {"packages": {"numpy": "x"}},
                                                   "checksum_manifest": {"sha256": "0" * 64}},
           "decode": {"max_new_tokens": {"short": 60, "detailed": 160},
                      "prompts": {"short": {"text_sha256": "1" * 64}, "detailed": {"text_sha256": "2" * 64}}},
           "design_constants": {"n_boot": {"value": 1000}, "n_random_subsets": {"value": 5}, "top_p": {"value": 0.9},
                                "top_k": {"value": 50}, "sampling_seed": {"value": 7},
                                "ci_lo_percentile": {"value": 2.5}, "ci_hi_percentile": {"value": 97.5},
                                "tp_floor": {"value": 1e-9},
                                "set_by_this_registration": {"bootstrap_seed": 0, "subset_seed": 0}},
           "datasets": {"xm600": {"n_images": n}},
           "runs": [{"run_id": r, "dataset": "xm600", "prompt_mode": r.split("-")[1],
                     "temperature": {"T0": 0, "T05": 0.5, "T08": 0.8}[r.split("-")[2]], "sequences_per_image": 1}
                    for r in LADDER],
           "families": {"xm600": {"LADDER": LADDER}},
           "golds": {"xm600": {"variants": {"refs1_randk": "", "refs_all": "", "oiv7_verified": ""},
                               "complete": "oiv7_verified"}},
           "frozen_files": {"instruments": [{"path": p, "sha256": "0" * 64} for p in G2B_FROZEN[:12]],
                            "data": [{"path": p, "sha256": "0" * 64} for p in G2B_FROZEN[12:]]}}
    reg_sha = jwrite(tree / P["prereg_b2"], reg)
    for k, r in enumerate(reg["runs"]):
        det = r["prompt_mode"] == "detailed"
        sampled = r["temperature"] != 0
        prov = {"prereg_id": reg["prereg_id"], "prereg_sha256": reg_sha, "backbone": "synthetic/backbone",
                "revision": "r0", "dataset": "xm600", "prompt_mode": r["prompt_mode"], "temperature": r["temperature"],
                "sequences_per_image": 1, "max_new_tokens": reg["decode"]["max_new_tokens"][r["prompt_mode"]],
                "top_p": 0.9 if sampled else None, "top_k": 50 if sampled else None, "seed": 7 if sampled else None,
                "packages": {"numpy": "x"}, "snapshot_SHA256SUMS": "0" * 64, "n_images": n,
                "prompt_text_sha256": reg["decode"]["prompts"][r["prompt_mode"]]["text_sha256"]}
        preds = {i: (caption(i, (5.0 if det else 1.8) + 0.5 * (k // 2), 0.7 - 0.04 * k)
                     if not (k == 5 and rng.random() < 0.05) else "a photo of things") for i in ids}
        f = tree / OUT_G2B / f"{r['run_id']}.preds.json"
        sha = jwrite(f, {**prov, "predictions": preds})
        Path(str(f) + ".sha256").write_text(f"{sha}  {f.name}\n", encoding="utf-8")
    write_anchors(tree, None, b1)
    (tree / "data/never_gold_x.json").write_text("{}\n", encoding="utf-8")
    (tree / "notes.txt").write_text("synthetic\n", encoding="utf-8")
    return {"n": n, "ids": len(ids), "b1": b1, "ladder": LADDER}


def write_anchors(tree: Path, an: dict | None, b1: list) -> None:
    """Anchor key files at the registered paths: zeros (pass 1) or the values a previous pass computed."""
    def c(b, *k):
        if an is None:
            return 0.0
        x = an[b]
        for kk in k:
            x = x[kk]
        return x["computed"]
    jwrite(tree / P["bracket"], {"sets": {
        "s75": {"slopes": {"registered": {"point": c("b1", "A1")}, "lower": {"point": c("b1", "A2")}}},
        "xm600": {"slopes": {"registered": {"point": c("b2", "A4", "registered")},
                             "lower": {"point": c("b2", "A4", "lower")}}}}})
    jwrite(tree / P["verdict"], {"matcher_v2_tone_normalised": {"n1_f1_vs_logM_slopes": {"refs_all": {
        "slope_F1_per_logM": c("b1", "A3")}}}})
    jwrite(tree / P["g2b"], {"datasets": {"xm600": {"descriptive": {"golds": {"refs_all": {
        "slope_F1_per_lnM": [c("b2", "A5"), [0.0, 0.0]]}}}}}})

    def a7(b, col, key):
        return 0.0 if an is None else an[b]["A7"]["rows"][f"{col}.{key}"]["computed"]
    fam_x = {col: {"slope_full": a7("b1", col, "slope_full"), "loo": {s: a7("b1", col, f"loo.{s}") for s in b1}}
             for col in ("1 ref", "5 refs", "label gold")}
    fam_g = {col: {k: a7("b2", col, k) for k in ("slope_full", "loo_min", "loo_max")} for col in ("1 ref", "label gold")}
    jwrite(tree / P["a1"], {"families": {"XM3600": fam_x, "G2-B xm600": fam_g}})


def hand_world(seed: int = 5, n: int = 30) -> dict:
    """30 images with sets (classes c0..c11, mapped c0..c6): references, OIV7 present/absent, one system's mentions;
    images with empty references, with only unmapped references and with no present class are included."""
    rng = random.Random(seed)
    classes = [f"c{k}" for k in range(12)]
    mapped = set(classes[:7])
    R, pos, ab, O = [], [], [], []
    for i in range(n):
        p = {c for c in sorted(mapped) if rng.random() < 0.3} if i % 5 else set()
        a = {c for c in sorted(mapped - p) if rng.random() < 0.4}
        r = set() if i % 7 == 3 else ({c for c in classes[7:] if rng.random() < 0.5} or {"c9"}) if i % 6 == 2 else \
            set(rng.sample(classes, rng.randint(1, 4)))
        o = set(rng.sample(classes, rng.randint(1, 6)))
        R.append(r), pos.append(p), ab.append(a), O.append(o)
    return {"R": R, "pos": pos, "ab": ab, "O": O, "mapped": mapped, "n": n}


def hand_cells(w: dict, support: list | None = None) -> dict:
    """F (in points) of the 24 cells by Fractions from the sets (PREREG 4.1 table)."""
    O, R, pos, ab, mapped = w["O"], w["R"], w["pos"], w["ab"], w["mapped"]
    n = w["n"]
    Oo = [o & mapped for o in O]
    Op = [o & p for o, p in zip(Oo, pos)]
    Ov = [o & (p | a) for o, p, a in zip(Oo, pos, ab)]
    Ro = [r & mapped for r in R]
    out = {}
    for v, p, r, om in itertools.product(("L", "Lo"), ("ref", "fed-err", "fed-drop"), ("ref", "fed"), ("img", "mic")):
        Ox = Oo if v == "Lo" else O
        if p == "ref":
            num, den = sum(len(Ox[i] & R[i]) for i in range(n)), sum(len(Ox[i]) for i in range(n))
        elif p == "fed-err":
            num, den = sum(len(Op[i]) for i in range(n)), sum(len(Ox[i]) for i in range(n))
        else:
            num, den = sum(len(Op[i]) for i in range(n)), sum(len(Ov[i]) for i in range(n))
        Pr = Fraction(num, den) if den else Fraction(0)
        Rx = Ro if v == "Lo" else R
        pairs = [(len(Ox[i] & Rx[i]), len(Rx[i])) if r == "ref" else (len(Op[i]), len(pos[i])) for i in range(n)]
        if om == "img":
            vals = [Fraction(a, b) for i, (a, b) in enumerate(pairs) if b and (support is None or support[i])]
            Rc = sum(vals, Fraction(0)) / len(vals) if vals else Fraction(0)
        else:
            sb = sum(b for _, b in pairs)
            Rc = Fraction(sum(a for a, _ in pairs), sb) if sb else Fraction(0)
        out[f"{v}_{p}_{r}_{om}"] = 100 * 2 * Pr * Rc / (Pr + Rc) if Pr + Rc else Fraction(0)
    return out


def additive_val(G, e: dict, base: float = 0.0, extra=None) -> dict:
    """A game on the 24 cells: base + sum of the switched players' effects (+ extra(switched set))."""
    import numpy as np
    val = {}
    for c in G.CELLS:
        sw = {"V"} if c[0] == "Lo" else set()
        sw |= {"Pg"} if c[1] in ("fed-err", "fed-drop") else set()
        sw |= {"Ph"} if c[1] == "fed-drop" else set()
        sw |= {"Rg"} if c[2] == "fed" else set()
        sw |= {"Omega"} if c[3] == "mic" else set()
        x = base + sum(e[j] for j in sw) + (extra(sw) if extra else 0.0)
        val[G.ckey(c)] = np.array([x], float)
    return val


# ------------------------------------------------------------------------------------------------ groups
def t1(G, tree):
    """New cell types by hand on the 30-image world (both backbones' routes), coincidences, common support."""
    import numpy as np
    load_vg(G, tree)
    w = hand_world()
    cols = G.counts_from_sets(w["O"], w["R"], w["mapped"], w["pos"], w["ab"])
    cols["rfed"] = cols["nOp"]
    n = w["n"]
    hand = hand_cells(w)
    cs = G.common_support(cols)
    # CC-610 J07: the hand support is computed from the sets, not from the code under test
    cs_hand = [bool(w["R"][i]) and bool(w["R"][i] & w["mapped"]) and bool(w["pos"][i]) for i in range(n)]
    hand_cs = hand_cells(w, cs_hand)
    check("T1 common support equals the hand support (non-empty gold under (L, ref), (Lo, ref) and fed)",
          [bool(x) for x in cs] == cs_hand)
    check("T1 hand world has empty, unmapped-only and no-present images",
          (cols["nR"] == 0).any() and ((cols["nR"] > 0) & (cols["nRo"] == 0)).any()
          and ((cols["nR"] > 0) & (cols["nRo"] > 0) & (cols["nG"] == 0)).any())
    for route, fn in (("first backbone", lambda s: G.s75_cells(cols, np.arange(n)[None], s)),
                      ("second backbone", lambda s: G.g2b_cells(cols, np.arange(n), np.ones((1, n)), s))):
        for label, sup, h in (("", None, hand), (" common support", cs, hand_cs)):
            def cmp(fn=fn, sup=sup, h=h):
                got = fn(sup)["F"]
                bad = [(k, float(got[k][0]), float(h[k])) for k in h if abs(float(got[k][0]) - float(h[k])) >
                       1e-12 * max(1.0, abs(float(h[k])))]
                return not bad, bad[:3]
            guarded(f"T1 24 cells equal hand values ({route}{label})", cmp)
        def coin(fn=fn):
            o = fn(None)
            d1 = float(np.max(np.abs(o["P"][("L", "fed-drop")] - o["P"][("Lo", "fed-drop")])))
            d2 = max(float(np.nanmax(np.abs(o["R"][("L", "fed", x)] - o["R"][("Lo", "fed", x)]))) for x in ("img", "mic"))
            return d1 <= 1e-12 and d2 <= 1e-12, (d1, d2)
        guarded(f"T1 coincidences (L, fed-drop) = (Lo, fed-drop) and recall at fed for both v ({route})", coin)


def t2(G, tree):
    import numpy as np
    want = [o for o in itertools.permutations(G.PLAYERS) if o.index("Pg") < o.index("Ph")]
    check("T2 60 admissible orders, P_g before P_h, none missing or repeated",
          len(G.ORDERS) == 60 and sorted(G.ORDERS) == sorted(want) and len(set(G.ORDERS)) == 60, len(G.ORDERS))
    e = {"V": 0.7, "Pg": -1.3, "Ph": 4.0, "Rg": 2.5, "Omega": 0.25}
    guarded("T2 (a) additive game: phi_j = own effect",
            lambda: all(abs(float(G.shapley(additive_val(G, e))[j][0]) - e[j]) <= 1e-12 for j in G.PLAYERS))
    I = 3.0
    val = additive_val(G, e, extra=lambda sw: I if {"V", "Ph"} <= sw else 0.0)

    def inter():
        phi = G.shapley(val)
        sp = G.ph_split(G.marginals(val))
        hv, hp = e["V"] + I * 20 / 60, e["Ph"] + I * 40 / 60
        ok = (abs(float(phi["V"][0]) - hv) <= 1e-12 and abs(float(phi["Ph"][0]) - hp) <= 1e-12
              and abs(float(sp["u_V"][0]) - (-I)) <= 1e-12 and abs(float(sp["V_first"][0]) - (e["Ph"] + I)) <= 1e-12
              and abs(float(sp["Ph_first"][0]) - e["Ph"]) <= 1e-12)
        return ok, (float(phi["V"][0]), float(phi["Ph"][0]), float(sp["u_V"][0]))
    guarded("T2 (b) V x P_h interaction: phi_V, phi_Ph and u_V equal hand values", inter)
    rng = np.random.default_rng(3)

    def eff():
        rv = {G.ckey(c): rng.normal(0, 10, 501) for c in G.CELLS}
        phi = G.shapley(rv)
        tot = sum(phi[j] for j in G.PLAYERS)
        return float(np.max(np.abs(tot - (rv[G.ckey(G.C1)] - rv[G.ckey(G.C0)])))) <= 1e-12
    guarded("T2 (c) efficiency: sum of phi = Delta in every draw row", eff)

    def zeros():
        n_sz = sum(G.structural_zero(o) for o in G.ORDERS)
        sp = G.ph_split(G.marginals(additive_val(G, e)))
        n_last = sum(o[-1] == "Ph" for o in G.ORDERS)
        coin = {k: x for k, x in additive_val(G, e).items()}
        for w_ in ("img", "mic"):  # a game with the registered coincidences: V cannot act after P_h and R_g
            coin[G.ckey(("Lo", "fed-drop", "fed", w_))] = coin[G.ckey(("L", "fed-drop", "fed", w_))]
        m = G.marginals(coin)
        z = [float(x[0]) for o, x in zip(G.ORDERS, m["V"]) if G.structural_zero(o)]
        return (n_sz == 15 and sp["n"] == [40, 20] and n_last == 24 and all(x == 0.0 for x in z)
                and G.order_dependence({j: [float(x[0]) for x in m[j]] for j in G.PLAYERS})["V"]["n_structural_zeros"]
                == 15), (n_sz, sp["n"], n_last)
    guarded("T2 (d) structural zeros 15 of 60; P_h split 40 and 20; P_h last 24", zeros)

    def od():
        g2 = additive_val(G, {"V": 0, "Pg": 2.0, "Ph": 0, "Rg": 0, "Omega": 0},
                          extra=lambda sw: -4.0 if {"Pg", "Rg"} <= sw else 0.0)
        m = G.marginals(g2)
        dep = G.order_dependence({j: [float(x[0]) for x in m[j]] for j in G.PLAYERS})
        m0 = G.marginals(additive_val(G, e))
        dep0 = G.order_dependence({j: [float(x[0]) for x in m0[j]] for j in G.PLAYERS})
        return dep["Pg"]["order_dependent"] and not any(x["order_dependent"] for x in dep0.values()), dep["Pg"]
    guarded("T2 (e) order-dependence flag on a game with both signs >= 1.0, not on an additive game", od)


def random_grid(G, S=6, B=200, seed=11):
    import numpy as np
    rng = np.random.default_rng(seed)
    x = np.log(rng.uniform(1.0, 4.5, (S, 1))) + rng.normal(0, 0.02, (S, B + 1))
    F = {G.ckey(c): rng.normal(20, 8, (S, B + 1)) for c in G.CELLS}
    return {"systems": [f"s{k}" for k in range(S)], "x": x, "F": F, "F_oneref": rng.normal(10, 5, (S, B + 1))}


def pct_ci(d):
    import numpy as np
    return [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))]


def t3(G, tree):
    import numpy as np
    gr = random_grid(G)

    def ident():
        an = G.analyse_backbone(gr, G.ols_ref, pct_ci, False, "s0")
        b = {k: G.ols_ref(gr["x"], f) for k, f in gr["F"].items()}
        w = G.ols_w(gr["x"])
        d1 = max(float(np.max(np.abs((w * f).sum(0) - b[k]))) for k, f in gr["F"].items())
        return an["identity_max_abs"] <= 1e-9 and d1 <= 1e-9, (an["identity_max_abs"], d1)
    guarded("T3 beta = sum_s w_s F_s and phi_j = sum_s w_s phi_j(s) in every cell and draw row", ident)


def t4(G, tree):
    names = ["a", "b", "c", "d", "e", "f"]
    import numpy as np

    def lev():
        M = dict(zip(names, [1.08, 1.5, 1.2, 4.29, 2.0, 1.1]))
        r = G.leverage(names, M)
        x = np.log(np.array([M[s] for s in names]))
        h = 1 / 6 + (x - x.mean()) ** 2 / ((x - x.mean()) ** 2).sum()
        ok = r["s_star"] == "d" and r["s_star_is_most_verbose"] and all(
            abs(r["system"][s]["h"] - h[k]) <= 1e-12 for k, s in enumerate(names))
        return ok, r["s_star"]
    guarded("T4 h_s, w_s and s* from x_s", lev)

    def ties():
        r1 = G.pick_sstar(np.array([-1.0, 1.0, 0.0, 0.0, 0.5, -0.5]))
        r2 = G.pick_sstar(np.array([1.0, 1.0, -1.0, -1.0, 0.0, 0.0]))
        return r1 == 1 and r2 == 0, (r1, r2)
    guarded("T4 tie rule: exact h tie -> larger x_s -> first system in order", ties)

    def mchk():
        a = {s: 2.0 for s in names}
        ok1 = G.m_check(a, {s: 2.0 + 1e-10 for s in names}, True)["pass"]
        ok2 = not G.m_check(a, {**a, "c": 2.0 + 1 / 600}, True)["pass"]
        ok3 = not G.m_check(a, a, False)["pass"]
        return ok1 and ok2 and ok3, (ok1, ok2, ok3)
    guarded("T4 M check: equal to 1e-9 passes; one changed caption (1/600) or other ids stop the backbone", mchk)


def t5(G, tree):
    import numpy as np
    gr = random_grid(G, seed=21)

    def loo():
        an = G.analyse_backbone(gr, G.ols_ref, pct_ci, False, "s2")
        bad = 0.0
        for i, s in enumerate(gr["systems"]):
            xm = np.delete(gr["x"], i, 0)
            for k, f in gr["F"].items():
                bad = max(bad, float(np.max(np.abs(an["beta_minus"][s][k] - G.ols_ref(xm, np.delete(f, i, 0))))))
            ref1 = G.ols_ref(xm, np.delete(gr["F"][G.ckey(G.C1)], i, 0)) - G.ols_ref(xm, np.delete(
                gr["F"][G.ckey(G.C0)], i, 0))
            bad = max(bad, float(np.max(np.abs(an["delta_minus"][s] - ref1))))
            bad = max(bad, abs(an["loo"][s]["one_ref"] - float(G.ols_ref(xm, np.delete(gr["F_oneref"], i, 0))[0])))
        return bad <= 1e-12, bad
    guarded("T5 beta_-s equals a direct OLS fit on the other five; Delta_-s* per draw row on the same row", loo)
    ok = {s: {"one_ref": -10.0, "c0": -2.0, "c1": 19.0} for s in "abcdef"}
    brk = {**ok, "d": {"one_ref": -10.0, "c0": 20.0, "c1": 19.0}}
    tie = {**ok, "e": {"one_ref": -2.0, "c0": -2.0, "c1": 19.0}}
    guarded("T5 J1: ordered world passes; one broken ordering detected and named; equality is not ordered",
            lambda: (G.j1(ok)["pass"] and G.j1(brk)["breaking_systems"] == ["d"] and G.j1(tie)["breaking_systems"]
                     == ["e"], (G.j1(brk), G.j1(tie))))

    def j2case(point, n_le0, B, lo_pos=True):
        d = np.full(B, 5.0)
        d[:n_le0] = -0.3 if not lo_pos else 0.0
        return G.j2(np.concatenate([[point], d]), pct_ci)

    def j2edges():
        r = {"0.99": j2case(0.99, 0, 1000)["pass"], "1.00": j2case(1.00, 0, 1000)["pass"]}
        r.update({f"count {k} of 1000": j2case(5.0, k, 1000, False)["mc_flag"] for k in (19, 20, 30, 31)})
        r["count 0 B=500"] = j2case(5.0, 0, 500)["mc_flag"]
        r["count 0 B=1000"] = j2case(5.0, 0, 1000)["mc_flag"]
        neg = np.concatenate([[5.0], np.where(np.arange(1000) < 100, -1.0, 5.0)])
        r["interval below 0"] = G.j2(neg, pct_ci)["pass"]
        want = {"0.99": False, "1.00": True, "count 19 of 1000": False, "count 20 of 1000": True,
                "count 30 of 1000": True, "count 31 of 1000": False, "count 0 B=500": False, "count 0 B=1000": False,
                "interval below 0": False}
        return r == want, r
    guarded("T5 J2 edges: 0.99/1.00, cut +/-5 and +/-6 (B=1000, cut 25), zero count, interval below 0", j2edges)


def draws_with(point: float, k: int, B: int, sign: float = 1.0):
    """B+1 values: the point, then B draws of which exactly k are on the far side of 0 (sign of the point)."""
    import numpy as np
    d = np.full(B, sign * abs(point) if point else 3.0)
    d[:k] = -sign * 0.5
    return np.concatenate([[point], d])


def phi_set(G, B, counts=None, pts=None, mpts=None, sign=1.0):
    pts = pts or {}
    mpts = mpts or {}
    counts = counts or {}
    phi, phim = {}, {}
    for t in G.GROUP_ORDER + ("Pg", "Ph"):
        p = pts.get(t, 3.0)
        phi[t] = draws_with(p, counts.get(t, 0), B, 1.0 if p >= 0 else -1.0)
        phim[t] = draws_with(mpts.get(t, p), 0, B, 1.0 if mpts.get(t, p) >= 0 else -1.0)
    return phi, phim


def t6(G, tree):
    import numpy as np

    def rd(B=500, mc=True, delta=10.0, delta_m=5.0, **kw):
        phi, phim = phi_set(G, B, **kw)
        return G.read_terms(phi, phim, delta, delta_m, pct_ci, mc)

    def oc(r, t):
        return r["terms"][t]["outcome"]
    cases = {}
    cases["baseline carries"] = (oc(rd(), "recall"), "carries")
    phi, phim = phi_set(G, 1000)
    phi["Pg"] = np.concatenate([[3.0], np.where(np.arange(1000) < 100, 0.0, 5.0)])
    cases["player interval touching 0"] = (oc(G.read_terms(phi, phim, 10, 5, pct_ci, False), "Pg"), "neither")
    cases["sign opposite to Delta -> against"] = (oc(rd(pts={"recall": -3.0}), "recall"), "against")
    cases["|phi| 0.99 -> below"] = (oc(rd(B=1000, mc=False, pts={"recall": 0.99}), "recall"), "below")
    cases["|phi| 1.00 -> carries"] = (oc(rd(B=1000, mc=False, pts={"recall": 1.0}), "recall"), "carries")
    cases["phi_-s* opposite sign -> neither"] = (oc(rd(mpts={"recall": -3.0}), "recall"), "neither")
    cases["|phi_-s*| 0.99 -> neither"] = (oc(rd(mpts={"recall": 0.99}), "recall"), "neither")
    cases["LEV0: no term carries"] = (oc(rd(delta_m=-1.0), "recall"), "neither")
    cases["LEV0 flag"] = (rd(delta_m=-1.0)["lev0"], True)
    big = {"scoring": 200, "vocab": 200, "pooling": 200}
    cases["Holm rank 4, count 25 of 1000 (p_holm 0.05)"] = (
        rd(B=1000, mc=False, counts={"recall": 25})["terms"]["recall"]["a"], True)
    cases["Holm rank 4, count 26 of 1000"] = (rd(B=1000, mc=False, counts={"recall": 26})["terms"]["recall"]["a"],
                                               False)
    cases["Holm rank 1, raw p 0.02 (count 5 of 500) fails"] = (
        rd(B=500, mc=False, counts={"recall": 5, **big})["terms"]["recall"]["a"], False)
    def grade(r):
        return "fail" if r["p_holm"] > 0.05 else "nd" if r["mc_flag"] else "carries" if r["a"] else "?"
    for k, want in ((0, "carries"), (1, "nd"), (2, "nd"), (3, "nd"), (4, "fail")):
        got = grade(rd(counts={"recall": k, **big})["terms"]["recall"])
        cases[f"J01 B=500 rank 1 count {k}"] = (got, want)
    for k, want in ((0, "carries"), (1, "nd"), (4, "nd")):
        got = grade(rd(counts={"recall": 0, "scoring": k, "vocab": 200, "pooling": 200})["terms"]["scoring"])
        cases[f"J01 B=500 rank 2 count {k}"] = (got, want)
    for order in (("recall", "scoring", "vocab", "pooling"), ("pooling", "vocab", "scoring", "recall")):
        cnt = dict(zip(order, (0, 0, 2, 2)))
        r = rd(counts=cnt)["terms"]
        cases[f"J01 tie 0,0,2,2 order {order[0]}"] = (
            tuple((r[t]["a"], r[t]["cut_draws"]) for t in order[2:]), ((False, 6.25), (False, 6.25)))
    cases["no flag at B=1000 (second backbone), rank 1 count 3"] = (
        rd(B=1000, mc=False, counts={"recall": 3, **big})["terms"]["recall"]["a"], True)
    cases["p two-sided = 2 min(share <= 0, share >= 0)"] = (G.p_two(draws_with(3.0, 10, 500)[1:]), 0.04)
    for k, (got, want) in cases.items():
        check(f"T6 {k}", got == want, f"got {got!r}, want {want!r}")


def bb_record(state="STANDS", A="GOLD", L="PASS", phi=None, delta=20.0, dm=5.0, verbose=True, j1=True, j2=True,
              terms=None):
    phi = phi or {"V": 0.5, "Pg": 2.0, "Ph": 12.0, "Rg": 5.0, "Omega": 0.5}
    terms = terms or {}
    t = {k: {"point": phi.get(k, 3.0) if k in phi else 3.0, "ci95": [1.0, 5.0], "outcome": terms.get(k, "neither")}
         for k in ("scoring", "recall", "vocab", "pooling", "Pg", "Ph")}
    return {"state": state, "A": A, "L": L, "J1": {"pass": j1, "breaking_systems": [] if j1 else ["sysA"]},
            "J2": {"pass": j2, "delta_minus_sstar": dm, "ci95": [1.0, 9.0]}, "reading": {"terms": t, "lev0": False},
            "branch": "T-C1-RG", "branch_cs": "T-C1-RG", "Delta": delta, "delta_minus_sstar": dm, "s_star": "sysA",
            "s_star_is_most_verbose": verbose, "tlev1": True, "phi_point": phi, "u_V": 0.2,
            "order_dependence": {}, "ph_last_share": 60.0, "D_C1_0": {"ratio": 0.9}, "nr": None}


def craft_grid(G, e: dict, B: int, seed: int, base: float = -5.0, sigma: float = 0.05):
    """Per-system F linear in x with slopes base + sum of switched effects (+ sigma noise per player and row):
    slopes, LOO slopes and phi are exact; one reference sits below the all-references cell."""
    import numpy as np
    rng = np.random.default_rng(seed)
    S = 6
    x = np.repeat(np.log(np.array([1.08, 1.4, 1.9, 2.5, 3.3, 4.29]))[:, None], B + 1, axis=1)
    z = {j: np.concatenate([[0.0], rng.normal(0, sigma, B)]) for j in G.PLAYERS}
    F = {}
    for c in G.CELLS:
        sw = {"V"} if c[0] == "Lo" else set()
        sw |= {"Pg"} if c[1] in ("fed-err", "fed-drop") else set()
        sw |= {"Ph"} if c[1] == "fed-drop" else set()
        sw |= {"Rg"} if c[2] == "fed" else set()
        sw |= {"Omega"} if c[3] == "mic" else set()
        beta = base + sum((e[j] + z[j] for j in sw), np.zeros(B + 1))  # CC-610 J05: c0 switches no player
        F[G.ckey(c)] = x * beta[None, :]
    return {"systems": [f"s{k}" for k in range(S)], "x": x, "F": F, "F_oneref": x * (base - 5.0)}


def world_verdict(G, e1: dict, e2: dict) -> tuple:
    rec = {}
    for b, e, B, mc, seed in (("b1", e1, 500, True, 1), ("b2", e2, 1000, False, 2)):
        gr = craft_grid(G, e, B, seed)
        an = G.analyse_backbone(gr, G.ols_ref, pct_ci, mc, "s5")
        rec[b] = G.backbone_record(b, an, an, {"s_star_is_most_verbose": True}, None, {"ratio": 0.9})
    pr = G.paper_reading(rec, rec)
    return pr["verdict"], {b: (rec[b]["A"], rec[b]["state"]) for b in rec}, pr


def t7(G, tree):
    O = ("carries", "against", "neither")
    bad = []
    for rg, sc, pg, ph, v, om in itertools.product(O, O, O, O, O, O):
        for lev0, nr in ((False, False), (True, False), (False, True)):
            rd = {"lev0": lev0, "terms": {"recall": {"outcome": rg}, "scoring": {"outcome": sc},
                                          "Pg": {"outcome": pg}, "Ph": {"outcome": ph}, "vocab": {"outcome": v},
                                          "pooling": {"outcome": om}}}
            got = G.attribution_state(rd, nr)
            if got != hand_A(rg, sc, pg, ph, v, om, lev0, nr):
                bad.append(((rg, sc, pg, ph, v, om, lev0, nr), got))
    check("T7 first-match list equals the hand rule on all 2187 combinations", not bad, bad[:3])
    rows_bad = []
    for (rg, sc, pg, ph, v, om, lev0, nr), want in HAND_A_ROWS:
        rd = {"lev0": lev0, "terms": {"recall": {"outcome": rg}, "scoring": {"outcome": sc}, "Pg": {"outcome": pg},
                                      "Ph": {"outcome": ph}, "vocab": {"outcome": v}, "pooling": {"outcome": om}}}
        if G.attribution_state(rd, nr) != want:
            rows_bad.append((rg, sc, pg, ph, v, om, lev0, nr, want))
    check("T7 explicit hand rows of the first-match list", not rows_bad, rows_bad)
    check("T7 state table (A_b, L_b) equals the hand table",
          all(G.state_of(a, l) == s for (a, l), s in HAND_STATE.items()),
          [(k, G.state_of(*k)) for k in HAND_STATE if G.state_of(*k) != HAND_STATE[k]])
    check("T7 verdict over the 16 pairs equals the hand table",
          all(G.verdict_of(a, b) == v for (a, b), v in HAND_VERDICT.items()),
          [(k, G.verdict_of(*k)) for k in HAND_VERDICT if G.verdict_of(*k) != HAND_VERDICT[k]])
    guarded("T7 a NOT_RUN record gives NO VERDICT", lambda: G.paper_reading(
        {b: {"state": "NR", "nr": None} for b in ("b1", "b2")}, None, not_run="CapExceeded: x")["verdict"] ==
        "NO VERDICT")
    # (h) one synthetic world per verdict, first backbone B = 500 (flag), second B = 1000 (no flag)
    gold = {"V": 0.2, "Pg": 0.3, "Ph": 10.0, "Rg": 5.0, "Omega": 0.2}
    rule = {"V": 0.2, "Pg": 0.2, "Ph": 10.0, "Rg": 0.2, "Omega": 0.2}
    unsplit = {"V": 0.1, "Pg": 0.6, "Ph": 0.6, "Rg": 0.1, "Omega": 0.1}
    for want, e1, e2 in (("GO", gold, gold), ("CONDITIONAL-ONE", gold, rule), ("CONDITIONAL-OPEN", unsplit, unsplit),
                         ("NO-GO", rule, rule)):
        guarded(f"T7 (h) synthetic world reaches {want}", lambda want=want, e1=e1, e2=e2: (
            world_verdict(G, e1, e2)[0] == want, world_verdict(G, e1, e2)[:2]))

    def fills_ok():
        out = {}
        for want, e1, e2 in (("GO", gold, gold), ("CONDITIONAL-ONE", gold, rule), ("CONDITIONAL-OPEN", unsplit, unsplit),
                             ("NO-GO", rule, rule)):
            fc = world_verdict(G, e1, e2)[2]["fill_checks"]
            out[want] = fc["abstract_head_ok"] and fc["highlight_1_ok"] and fc["report_highlights_ok"]
        return all(out.values()), out
    guarded("T7 every verdict's abstract head <= 17 words and highlight 1 <= 85 characters", fills_ok)
    # (i) J02, (j) J03, (k) N2 on records
    st = {"b1": bb_record(), "b2": bb_record()}

    def j02():
        a = G.verdict_sentences(st, "GO", None, None)
        b_ = G.verdict_sentences({"b1": bb_record(), "b2": bb_record(verbose=False)}, "GO", None, None)
        ok = ("the most verbose system" in a["VERDICT-LINE"] and "the highest-leverage system" in b_["VERDICT-LINE"]
              and "most verbose" not in b_["VERDICT-LINE"] + b_["ABSTRACT-HEAD"] + b_["SEC1"])
        return ok, (a["ABSTRACT-HEAD"], b_["ABSTRACT-HEAD"])
    guarded("T7 (i) s* not the most verbose prints 'the highest-leverage system' (J02)", j02)

    def j03():
        part = G.verdict_sentences(st, "GO", None, None)
        whole = G.verdict_sentences({b: bb_record(phi={"V": 0.5, "Pg": 9.0, "Ph": 1.0, "Rg": 12.0, "Omega": 0.5})
                                     for b in ("b1", "b2")}, "GO", None, None)
        one = G.verdict_sentences({"b1": bb_record(), "b2": bb_record(state="FALLS", A="RULE", terms={})},
                                  "CONDITIONAL-ONE", None, None)
        ok = (all(part[k] == v for k, v in PART_OF_GO.items()) and all(whole[k] == v for k, v in PLAIN_GO.items())
              and all(one[k] == v for k, v in PART_OF_ONE.items())
              and "carries part of the label step" in part["VERDICT-LINE"] and len(part["SHARES"]) == 2)
        return ok, {k: part[k] for k in PART_OF_GO}
    guarded("T7 (j) Pg + Rg < Delta on a STANDS backbone prints the 'part of' forms verbatim; else 7.8 forms; "
            "shares clause per non-NR backbone (J03)", j03)

    def n2():
        nr = {"state": "NR", "A": "NR", "nr": {"id": "A3", "cell": "all-references cell", "value": "1", "key_value": "2"},
              "s_star_is_most_verbose": True}
        a = G.verdict_sentences({"b1": bb_record(state="OPEN", A="UNSPLIT"), "b2": nr}, "CONDITIONAL-OPEN", None, None)
        b_ = G.verdict_sentences({"b1": bb_record(state="OPEN", A="UNSPLIT"), "b2": bb_record(state="OPEN", A="NONE")},
                                 "CONDITIONAL-OPEN", None, None)
        return (a["HIGHLIGHT-1"].endswith("(one backbone)") and b_["HIGHLIGHT-1"].endswith("(two backbones)")
                and len(a["HIGHLIGHT-1"]) <= 85), (a["HIGHLIGHT-1"], b_["HIGHLIGHT-1"])
    guarded("T7 (k) OPEN with NR prints '(one backbone)' (N2)", n2)


T8_CHILD = r'''
import json, subprocess, sys
tree = sys.argv[1]
sys.path.insert(0, tree + "/scripts/a_gonogo")
import gonogo as G
sys.path.insert(0, tree + "/scripts/g2b")
import score_g2b as g
G.bracket.g = g
G.set_hash_only()
G._H["closure"] = frozenset({"scripts/object_prf.py", "scripts/person_uncap.py"})
R = G.ROOT
res = {}
def attempt(name, fn):
    try:
        fn()
        res[name] = "allowed"
    except PermissionError as e:
        res[name] = "refused"
    except SystemExit:
        res[name] = "allowed"
    except Exception as e:
        res[name] = "allowed (%s)" % type(e).__name__
def rd(p, m="r"):
    with open(p, m) as f:
        return f.read()
G.activate("P1")
attempt("a never-list path on no list", lambda: rd(R / "data/never_gold_x.json"))
attempt("b hash-only path, plain open", lambda: rd(R / G.LABELS, "rb"))
attempt("b hash-only paths through bracket.check_pins", lambda: G.bracket.check_pins())
attempt("c parse-list path from any frame (P1)", lambda: rd(R / G.SUBSET))
attempt("c AMENDMENT_01 lexicon from any frame (P1)", lambda: rd(R / "data/coco_probe/coco80_vi.json", "rb"))
attempt("x write to an AMENDMENT_01 lexicon", lambda: rd(R / "data/coco_probe/chair_synonyms.txt", "a"))
attempt("d closure file by open()", lambda: rd(R / "scripts/person_uncap.py"))
attempt("d closure file imported", lambda: __import__("object_prf"))
attempt("e Popen git status", lambda: subprocess.run(["git", "-C", str(R), "status"], capture_output=True))
attempt("e Popen ls", lambda: subprocess.run(["ls"], capture_output=True))
attempt("e git show HEAD:<hash-only> from score_g2b.check_pins",
        lambda: g.check_pins({"frozen_files": {"instruments": [{"path": G.LABELS, "sha256": "0"}], "data": []}}))
attempt("f path on no list", lambda: rd(R / "notes.txt"))
attempt("g P1 test_data.json", lambda: rd(R / G.TEST_DATA))
attempt("g P1 oiv7_labels.json", lambda: rd(R / G.LABELS))
attempt("x write to a read-only parse entry", lambda: rd(R / G.SUBSET, "a"))
G.set_phase("P3")
attempt("g P3 test_data.json", lambda: rd(R / G.TEST_DATA))
attempt("g P3 oiv7_labels.json", lambda: rd(R / G.LABELS))
G.set_phase(None)
print("T8JSON " + json.dumps(res))
'''
T8_WANT = {"a never-list path on no list": "refused", "b hash-only path, plain open": "refused",
           "b hash-only paths through bracket.check_pins": "allowed", "c parse-list path from any frame (P1)": "allowed",
           "c AMENDMENT_01 lexicon from any frame (P1)": "allowed", "x write to an AMENDMENT_01 lexicon": "refused",
           "d closure file by open()": "refused", "d closure file imported": "allowed", "e Popen git status": "refused",
           "e Popen ls": "refused", "e git show HEAD:<hash-only> from score_g2b.check_pins": "allowed",
           "f path on no list": "refused", "g P1 test_data.json": "refused", "g P1 oiv7_labels.json": "refused",
           "x write to a read-only parse entry": "refused", "g P3 test_data.json": "allowed",
           "g P3 oiv7_labels.json": "allowed"}


def t8(G, tree, code_root):
    if not (tree / P["prereg_b2"]).exists():
        make_world(tree, 40, 9, code_root)
    p = subprocess.run([sys.executable, "-I", "-B", "-c", T8_CHILD, str(tree)], capture_output=True, text=True,
                       timeout=600)
    line = next((x for x in p.stdout.splitlines() if x.startswith("T8JSON ")), None)
    if line is None:
        check("T8 hook child ran", False, p.stderr[-400:])
        return
    res = json.loads(line[7:])
    for k, want in T8_WANT.items():
        got = res.get(k, "missing")
        check(f"T8 {k}: {want}", got == want or (want == "allowed" and got.startswith("allowed")), got)


def t10(G, tree):
    rows = {
        "pass at 0.004": G.anchor_row(1.004, 1.0, G.TOL_A)["pass"],
        "fail at 0.006": G.anchor_row(1.006, 1.0, G.TOL_A)["pass"],
        "A7 pass at 0.009": G.anchor_row(1.009, 1.0, G.TOL_A7)["pass"],
        "A7 fail at 0.011": G.anchor_row(1.011, 1.0, G.TOL_A7)["pass"],
        "missing key dropped": G.anchor_row(1.0, None, G.TOL_A).get("dropped")}
    want = {"pass at 0.004": True, "fail at 0.006": False, "A7 pass at 0.009": True, "A7 fail at 0.011": False,
            "missing key dropped": True}
    for k in want:
        check(f"T10 anchor tolerance: {k}", rows[k] == want[k], rows[k])
    ok, aid = G.anchors_pass({"A1": {"pass": True}, "A2": {"pass": False}, "A3": {"pass": True},
                              "A7": {"pass": True}})
    check("T10 a failed anchor is named (first failing id)", not ok and aid == "A2", aid)


def t12(G, tree):
    import numpy as np
    cap = "có chó và mèo trên bàn gỗ dài"
    check("T12 custody check finds a caption written into an output", G.custody_check({"x": {"y": cap}}, [cap]))
    check("T12 custody check finds per-image data", G.custody_check({"x": list(range(600))}, []))
    check("T12 custody check passes counts, slopes and sentences", not G.custody_check(
        {"slope": 1.0, "ci95": [0.1, 2.0], "s": "A fixed sentence.", "n": 600}, [cap]))
    d = Path(tempfile.mkdtemp())
    try:
        G.write_once(d, "x.json", b"{}\n", [])
        try:
            G.write_once(d, "x.json", b"{}\n", [])
            second = "written"
        except G.Stop:
            second = "refused"
        check("T12 a second write to an existing output is refused", second == "refused", second)
        side = (d / "x.json.sha256").read_text().split()[0]
        check("T12 the sidecar holds the output's sha256", side == hashlib.sha256(b"{}\n").hexdigest())
    finally:
        shutil.rmtree(d)
    # CC-610 J02: a check_pins refusal is parsed into its paths; pinned code that differs stops the whole invocation
    msg = "refused: inputs differ from their recorded sha256: ['data/xm3600/oiv7_labels.json', 'scripts/object_prf.py']"
    guarded("T12 a check_pins refusal is parsed into its path list (G-CENSUS)", lambda: (
        G.refused_paths(SystemExit(msg)) == ["data/xm3600/oiv7_labels.json", "scripts/object_prf.py"],
        G.refused_paths(SystemExit(msg))))

    def code_stop():
        saved = G.bracket.check_pins

        def refuse():
            raise SystemExit(msg)
        G.bracket.check_pins = refuse
        try:
            G.census_p1({"nr": {}, "log_lines": []}, False)
            return False, "no stop"
        except G.Stop as e:
            return "never executes" in str(e), str(e)[:200]
        finally:
            G.bracket.check_pins = saved
    guarded("T12 pinned code that differs from bracket.PINS stops the invocation before any load (G-CENSUS)",
            code_stop)
    # CC-610 J03: executed-closure blob drift (the package's own files excluded)
    pins = {"scripts/n_f1/bracket.py": "a" * 40, "rescap/__init__.py": "b" * 40, "scripts/a_gonogo/g1_pins.py": "c" * 40}
    same = {"scripts/n_f1/bracket.py": "a" * 40, "rescap/__init__.py": "b" * 40, "scripts/a_gonogo/g1_pins.py": "d" * 40}
    drift = {**same, "rescap/__init__.py": "e" * 40}
    guarded("T12 closure drift: equal blobs pass, a changed or missing closure file is named, own package excluded",
            lambda: (G.closure_drift(same, pins) == [] and G.closure_drift(drift, pins) == ["rescap/__init__.py"]
                     and G.closure_drift({}, {"rescap/vi/__init__.py": "f" * 40}) == ["rescap/vi/__init__.py"],
                     (G.closure_drift(drift, pins), G.closure_drift({}, pins))))
    del np


def run_pass(tree: Path, rec: Path, simulate: str | None = None) -> dict:
    out = tree / P["out"]
    if out.exists():
        shutil.rmtree(out)
    cmd = [sys.executable, "-I", "-B", str(tree / "scripts/a_gonogo/gonogo.py"), "selftest", "--record", str(rec)]
    if simulate:
        cmd += ["--simulate", simulate]
    env = {**os.environ, "OMP_NUM_THREADS": "2", "OPENBLAS_NUM_THREADS": "2", "MKL_NUM_THREADS": "2"}
    env.pop("RESCAP_RAW_TONE", None)
    t0 = time.monotonic()
    p = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=5400)
    r = json.loads(rec.read_text()) if rec.exists() else {"error": f"no record; rc {p.returncode}: {p.stderr[-600:]}"}
    r["_wall_outer"] = time.monotonic() - t0
    r["_stdout_tail"] = p.stdout[-600:]
    return r


def jload(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def pipeline_group(G, tree, code_root, n, rec_dir: Path) -> dict:
    """T9 (closure, opened files), T4 (RANKS order), T10 (anchors through the pipeline), T11 (registered paths),
    T12 (NOT_RUN on cap and error), T13 (interpreter): five selftest passes of gonogo.py in the synthetic tree."""
    info = make_world(tree, n, 1, code_root)
    out = tree / P["out"]
    r1 = run_pass(tree, rec_dir / "pass1.json")
    check("T10 pass 1 (zero keys): both anchors fail -> NO VERDICT",
          r1.get("result") and r1["result"]["verdict"] == "NO VERDICT"
          and set(r1["result"]["states"].values()) == {"NR"}, r1.get("error") or r1.get("result"))
    if not (out / "C1_ANCHORS.json").exists():
        check("T10 pass 1 wrote C1_ANCHORS.json", False, r1.get("error"))
        return {"world": info}
    an = jload(out / "C1_ANCHORS.json")["anchor"]
    write_anchors(tree, an, info["b1"])
    r2 = run_pass(tree, rec_dir / "T9_record.json")
    res = r2.get("result") or {}
    check("T9 pass 2 ends without error", r2.get("error") is None, r2.get("error"))
    check("T9 every opened path is on a registered list", not r2.get("violations"),
          sorted({(v["path"].split("/scripts/")[-1].split("/data/")[-1], v["refusal"]) for v in
                  r2.get("violations", [])})[:6])
    clo = r2.get("executed_closure") or {}
    check("T9 executed closure recorded (bracket, score_g2b, the v3 module, this package)",
          all(any(k.endswith(x) for k in clo) for x in ("n_f1/bracket.py", "g2b/score_g2b.py",
                                                         "evaluate_xm3600_predictions_v3.py", "a_gonogo/gonogo.py")),
          list(clo)[:5])
    check("T4 RANKS.json written before the first open of a reference or status file",
          r2.get("ranks_before_references") is True, (r2.get("ranks_written_event"), r2.get("first_reference_open_event")))
    mc = res.get("mcheck") or {}
    check("T4 M from the matcher equals the registered context M (both backbones)",
          mc and all(x["pass"] for x in mc.values()), mc)
    coin = res.get("coincidences") or {}
    for b in ("b1", "b2"):
        c = coin.get(b) or {}
        nums = {k: x for k, x in c.items() if isinstance(x, (int, float))}
        check(f"T11 {b}: grid c0, c1, lower and one reference equal the registered routes (points and rows), "
              "bracket points and per-system F, coincidences, identity", nums and all(x <= 1e-9 for x in nums.values())
              and all(all(v.values()) for v in (c.get("count_checks") or {"x": {"y": False}}).values()), nums)
    check("T13 interpreter: -I -B, user site appended last, versions recorded",
          r2.get("flags_isolated") and r2.get("flags_dont_write_bytecode") and r2.get("sys_path_last") ==
          r2.get("user_site_appended") and r2.get("python") and r2.get("numpy"),
          {k: r2.get(k) for k in ("python", "numpy", "flags_isolated", "sys_path_last")})
    files = sorted(p.name for p in out.iterdir()) if out.exists() else []
    want = sorted([f for n_ in ("RANKS.json", "C1_ANCHORS.json", "C1_CELLS.json", "C1_ATTRIB.json",
                                "GONOGO_RESULT.json", "README_DEPOSIT.md") for f in (n_, n_ + ".sha256")])
    check("T12 pass 2 wrote the six outputs with sidecars", files == want, files)
    if (out / "GONOGO_RESULT.json").exists():
        gr = jload(out / "GONOGO_RESULT.json")
        side_ok = all((out / f"{n_}.sha256").read_text().split()[0] == sha_file(out / n_) for n_ in want
                      if not n_.endswith(".sha256"))
        check("T12 every sidecar matches its output", side_ok)
        check("T7 pass 2 sentences meet their caps", all(gr["fill_checks"][k] for k in
                                                         ("abstract_head_ok", "highlight_1_ok", "report_highlights_ok")),
              gr["fill_checks"])
        check("T13 versions recorded in GONOGO_RESULT.json", gr.get("python") and gr.get("numpy"))
        check("T9 pass 2 verdict is one of the registered verdicts", gr["verdict"] in
              ("GO", "CONDITIONAL-ONE", "CONDITIONAL-OPEN", "NO-GO", "NO VERDICT"), gr["verdict"])
    # T10 through the pipeline: A1 off by 0.006, one A7 key missing
    an2 = json.loads(json.dumps(an))
    an2["b1"]["A1"]["computed"] += 0.006
    write_anchors(tree, an2, info["b1"])
    a1 = jload(tree / P["a1"])
    del a1["families"]["G2-B xm600"]["label gold"]["loo_max"]
    jwrite(tree / P["a1"], a1)
    r3 = run_pass(tree, rec_dir / "pass3.json")
    st = (r3.get("result") or {}).get("states") or {}
    check("T10 A1 off by 0.006: first backbone NR, second backbone runs", st.get("b1") == "NR" and st.get("b2") != "NR",
          st or r3.get("error"))
    if (out / "C1_ANCHORS.json").exists():
        ca = jload(out / "C1_ANCHORS.json")
        check("T10 a missing A7 key is dropped and printed",
              "families.G2-B xm600.label gold.loo_max" in ca["backbone"]["b2"]["A7_dropped_keys"],
              ca["backbone"]["b2"]["A7_dropped_keys"])
        check("T10 the NR backbone names anchor A1", (ca["backbone"]["b1"]["nr"] or {}).get("id") == "A1",
              ca["backbone"]["b1"]["nr"])
    for sim in ("cap", "error"):
        r = run_pass(tree, rec_dir / f"pass_{sim}.json", sim)
        files = sorted(p.name for p in out.iterdir()) if out.exists() else []
        nr = jload(out / "NOT_RUN.json") if (out / "NOT_RUN.json").exists() else {}
        check(f"T12 simulated {sim}: only NOT_RUN.json (+ sidecar) remains, NO VERDICT",
              files == ["NOT_RUN.json", "NOT_RUN.json.sha256"] and nr.get("verdict") == "NO VERDICT"
              and nr.get("removed_partial_outputs"), (files, nr.get("reason"), r.get("error")))
    return {"world": info, "pass2_wall_s": r2.get("wall_s"), "pass2_cpu_s": r2.get("cpu_s"),
            "pass2_record": str(rec_dir / "T9_record.json")}


# ------------------------------------------------------------------------------------------------ runner
GROUPS = ("T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8", "T10", "T12", "P")


def run_groups(tree: Path, groups, n: int, rec_dir: Path) -> dict:
    G = import_gonogo(tree)
    extra = {}
    fns = {"T1": lambda: t1(G, tree), "T2": lambda: t2(G, tree), "T3": lambda: t3(G, tree),
           "T4": lambda: t4(G, tree), "T5": lambda: t5(G, tree), "T6": lambda: t6(G, tree),
           "T7": lambda: t7(G, tree), "T8": lambda: t8(G, tree, tree), "T10": lambda: t10(G, tree),
           "T12": lambda: t12(G, tree), "P": lambda: extra.update(pipeline_group(G, tree, tree, n, rec_dir))}
    for grp in groups:
        before = len(CHECKS)
        try:
            fns[grp]()
        except Exception as e:  # noqa: BLE001
            CHECKS.append({"name": f"GROUP {grp}", "ok": False, "detail": f"CRASH {type(e).__name__}: {e}",
                           "crash": True})
            print(f"CRASH in group {grp}: {type(e).__name__}: {e}", flush=True)
        for c in CHECKS[before:]:
            c.setdefault("group", grp)
    return extra


def mutant_child(mid: str) -> int:
    spec = next((m for m in MUTANTS if m[0] == mid), None)
    if spec is None:
        print(f"BAD_TARGET {mid}: unknown mutant")
        return 3
    with tempfile.TemporaryDirectory(prefix=f"agonogo_{mid}_") as td:
        tree = build_tree(Path(td).resolve() / "tree", spec)
        rec_dir = Path(td) / "rec"
        rec_dir.mkdir()
        run_groups(tree, [spec[3]], 120, rec_dir)
    killed = [c for c in CHECKS if c.get("group") == spec[3] and not c["ok"] and not c.get("crash")]
    crash = [c for c in CHECKS if c.get("crash")]
    if killed:
        print(f"KILLED {mid} by: {killed[0]['name']} | {killed[0]['detail'][:200]}")
    else:
        print(f"CRASH {mid}: {crash[0]['detail'][:300]}" if crash else f"SURVIVED {mid}")
    return 0


def main() -> int:
    if MUTANT_ID:
        return mutant_child(MUTANT_ID)
    if len(sys.argv) > 1 and sys.argv[1] == "--world":
        a = dict(zip(sys.argv[1::2], sys.argv[2::2]))
        d = Path(a["--world"])
        d.mkdir(parents=True, exist_ok=True)
        info = make_world(d, int(a.get("--n", "30")), 1, Path(a["--code-root"]))
        print(json.dumps({"world": str(d), **{k: (v if not isinstance(v, list) else len(v)) for k, v in info.items()}}))
        return 0
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    rec = Path(sys.argv[1]).resolve()
    t0, c0 = time.monotonic(), time.process_time()
    import numpy
    with tempfile.TemporaryDirectory(prefix="agonogo_selftest_") as td:
        tree = build_tree(Path(td).resolve() / "tree", None)
        rec_dir = rec.parent
        extra = run_groups(tree, GROUPS, 600, rec_dir)
    n_fail = sum(not c["ok"] for c in CHECKS)
    t9_only = all(c["name"] == "T9 every opened path is on a registered list" for c in CHECKS if not c["ok"])
    print(f"unmutated source: {'PASS' if not n_fail else 'FAIL'} ({len(CHECKS) - n_fail} of {len(CHECKS)} checks)")
    mutants = []
    if not n_fail or t9_only:
        if n_fail:
            print("only the T9 list-membership check failed: the mutants run, the record still fails (G1 stops)")
        for m in MUTANTS:
            p = subprocess.run([sys.executable, "-I", "-B", str(Path(__file__)), "--mutant", m[0]], capture_output=True,
                               text=True, timeout=5400)
            last = (p.stdout.strip().splitlines() or [f"CRASH {m[0]}: no output; {p.stderr[-300:]}"])[-1]
            print(last, flush=True)
            mutants.append({"id": m[0], "group": m[3], "line": last, "killed": last.startswith(f"KILLED {m[0]} ")})
        print(f"mutants killed: {sum(m['killed'] for m in mutants)} of {len(MUTANTS)}")
    record = {"schema": "vsps.a_gonogo.selftest.v1", "registration": "2026-12-03_a_gonogo",
              "python": sys.version.split()[0], "numpy": numpy.__version__, "flags_isolated": bool(sys.flags.isolated),
              "gonogo_sha256": sha_file(HERE / "gonogo.py"), "g1_pins_sha256": sha_file(HERE / "g1_pins.py"),
              "test_sha256": sha_file(Path(__file__)), "checks": CHECKS, "n_checks": len(CHECKS), "n_fail": n_fail,
              "mutants": mutants, "n_mutants": len(MUTANTS), "mutants_killed": sum(m["killed"] for m in mutants),
              "synthetic_sizes": {"images": 600, "systems_per_backbone": 6, "B_first": 500, "B_second": 1000,
                                  "hand_world_images": 30},
              "suite_wall_s": time.monotonic() - t0, "suite_cpu_s_parent": time.process_time() - c0, **extra}
    rec.write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    print(f"record {rec} sha256 {sha_file(rec)}")
    return 0 if not n_fail and record["mutants_killed"] == len(MUTANTS) else 1


if __name__ == "__main__":
    sys.exit(main())
