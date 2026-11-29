"""Own mutants of the RELATION package: each one edit (old string must occur exactly once), the test suite must fail.

    HF_HUB_OFFLINE=1 python3 -I -B mutants.py [TMPDIR]     -> mutants.json; exit 0 only if every mutant is killed
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
M = [
    ("R01 many-to-one false kept", "relation/prep.py", 'out["vi_kept"] = mapped and not (fam in MANY_TO_ONE and out["label"] == 0)',
     'out["vi_kept"] = mapped'),
    ("R02 owner ids not dropped", "relation/prep.py", "            if img in dropped:\n", "            if False:\n"),
    ("R03 same-class pairs kept", "relation/prep.py", ' or m.group(1) == m.group(2):', ':'),
    ("R04 contradiction graph left->left", "relation/prep.py", 'CONTRA_EN = {"left": "right of"', 'CONTRA_EN = {"left": "left of"'),
    ("R05 vi template changed", "relation/prep.py", "Chỉ trả lời 'có' hoặc 'không'.\"", "Trả lời có hoặc không.\""),
    ("R06 halves unseeded", "relation/prep.py", "    random.Random(seed).shuffle(ids)\n    return {i: int(k >= len(ids) // 2)",
     "    return {i: int(k >= len(ids) // 2)"),
    ("R07 missing image tolerated", "relation/prep.py", "    if bad:\n        raise SystemExit(f\"FAULT {len(bad)} image(s)", "    if False:\n        raise SystemExit(f\"FAULT {len(bad)} image(s)"),
    ("R08 multi box accepted", "relation/gpu.py", 'reason = "empty" if not out else "single" if len(out) == 1 else "multi"',
     'reason = "empty" if not out else "single"'),
    ("R09 no rescale", "relation/gpu.py", "x1, y1, x2, y2 = b[0] * w / w_res, b[1] * h / h_res, b[2] * w / w_res, b[3] * h / h_res",
     "x1, y1, x2, y2 = b[0], b[1], b[2], b[3]"),
    ("R10 outside accepted", "relation/gpu.py", "if x2 <= x1 or y2 <= y1 or x1 < -1 or y1 < -1 or x2 > w + 1 or y2 > h + 1:", "if False:"),
    ("R11 cap ignored", "relation/gpu.py", "if (clock() - t0) / 3600 > cap_h:", "if False:"),
    ("R12 STOP resumable", "relation/gpu.py", '    if (out / STOP).exists():\n        raise SystemExit(f"REFUSED', '    if False:\n        raise SystemExit(f"REFUSED'),
    ("R13 smoke rule off", "relation/gpu.py", "if len(rows) == SMOKE_N and not smoke_ok(rows)[\"ok\"]:", "if False:"),
    ("R14 non-finite kept", "relation/gpu.py", 'if not math.isfinite(rec["p_yes"]):', "if False:"),
    ("R15 partial job read", "relation/gpu.py", 'if not (out / "DONE.json").exists() or (out / STOP).exists():\n        return None', 'if False:\n        return None'),
    ("R16 yes/no prefix check off", "relation/gpu.py", "and all(d and WORDS[lang][1].startswith(d) for d in dec(no)))", ")"),
    ("R44 convention guard off", "relation/gpu.py", "(out[\"median_iou_absolute\"] or 0) + 0.2 < out[\"median_iou_relative\"])", "False)"),
    ("R45 zero cap becomes the default", "relation/gpu.py", 'cap = a.cap_h if a.cap_h is not None else FAMILIES[a.family]["cap_h"]', 'cap = a.cap_h or FAMILIES[a.family]["cap_h"]'),
    ("R46 class-set check off", "relation/prep.py", 'if names != set(ent) or len(names) != 80:', 'if False:'),
    ("R47 fallback pool may GO", "relation/decide.py", 'if res.get("pool") == "test":', 'if False:'),
    ("R48 grounding loads twice", "relation/gpu.py", '        fn = load_ground(a.snapshot)\n', '        fn = load_ground(a.snapshot)\n        load_ground(a.snapshot)\n'),
    ("R17 transformers pin internvl3", "relation/gpu.py", '"internvl3": {"pin": "internvl3_8b", "transformers": "4.57.6"', '"internvl3": {"pin": "internvl3_8b", "transformers": "4.51.3"'),
    ("R18 snapshot revision unchecked", "relation/gpu.py", 'if Path(snapshot).name != pin["revision"]:', "if False:"),
    ("R19 margin 0", "relation/geo.py", "\nK = 0.25\n", "\nK = 0.0\n"),
    ("R20 on gets REJECTED", "relation/geo.py", 'if d < -K and fam != "on":', "if d < -K:"),
    ("R21 gold for-all -> exists", "relation/geo.py", 'C" if all(o == "C" for o in outs) else "U"', 'C" if "C" in outs else "U"'),
    ("R22 own multi box decides", "relation/geo.py", 'if ps["reason"] != "single" or po["reason"] != "single":\n        return "U"', 'if not ps["boxes"] or not po["boxes"]:\n        return "U"'),
    ("R23 g_eff threshold 0.3", "relation/geo.py", "        if iou(o, g) < 0.5:", "        if iou(o, g) < 0.3:"),
    ("R24 predicted acc formula", "relation/geo.py", "return both * acc_gold + (1 - both) * 0.5", "return both * acc_gold"),
    ("R25 target ignored", "relation/stats.py", "ok = (acc >= target - 1e-12) & (dec >= MIN_DEC)", "ok = dec >= MIN_DEC"),
    ("R26 min decided ignored", "relation/stats.py", "ok = (acc >= target - 1e-12) & (dec >= MIN_DEC)", "ok = acc >= target - 1e-12"),
    ("R27 read on selection half", "relation/stats.py", "rd = np.einsum(\"rn,rn->r\", wr, Dr[np.maximum(idx, 0)])", "rd = np.einsum(\"rn,rn->r\", ws, Ds[np.maximum(idx, 0)])"),
    ("R28 oof leaks test fold", "relation/stats.py", "tr, te = fold != f, fold == f", "tr, te = fold == fold, fold == f"),
    ("R29 bootstrap unseeded", "relation/stats.py", "    rng = np.random.default_rng(seed)\n    for start", "    rng = np.random.default_rng()\n    for start"),
    ("R30 tercile min bin off", "relation/stats.py", "if nb < MIN_BIN or nt < MIN_BIN or eb[0] == 0:", "if eb[0] == 0:"),
    ("R31 noise prediction not required", "relation/stats.py", '    if not nf.exists() or (run / "noise_prediction.json.sha256").read_text().split()[0] != sha_file(nf):\n        raise',
     '    if False:\n        raise'),
    ("R32 auroc ties", "relation/stats.py", "ranks[order[i:j + 1]] = (i + j) / 2 + 1", "ranks[order[i:j + 1]] = i + 1"),
    ("R33 G1 threshold 0.03", "relation/decide.py", 'if not (r["H"] >= 0.05 and lo is not None and lo > 0):', 'if not (r["H"] >= 0.03 and lo is not None and lo > 0):'),
    ("R34 G2 off", "relation/decide.py", 'if not r["DR85"]["W1"] < 0.85:', "if False:"),
    ("R35 G5 off", "relation/decide.py", 'if not (r["H_geo"] >= 0.03 and lo is not None and lo > 0):', "if False:"),
    ("R36 G6 margin 3", "relation/decide.py", "a_f < a_w - 0.01", "a_f < a_w - 0.03"),
    ("R37 d1 off", "relation/decide.py", 'elif t["ratio"] <= 0.4:', "elif False:"),
    ("R38 d3 off", "relation/decide.py", 'elif tg["ratio"] > 0.8:', "elif False:"),
    ("R39 d2 margin 0.1", "relation/decide.py", "elif abs(d2) > 0.05:", "elif abs(d2) > 0.10:"),
    ("R40 G3 off", "relation/decide.py", 'inconc.append(f"G3 fails ({lang})")', "pass"),
    ("R41 G4 counts the stronger", "relation/decide.py", "others = [f for f in V if f != s]", "others = list(V)"),
    ("R42 undefined ratio passes", "relation/decide.py", 'inconc.append(f"d1 ratio UNDEFINED ({lang})")', "pass"),
    ("R49 GO without InternVL3", "relation/decide.py",
     'inconc.append("InternVL3-8B NOT RUN: no GO without all three verifiers (CC-545 B01)")', "pass"),
    ("R43 NOISE-CAL margin 0.05", "relation/decide.py", "-0.03 <= v[\"ci95\"][0] and v[\"ci95\"][1] <= 0.03", "-0.05 <= v[\"ci95\"][0] and v[\"ci95\"][1] <= 0.05"),
]


def main() -> int:
    base = Path(sys.argv[1] if len(sys.argv) > 1 else tempfile.gettempdir())
    env = dict(os.environ, HF_HUB_OFFLINE="1")
    out = []
    for name, rel, old, new in M:
        d = Path(tempfile.mkdtemp(prefix="rmut_", dir=base))
        shutil.copytree(ROOT, d / "code", ignore=shutil.ignore_patterns("__pycache__", "mutants.json"))
        f = d / "code" / rel
        src = f.read_text(encoding="utf-8")
        if src.count(old) != 1:
            out.append({"mutant": name, "status": "BAD_SITE", "count": src.count(old)})
            continue
        f.write_text(src.replace(old, new), encoding="utf-8")
        env["REL_TMP"] = str(d)
        r = subprocess.run([sys.executable, "-I", "-B", str(d / "code" / "tests" / "test_relation.py")], env=env,
                           capture_output=True, timeout=1800)
        out.append({"mutant": name, "status": "KILLED" if r.returncode else "SURVIVED"})
        shutil.rmtree(d, ignore_errors=True)
    (ROOT / "mutants.json").write_text(json.dumps(out, indent=1) + "\n")
    bad = [m for m in out if m["status"] != "KILLED"]
    print(f"{len(out) - len(bad)} of {len(out)} killed; not killed: {[(m['mutant'], m['status']) for m in bad]}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
