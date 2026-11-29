"""Own mutants of the XLING-AGREE round-2 package: each one edit (old string must occur exactly once), the test suite must fail.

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
    ("M01 lexicon pin ignored", "xling/lex.py", 'if hashlib.sha256(raw).hexdigest() != PINS[name]:', 'if False:'),
    ("M02 spans not consumed", "xling/lex.py", 'text = text[:a] + "\\0" * (b - a) + text[b:]', 'pass'),
    ("M03 LEX_V2 rewrites skipped", "xling/lex.py", 'for pattern, repl in LEX_V2:', 'for pattern, repl in ():'),
    ("M04 plural es dropped", "xling/lex.py", 'for suffix in ("", "s", "es"):', 'for suffix in ("", "s"):'),
    ("M05 filter: first term only", "xling/lex.py", 'return any(w in HEADS for t in terms for w in t.split())',
     'return any(t.split()[0] in HEADS for t in terms)'),
    ("M06 en prompt changed", "xling/decode.py", '"en": "Describe this image in detail in English."',
     '"en": "Describe this image in detail."'),
    ("M07 pixel budget 512", "xling/decode.py", 'PIXELS = (256 * P, 1024 * P)', 'PIXELS = (256 * P, 512 * P)'),
    ("M08 unseeded order", "xling/decode.py", 'random.Random(seed).shuffle(out)', 'pass'),
    ("M09 UIT-ViIC ids not removed", "xling/decode.py", 'drawn = work_order(train - uit)[:N_DRAW]', 'drawn = work_order(train)[:N_DRAW]'),
    ("M10 expect sha ignored", "xling/decode.py", 'if h is None or want.get(p.name) != h:', 'if h is None:'),
    ("M11 cap ignored", "xling/decode.py", 'if (clock() - t0) / 3600 > CAP_H:', 'if False:'),
    ("M12 STOP resumable", "xling/decode.py", '    if (run / STOP).exists():\n        raise SystemExit(f"REFUSED {STOP} exists; no resume without a ruling")', '    pass'),
    ("M13 image sha unchecked", "xling/decode.py", 'if sha_file(path) != h:', 'if False:'),
    ("M14 arm order en first", "xling/decode.py", 'ARMS = ("vi", "en", "vp")', 'ARMS = ("en", "vi", "vp")'),
    ("M15 vi prompt changed", "xling/decode.py", '"vi": "Mô tả chi tiết bức ảnh này bằng tiếng Việt."', '"vi": "Mô tả bức ảnh này bằng tiếng Việt."'),
    ("M16 snapshot revision unchecked", "xling/decode.py", 'if Path(snapshot).name != PINS["revision"]:', 'if False:'),
    ("M17 offline not required", "xling/decode.py", 'if os.environ.get("HF_HUB_OFFLINE") != "1":', 'if False:'),
    ("M18 chance rate not conditioned on y_vi", "xling/score.py", 'if c not in G and c not in Vs:', 'if c not in G:'),
    ("M19 hallucinated pairs mis-split", "xling/score.py", 't = "R" if c in G else "H"\n                m["m" + t]', 't = "H" if c in G else "R"\n                m["m" + t]'),
    ("M20 pi guard dropped", "xling/score.py", 'np.where(gap >= PI_GUARD,', 'np.where(gap >= -9,'),
    ("M21 d_lang sign", "xling/score.py", 'out["d_lang"] = out["c_H_vp"] - out["c_H_en"]', 'out["d_lang"] = out["c_H_en"] - out["c_H_vp"]'),
    ("M22 bootstrap unseeded", "xling/score.py", 'rng = np.random.default_rng(seed)', 'rng = np.random.default_rng()'),
    ("M23 prefix not common", "xling/score.py", 'if not all(i in done[a] for a in ARMS):', 'if not any(i in done[a] for a in ARMS):'),
    ("M24 min images 0", "xling/score.py", 'if len(ids) < MIN_IMAGES:', 'if len(ids) < 0:'),
    ("M25 English arm uses y_vp", "xling/score.py", 'm["Ea" + t][r, j] = c in Vs', 'm["Ea" + t][r, j] = c in Pp'),
    ("M26 K1 margin 0", "xling/decide.py", 'ch_en >= ch_adj - 0.02', 'ch_en >= ch_adj'),
    ("M27 K2 threshold", "xling/decide.py", 'd_sep < 0.05', 'd_sep < 0.04'),
    ("M28 K3 absent", "xling/decide.py", 'if d_cov is not None and abs(d_cov) > 0.20:', 'if False:'),
    ("M29 GO ignores CI", "xling/decide.py", 'or ci.get("d_sep") is None or ci["d_sep"][0] <= 0:', ':'),
    ("M30 GO coverage 0.20", "xling/decide.py", 'if d_cov is None or abs(d_cov) > 0.10:', 'if d_cov is None or abs(d_cov) > 0.20:'),
    ("M31 KILL needs both rows", "xling/decide.py", 'if any(k.values()):', 'if all(k.values()):'),
    ("M32 GO needs one row", "xling/decide.py", 'elif not any(g.values()):', 'elif not all(g.values()):'),
    ("M33 class-set check off", "xling/lex.py", 'if len(vi) != 80 or vi != en or (coco_names is not None and coco_names != vi):', 'if False:'),
    ("M34 smoke loads the model twice", "xling/decode.py", 'gen = load_gen(a.snapshot)  # one model load', 'gen = load_gen(a.snapshot); load_gen(a.snapshot)  #'),
    ("M35 smoke not forced to full length", "xling/decode.py", 'extra = {"min_new_tokens": MAX_NEW} if full else {}', 'extra = {}'),
    ("M37 transformers version unchecked", "xling/decode.py", 'if transformers.__version__ != "4.51.3":', 'if False:'),
    # round 2 (ruling CC-545 X1-X7)
    ("M38 K1 reverted to raw c_H(vp)", "xling/decide.py", 'ch_en, ch_adj, d_sep, d_cov = _v(r, "c_H_en"), _v(r, "c_H_vp_adj"),',
     'ch_en, ch_adj, d_sep, d_cov = _v(r, "c_H_en"), _v(r, "c_H_vp"),'),
    ("M39 G-b reverted to raw c_H(vp)", "xling/decide.py",
     'if d_adj is None or d_adj < 0.05 or ci.get("d_lang_adj") is None or ci["d_lang_adj"][0] <= 0:',
     'if _v(r, "d_lang") is None or _v(r, "d_lang") < 0.05 or ci.get("d_lang") is None or ci["d_lang"][0] <= 0:'),
    ("M40 adjustment dropped", "xling/score.py", 'out["c_H_vp_adj"] = out["c_H_vp"] * out["c_R_en"] / crvp', 'out["c_H_vp_adj"] = out["c_H_vp"] + 0 * crvp'),
    ("M41 adjustment not per replicate", "xling/score.py", 'crvp = np.where(out["c_R_vp"] > 0, out["c_R_vp"], np.nan)',
     'crvp = np.full_like(out["c_R_vp"], np.nanmean(out["c_R_vp"]))'),
    ("M42 c_R(vp) = 0 not UNDEFINED", "xling/score.py", 'crvp = np.where(out["c_R_vp"] > 0, out["c_R_vp"], np.nan)',
     'crvp = np.where(np.isfinite(out["c_R_vp"]), out["c_R_vp"], np.nan)'),
    ("M43 restval enters the pool", "xling/decode.py", 'train = {im["cocoid"] for im in imgs if im["split"] == "train"}',
     'train = {im["cocoid"] for im in imgs if im["split"] in ("train", "restval")}'),
    ("M44 draw guard off", "xling/decode.py",
     'if len(drawn) != N_DRAW or set(drawn) & (other | uit) or any(folder[i] != "train2014" for i in drawn):', 'if False:'),
    ("M45 W25 hits ignored", "xling/decode.py", 'kept = [i for i in drawn if i not in removed]', 'kept = list(drawn)'),
    ("M46 W25 record unchecked", "xling/decode.py",
     'if w.get("drawn_sha256") != rec["inputs"]["drawn"] or w.get("complete") is not True or not removed <= set(drawn):', 'if False:'),
    ("M48 card name unchecked", "xling/decode.py", 'if not name.endswith(CARDS) or name != device_name:', 'if False:'),
    ("M49 run on another card", "xling/decode.py", 'if not smoke.get("ok") or smoke.get("gpu") != card:', 'if not smoke.get("ok"):'),
    ("M50 Karpathy or M0 pin ignored", "xling/decode.py", '    if sha_file(path) != PIN[key]:', '    if False:'),
    ("M51 GO not labelled", "xling/decide.py", '"label": GO_LABEL if outcome == "GO" else None', '"label": None'),
    ("M52 gold from val2014", "xling/score.py", 'GOLD = "annotations/instances_train2014.json"', 'GOLD = "annotations/instances_val2014.json"'),
    ("M53 smoke writes a work caption", "xling/decode.py", '        for arm in ARMS:  # nothing of the smoke is written to the arm files',
     '        (a.run / "coco_vi.jsonl").write_text("")\n        for arm in ARMS:'),
    # CC-547 (G-b2 and boundaries)
    ("M55 G-b2 dropped", "xling/decide.py", 'if d_min is None or d_min < 0.05 or ci.get("d_lang_min") is None or ci["d_lang_min"][0] <= 0:', 'if False:'),
    ("M56 odds-ratio adjustment left out", "xling/score.py", 'np.minimum(np.minimum(out["c_H_vp_adj"], out["c_H_vp_or"]), out["c_H_vp_rd"])', 'np.minimum(out["c_H_vp_adj"], out["c_H_vp_rd"])'),
    ("M57 risk-difference adjustment left out", "xling/score.py", 'np.minimum(np.minimum(out["c_H_vp_adj"], out["c_H_vp_or"]), out["c_H_vp_rd"])', 'np.minimum(out["c_H_vp_adj"], out["c_H_vp_or"])'),
    ("M58 UNDEFINED ignored in the minimum", "xling/score.py", 'np.minimum(np.minimum(out["c_H_vp_adj"], out["c_H_vp_or"]), out["c_H_vp_rd"])', 'np.fmin(np.fmin(out["c_H_vp_adj"], out["c_H_vp_or"]), out["c_H_vp_rd"])'),
    ("M59 G-c one-sided", "xling/decide.py", 'if d_cov is None or abs(d_cov) > 0.10:', 'if d_cov is None or d_cov > 0.10:'),
    ("M60 90 % interval", "xling/score.py", 'np.percentile(v, 2.5)), float(np.percentile(v, 97.5))', 'np.percentile(v, 5)), float(np.percentile(v, 95))'),
    ("M54 draw repeatable", "xling/decode.py", '    if (out / "drawn.txt").exists():\n        raise SystemExit("REFUSED drawn.txt exists; the draw is made once")', '    pass'),
]


def main() -> int:
    base = Path(sys.argv[1] if len(sys.argv) > 1 else tempfile.gettempdir())
    env = dict(os.environ, HF_HUB_OFFLINE="1")
    out = []
    for name, rel, old, new in M:
        d = Path(tempfile.mkdtemp(prefix="xmut_", dir=base))
        shutil.copytree(ROOT, d / "code", ignore=shutil.ignore_patterns("__pycache__", "mutants.json"))
        for q in [d / "code", *(d / "code").rglob("*")]:  # CC-545 N3: a 444 source tree gives a writable copy
            q.chmod(q.stat().st_mode | 0o200)
        f = d / "code" / rel
        src = f.read_text(encoding="utf-8")
        if src.count(old) != 1:
            out.append({"mutant": name, "status": "BAD_SITE", "count": src.count(old)})
            continue
        f.write_text(src.replace(old, new), encoding="utf-8")
        env["XLING_TMP"] = str(d)
        r = subprocess.run([sys.executable, "-I", "-B", str(d / "code" / "tests" / "test_xling.py")], env=env,
                           capture_output=True, timeout=900)
        out.append({"mutant": name, "status": "KILLED" if r.returncode else "SURVIVED"})
        shutil.rmtree(d, ignore_errors=True)
    (ROOT if os.access(ROOT, os.W_OK) else base).joinpath("mutants.json").write_text(json.dumps(out, indent=1) + "\n")
    bad = [m for m in out if m["status"] != "KILLED"]
    print(f"{len(out) - len(bad)} of {len(out)} killed; not killed: {[m['mutant'] for m in bad]}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
