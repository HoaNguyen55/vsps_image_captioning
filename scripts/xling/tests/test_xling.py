"""Offline tests of the XLING-AGREE round-2 package (ruling CC-545) on synthetic fakes. No model, image set or network is touched.

    HF_HUB_OFFLINE=1 python3 -I -B tests/test_xling.py
"""
import hashlib
import shutil
import io
import json
import os
import sys
import tempfile
import types
import unittest
import zipfile
from pathlib import Path

# fakes first: any import of a model library inside the package under test gets an inert stand-in
for _name in ("torch", "transformers", "accelerate"):
    sys.modules[_name] = types.ModuleType(_name)
os.environ["HF_HUB_OFFLINE"] = "1"
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

import numpy as np  # noqa: E402

from xling import decide, decode, lex, score  # noqa: E402

TMP = Path(tempfile.mkdtemp(prefix="xling_test_", dir=os.environ.get("XLING_TMP", tempfile.gettempdir())))


def tmpdir(name):
    d = TMP / name
    d.mkdir(parents=True, exist_ok=True)
    return d


class Lex(unittest.TestCase):
    def setUp(self):
        self.t, self.s = lex.load_vi_terms(), lex.load_synonyms()

    def v(self, c):
        return set(lex.vi_mentions(c, self.t))

    def test_source_self_check_cases(self):  # score_coco_probe._check, matcher v2
        self.assertEqual(self.v("Một chiếc ô tô đỗ trên đường."), {"car"})
        self.assertEqual(self.v("Hai người ngồi trên ghế dài."), {"person", "bench"})
        self.assertEqual(self.v("Cậu bé cầm ván trượt tuyết."), {"person", "snowboard"})
        self.assertEqual(self.v("Con ngựa vằn bên chiếc ô tô."), {"zebra", "car"})
        self.assertEqual(self.v("Con gấu bông trên cái bàn phím."), {"teddy bear", "keyboard"})
        self.assertEqual(self.v("ô tô, ô tô và một cái tô"), {"car", "bowl"})
        self.assertEqual(self.v("Cầu thủ đang ghi bàn"), {"person"})
        self.assertEqual(self.v("Khán giả xem bóng bàn"), {"person"})
        self.assertEqual(self.v("tàu hỏa"), self.v("tàu hoả"))
        self.assertEqual(self.v("tàu hoả"), {"train"})

    def test_terms_and_heads(self):
        m = lex.vi_mentions("Một con chó cạnh cái bàn và một chiếc bánh pizza.", self.t)
        self.assertEqual(m["dog"], {"con chó"})
        self.assertTrue(lex.head_listed(m["dog"]) and lex.head_listed(m["dining table"]) and lex.head_listed(m["pizza"]))
        self.assertFalse(lex.head_listed({"chó"}))
        self.assertTrue(lex.head_listed({"chó", "xe hơi"}))  # any listed term removes the class mention
        self.assertTrue(lex.head_listed({"cái bàn"}) and lex.head_listed({"xe con"}) and lex.head_listed({"chậu cây"}))
        self.assertFalse(lex.head_listed({"ghế", "cong"}))  # whole syllables only

    def test_en(self):
        self.assertEqual(lex.en_classes("A hot dog and two dogs near a man.", self.s), {"hot dog", "dog", "person"})
        self.assertEqual(lex.en_classes("Several Bicycles.", self.s), {"bicycle"})
        self.assertEqual(lex.en_classes("Two buses.", self.s), {"bus"})

    def test_class_sets_agree(self):
        self.assertEqual(len(lex.check_classes()), 80)
        with self.assertRaises(SystemExit):
            lex.check_classes(lex.check_classes() - {"dog"})

    def test_pin_refusal(self):
        d = tmpdir("lexpin")
        for f in lex.PINS:
            (d / f).write_bytes((lex.DATA / f).read_bytes())
        (d / "chair_synonyms.txt").write_bytes((lex.DATA / "chair_synonyms.txt").read_bytes() + b"x\n")
        old, lex.DATA = lex.DATA, d
        try:
            with self.assertRaises(SystemExit):
                lex.load_synonyms()
        finally:
            lex.DATA = old


def fake_zip(path, splits):
    """splits: {split: ids}; Karpathy "train" and "restval" images are train2014 / val2014 as in dataset_coco.json."""
    folder = {"train": "train2014", "restval": "val2014", "val": "val2014", "test": "val2014"}
    imgs = [{"cocoid": i, "split": sp, "filepath": folder[sp]} for sp, ids in splits.items() for i in ids]
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("dataset_coco.json", json.dumps({"images": imgs}))


def fake_run(name, ids):
    d = tmpdir(name)
    (d / "img").mkdir(exist_ok=True)
    rows = []
    for i in ids:
        p = d / "img" / f"COCO_train2014_{i:012d}.jpg"
        p.write_bytes(f"img{i}".encode())
        rows.append(f"{i}\t{p}\t{decode.sha_file(p)}")
    run = d / "run"
    run.mkdir(exist_ok=True)
    (run / "manifest.tsv").write_text("\n".join(rows) + "\n")
    work = {"coco": decode.work_order(ids), "inputs": {"manifest": decode.sha_file(run / "manifest.tsv")}}
    (run / "work.json").write_text(json.dumps(work))
    return run


class HostPaths(unittest.TestCase):
    """decode.main smoke and run with stub torch / transformers: one model load each, the named card, rows."""

    def setUp(self):
        import fake_hf
        self.fake = fake_hf
        self.files = decode.PINS["files"]
        decode.PINS["files"] = {}

    def tearDown(self):
        decode.PINS["files"] = self.files
        self.fake.DEVICE["name"] = "NVIDIA GeForce RTX 4090"
        for name in ("torch", "transformers"):
            sys.modules[name] = types.ModuleType(name)

    def test_smoke_then_run(self):
        from PIL import Image
        d = tmpdir("host")
        ids = list(range(200, 230))
        rows = []
        for k, i in enumerate(ids):
            p = d / f"COCO_train2014_{i:012d}.jpg"
            Image.new("RGB", (60 + k, 40)).save(p)
            rows.append(f"{i}\t{p}\t{decode.sha_file(p)}")
        run = d / "run"
        run.mkdir(exist_ok=True)
        (run / "manifest.tsv").write_text("\n".join(rows) + "\n")
        (run / "work.json").write_text(json.dumps({"coco": decode.work_order(ids),
                                                   "inputs": {"manifest": decode.sha_file(run / "manifest.tsv")}}))
        snap = d / decode.PINS["revision"]
        snap.mkdir(exist_ok=True)
        smoke = ["smoke", "--run", str(run), "--snapshot", str(snap)]
        self.fake.install("4.51.3")
        with self.assertRaises(SystemExit):  # no card named before the smoke
            decode.main(smoke)
        (run / "gpu.txt").write_text("NVIDIA GeForce RTX 4090, 24564 MiB\nNVIDIA GeForce RTX 4090, 24564 MiB\n")
        with self.assertRaises(SystemExit):  # two cards listed: not one named card
            decode.main(smoke)
        (run / "gpu.txt").write_text("NVIDIA GeForce RTX 4090, 24564 MiB\n")
        self.assertEqual(decode.main(smoke), 0)
        self.assertEqual(self.fake.LOADS["model"], 1)
        sm = json.loads((run / "smoke.json").read_text())
        self.assertTrue(sm["ok"])
        self.assertEqual(sm["gpu"], "NVIDIA GeForce RTX 4090, 24564 MiB")
        self.assertEqual(sm["longest"], 229)
        self.assertEqual({a: v["n_tok"] for a, v in sm["arms"].items()}, {"vi": 160, "en": 160, "vp": 160})
        self.assertFalse(any((run / f"coco_{a}.jsonl").exists() for a in decode.ARMS))  # the smoke writes no caption
        self.fake.install("4.51.3")
        self.assertEqual(decode.main(["run", "--run", str(run), "--snapshot", str(snap)]), 0)
        self.assertEqual(self.fake.LOADS["model"], 1)
        for a in decode.ARMS:
            r = decode.read_rows(run / f"coco_{a}.jsonl")
            self.assertEqual((len(r), r[0]["caption"], r[0]["n_tok"]), (30, "cap:" + decode.PROMPTS[a], 7))
        self.fake.DEVICE["name"] = "NVIDIA GeForce RTX 3090"
        with self.assertRaises(SystemExit):  # a different card from the one named and smoked
            decode.main(["run", "--run", str(run), "--snapshot", str(snap)])
        (run / "gpu.txt").write_text("NVIDIA GeForce RTX 3090, 24576 MiB\n")
        with self.assertRaises(SystemExit):  # renaming the card after the smoke does not help
            decode.main(["run", "--run", str(run), "--snapshot", str(snap)])
        self.fake.DEVICE["name"] = "NVIDIA GeForce RTX 3090 Ti"
        (run / "gpu.txt").write_text("NVIDIA GeForce RTX 3090 Ti, 24564 MiB\n")
        with self.assertRaises(SystemExit):  # a 3090 Ti is not one of the two cards X5 names
            decode.main(smoke)
        self.fake.DEVICE["name"] = "NVIDIA GeForce RTX 5090"
        (run / "gpu.txt").write_text("NVIDIA GeForce RTX 5090, 32607 MiB\n")
        with self.assertRaises(SystemExit):  # only a 3090 or a 4090 (X5)
            decode.main(smoke)
        self.fake.DEVICE["name"] = "NVIDIA GeForce RTX 4090"
        (run / "gpu.txt").write_text("NVIDIA GeForce RTX 4090, 24564 MiB\n")
        self.fake.install("4.57.6")
        with self.assertRaises(SystemExit):  # the registered environment is transformers 4.51.3
            decode.main(["run", "--run", str(run), "--snapshot", str(snap)])


class Decode(unittest.TestCase):
    def test_prompts_and_settings(self):
        self.assertEqual(hashlib.sha256(decode.PROMPTS["en"].encode()).hexdigest()[:8], "525a4e1b")  # O31 E6 pin
        self.assertEqual(decode.PROMPTS["vi"], "Mô tả chi tiết bức ảnh này bằng tiếng Việt.")
        self.assertEqual(decode.PROMPTS["vp"], "Hãy mô tả thật chi tiết những gì có trong bức ảnh này.")
        self.assertEqual(decode.PIXELS, (256 * 784, 1024 * 784))
        self.assertEqual((decode.MAX_NEW, decode.CAP_H, decode.SEED, decode.N_DRAW), (160, 12.0, 20261128, 3000))
        self.assertEqual(decode.ARMS, ("vi", "en", "vp"))
        self.assertEqual(decode.PIN["karpathy_zip"][:8], "4cfd7013")
        self.assertEqual(decode.PIN["m0_ids"][:8], "91db7e2f")

    def test_work_order_seeded(self):
        a = decode.work_order(range(100))
        self.assertEqual(a, decode.work_order(reversed(range(100))))
        self.assertNotEqual(a, sorted(a))
        self.assertNotEqual(a, decode.work_order(range(100), seed=1))

    def _inputs(self, name):
        d = tmpdir(name)
        sp = {"train": range(1, 5001), "restval": range(10001, 10501), "val": range(20001, 20101),
              "test": range(30001, 30101)}
        fake_zip(d / "k.zip", sp)
        (d / "uit.txt").write_text("".join(f"{i}\n" for i in list(range(1, 301)) + [30001, 77777]))
        (d / "m0.txt").write_text("".join(f"{i}\n" for i in range(301, 1301)))
        return d, sp

    def _pins(self, d):
        old = dict(decode.PIN)
        decode.PIN.update(karpathy_zip=decode.sha_file(d / "k.zip"), m0_ids=decode.sha_file(d / "m0.txt"))
        self.addCleanup(decode.PIN.update, old)

    def test_draw_never_takes_test_restval_val_or_uit(self):
        d, sp = self._inputs("draw")
        with self.assertRaises(SystemExit):  # the Karpathy zip pin
            decode.draw(d / "k.zip", d / "uit.txt", d / "out0", d / "m0.txt")
        self._pins(d)
        (d / "m0_bad.txt").write_text("301\n")
        with self.assertRaises(SystemExit):  # the M0 pin is checked before anything is written
            decode.draw(d / "k.zip", d / "uit.txt", d / "out", d / "m0_bad.txt")
        self.assertFalse((d / "out" / "drawn.txt").exists())
        rec = decode.draw(d / "k.zip", d / "uit.txt", d / "out", d / "m0.txt")
        drawn = [int(x) for x in (d / "out" / "drawn.txt").read_text().split()]
        uit = {int(x) for x in (d / "uit.txt").read_text().split()}
        barred = set(sp["test"]) | set(sp["restval"]) | set(sp["val"]) | uit
        self.assertEqual(len(drawn), 3000)
        self.assertEqual(set(drawn) & barred, set())  # CC-545 X6: no Karpathy test, restval or UIT-ViIC id
        self.assertEqual(drawn, decode.work_order(set(sp["train"]) - uit)[:3000])  # removal first, then the shuffle
        self.assertEqual(rec["counts"], {"karpathy_train": 5000, "uit_ids_listed": 302, "uit_in_train_removed": 300,
                                         "pool": 4700, "drawn": 3000,
                                         "counted_ids_drawn": len(set(drawn) & set(range(301, 1301)))})
        with self.assertRaises(SystemExit):  # the draw is made once
            decode.draw(d / "k.zip", d / "uit.txt", d / "out", d / "m0.txt")
        (d / "uit_none.txt").write_text("30001\n")
        with self.assertRaises(SystemExit):  # a UIT list with no Karpathy-train id cannot be the full list
            decode.draw(d / "k.zip", d / "uit_none.txt", d / "out1", d / "m0.txt")

    def test_draw_refuses_a_non_train2014_image(self):
        d, sp = self._inputs("draw2")
        imgs = [{"cocoid": i, "split": "train", "filepath": "val2014" if i % 2 else "train2014"} for i in range(1, 5001)]
        with zipfile.ZipFile(d / "k.zip", "w") as z:
            z.writestr("dataset_coco.json", json.dumps({"images": imgs}))
        self._pins(d)
        with self.assertRaises(SystemExit):
            decode.draw(d / "k.zip", d / "uit.txt", d / "out", d / "m0.txt")

    def test_prepare_w25_and_images(self):
        d, sp = self._inputs("prep")
        self._pins(d)
        out = d / "out"
        decode.draw(d / "k.zip", d / "uit.txt", out, d / "m0.txt")
        drawn = [int(x) for x in (out / "drawn.txt").read_text().split()]
        img = d / "img"
        img.mkdir(exist_ok=True)
        for i in drawn:
            (img / f"COCO_train2014_{i:012d}.jpg").write_bytes(b"t%d" % i)
        (d / "exp.txt").write_text("".join(f"{decode.sha_file(p)}  {p.name}\n" for p in sorted(img.iterdir())))
        sha = decode.sha_file(out / "drawn.txt")

        def w25(name, **kw):
            rec = {"drawn_sha256": sha, "complete": True, "removed": drawn[:2]} | kw
            (d / name).write_text(json.dumps(rec))
            return d / name
        for bad in (w25("w_sha.json", drawn_sha256="0" * 64), w25("w_open.json", complete=False),
                    w25("w_out.json", removed=[30001])):
            with self.assertRaises(SystemExit):  # not a completed W25 pass on this drawn list
                decode.prepare(out, bad, img, d / "exp.txt", d / "m0.txt")
        w = decode.prepare(out, w25("w.json"), img, d / "exp.txt", d / "m0.txt")
        self.assertEqual(w["coco"], drawn[2:])  # hits leave without replacement; the order is kept
        barred = set(sp["test"]) | set(sp["restval"]) | set(sp["val"]) | {int(x) for x in (d / "uit.txt").read_text().split()}
        self.assertEqual(set(w["coco"]) & barred, set())  # CC-545 X6: no Karpathy test, restval or UIT-ViIC id in the work order
        self.assertEqual(w["counts"], {"drawn": 3000, "w25_removed": 2, "kept": 2998,
                                       "counted_ids_kept": len(set(drawn[2:]) & set(range(301, 1301)))})
        self.assertEqual(len(decode.load_manifest(out)), 2998)
        (img / f"COCO_train2014_{drawn[5]:012d}.jpg").write_bytes(b"changed")
        with self.assertRaises(SystemExit):
            decode.prepare(out, d / "w.json", img, d / "exp.txt", d / "m0.txt")
        (img / f"COCO_train2014_{drawn[5]:012d}.jpg").unlink()
        with self.assertRaises(SystemExit):
            decode.prepare(out, d / "w.json", img, d / "exp.txt", d / "m0.txt")
        (out / "drawn.txt").write_text("1\n")
        with self.assertRaises(SystemExit):
            decode.prepare(out, d / "w.json", img, d / "exp.txt", d / "m0.txt")

    def test_run_interleaves_resumes_and_caps(self):
        run = fake_run("runarms", list(range(10, 20)))
        man = decode.load_manifest(run)
        calls = []

        def gen(path, prompt):
            calls.append((path.name, prompt))
            return f"cap {len(calls)}", 7, False
        t = [0.0]
        self.assertEqual(decode.run_arms(gen, run, man, clock=lambda: t[0]), 0)
        self.assertEqual(len(calls), 30)
        self.assertEqual([c[1] for c in calls[:3]], [decode.PROMPTS["vi"], decode.PROMPTS["en"], decode.PROMPTS["vp"]])
        first = json.loads((run / "work.json").read_text())["coco"][0]
        self.assertTrue(all(f"{first:012d}" in c[0] for c in calls[:3]))
        self.assertEqual(decode.run_arms(gen, run, man, clock=lambda: t[0]), 0)
        self.assertEqual(len(calls), 30)  # resume: nothing to do
        rows = decode.read_rows(run / "coco_vp.jsonl")
        self.assertEqual(len(rows), 10)
        self.assertEqual(set(rows[0]), {"cocoid", "caption", "n_tok", "hit_max", "sec"})

    def test_cap_stop_and_no_resume(self):
        run = fake_run("cap", list(range(30, 40)))
        man = decode.load_manifest(run)
        t = [0.0]

        def gen(path, prompt):
            t[0] += 3600 * 5  # five hours per decode
            return "x", 1, False
        self.assertEqual(decode.run_arms(gen, run, man, clock=lambda: t[0]), 4)
        self.assertEqual(sum(len(decode.read_rows(run / f"coco_{a}.jsonl")) for a in decode.ARMS), 3)
        with self.assertRaises(SystemExit):
            decode.run_arms(gen, run, man, clock=lambda: 0.0)

    def test_cap_clock_survives_resume(self):
        run = fake_run("cap2", [41, 42])
        man = decode.load_manifest(run)
        (run / "launch.json").write_text(json.dumps({"t0": -13 * 3600.0, "cap_h": 12}))
        self.assertEqual(decode.run_arms(lambda *a: ("x", 1, False), run, man, clock=lambda: 0.0), 4)

    def test_sha_fault_and_torn_line(self):
        run = fake_run("sha", [51, 52])
        man = decode.load_manifest(run)
        man[51][0].write_bytes(b"changed")
        self.assertEqual(decode.run_arms(lambda *a: ("x", 1, False), run, man, clock=lambda: 0.0), 2)
        f = run / "t.jsonl"
        f.write_text('{"cocoid": 1, "caption": "a"}\n{"cocoid": 2, "cap')
        self.assertEqual([r["cocoid"] for r in decode.read_rows(f)], [1])
        self.assertTrue(f.read_text().endswith("\n"))

    def test_snapshot_check(self):
        d = tmpdir("snap") / decode.PINS["revision"]
        d.mkdir(exist_ok=True)
        (d / "a.json").write_bytes(b"abc")
        (d / "w.bin").write_bytes(b"weights")
        old = decode.PINS["files"]
        decode.PINS["files"] = {"a.json": {"kind": "git_blob", "hash": decode.git_blob_sha1(d / "a.json")},
                                "w.bin": {"kind": "sha256", "hash": decode.sha_file(d / "w.bin")}}
        try:
            decode.check_snapshot(d)
            (d / "w.bin").write_bytes(b"other")
            with self.assertRaises(SystemExit):
                decode.check_snapshot(d)
            (d / "w.bin").write_bytes(b"weights")
            other = tmpdir("snap") / "main"
            shutil.copytree(d, other, dirs_exist_ok=True)
            with self.assertRaises(SystemExit):
                decode.check_snapshot(other)
        finally:
            decode.PINS["files"] = old

    def test_main_needs_offline(self):
        os.environ["HF_HUB_OFFLINE"] = "0"
        try:
            with self.assertRaises(SystemExit):
                decode.main(["draw"])
        finally:
            os.environ["HF_HUB_OFFLINE"] = "1"

    def test_run_needs_smoke(self):
        import fake_hf
        run = fake_run("nosmoke", [61])
        (run / "gpu.txt").write_text("NVIDIA GeForce RTX 4090, 24564 MiB\n")
        fake_hf.install("4.51.3")
        try:
            with self.assertRaises(SystemExit):
                decode.main(["run", "--run", str(run), "--snapshot", str(run)])
        finally:
            for name in ("torch", "transformers"):
                sys.modules[name] = types.ModuleType(name)


def mats(pairs, n=1, K=1):
    """Arrays from planted (image, kind, A_en, A_vp) mention rows on one class column."""
    m = {x: np.zeros((n, K)) for x in ("mR", "mH", "aRen", "aHen", "aRvp", "aHvp", "den", "num",
                                       "EmR", "EmH", "EaR", "EaH", "Eden", "Enum")}
    for i, kind, aen, avp in pairs:
        m["m" + kind][i, 0] += 1
        m["a" + kind + "en"][i, 0] += aen
        m["a" + kind + "vp"][i, 0] += avp
    return m


def null_mats(seed, n, qRen, qHen, qRvp, qHvp, K=80):
    """Check 5 of CC-545 (its work/cov_null.py generator): each arm repeats the Vietnamese mentions with its own
    propensity and the hallucinated-to-real repeat ratio is the same in both arms (qHvp / qRvp = qHen / qRen)."""
    rng = np.random.default_rng(seed)
    m = {x: np.zeros((n, K)) for x in ("mR", "mH", "aRen", "aHen", "aRvp", "aHvp", "den", "num",
                                       "EmR", "EmH", "EaR", "EaH", "Eden", "Enum")}
    real = rng.random((n, K)) < 3 / K
    hal = (~real) & (rng.random((n, K)) < 1.2 / K)
    m["mR"][real], m["mH"][hal] = 1, 1
    u1, u2 = rng.random((n, K)), rng.random((n, K))
    m["aRen"], m["aHen"] = real * (u1 < qRen), hal * (u1 < qHen)
    m["aRvp"], m["aHvp"] = real * (u2 < qRvp), hal * (u2 < qHvp)
    m["den"][:], m["num"] = 1, rng.random((n, K)) < 0.03
    m["EmR"], m["EmH"], m["EaR"], m["EaH"] = m["aRen"], m["aHen"], m["aRen"], m["aHen"]
    m["Eden"][:], m["Enum"] = 1, rng.random((n, K)) < 0.03
    return m


CHECK5_NULLS = [(0.70, 0.50, 0.79, 0.5643), (0.70, 0.55, 0.80, 0.6286), (0.75, 0.45, 0.85, 0.51)]


class Score(unittest.TestCase):
    def setUp(self):
        self.old = score.MIN_PAIRS
        score.MIN_PAIRS = 1

    def tearDown(self):
        score.MIN_PAIRS = self.old

    def test_planted_rates_and_pi(self):
        n = 1000
        pairs = [(i, "R", int(i < 800), int(i < 700)) for i in range(n)] + \
                [(i, "H", int(i < 500), int(i < 600)) for i in range(n)]
        m = mats(pairs, n)
        m["den"][:, 0], m["num"][:, 0] = 1, (np.arange(n) < 50)  # e_c = 0.05
        s = {k: float(v[0]) for k, v in score.stats(m, np.ones((1, n))).items()}
        self.assertAlmostEqual(s["c_R_en"], 0.8)
        self.assertAlmostEqual(s["c_H_en"], 0.5)
        self.assertAlmostEqual(s["c_R_vp"], 0.7)
        self.assertAlmostEqual(s["c_H_vp"], 0.6)
        self.assertAlmostEqual(s["c_H_vp_adj"], 0.6 * 0.8 / 0.7)
        self.assertAlmostEqual(s["d_lang_adj"], 0.6 * 0.8 / 0.7 - 0.5)
        self.assertAlmostEqual(s["e"], 0.05)
        self.assertAlmostEqual(s["pi_V"], 0.6)
        self.assertAlmostEqual(s["d_sep"], 0.3)
        self.assertAlmostEqual(s["d_lang"], 0.1)
        self.assertAlmostEqual(s["d_cov"], -0.1)

    def test_adjusted_rate_per_replicate_and_undefined(self):
        n = 200
        m = mats([(i, "R", 1, int(i < 100)) for i in range(n)] + [(i, "H", int(i % 2), int(i % 4 == 0)) for i in range(n)], n)
        W = np.vstack([np.r_[np.ones(100), np.zeros(100)], np.r_[np.zeros(100), np.ones(100)], np.ones(n)])
        s = score.stats(m, W)
        self.assertAlmostEqual(float(s["c_H_vp_adj"][0]), 0.25)  # first half: c_R(vp) 1, c_H(vp) 0.25, c_R(en) 1
        self.assertTrue(np.isnan(s["c_H_vp_adj"][1]) and np.isnan(s["d_lang_adj"][1]))  # c_R(vp) = 0: UNDEFINED
        self.assertAlmostEqual(float(s["c_H_vp_adj"][2]), 0.25 / 0.5)
        score.MIN_PAIRS = 150
        self.assertTrue(np.isnan(score.stats(m, W)["c_H_vp_adj"][0]))  # c_R(vp) UNDEFINED (100 pairs): UNDEFINED

    def test_pi_guard(self):
        n = 100
        pairs = [(i, "R", int(i < 20), 0) for i in range(n)] + [(i, "H", int(i < 10), 0) for i in range(n)]
        m = mats(pairs, n)
        m["den"][:, 0], m["num"][:, 0] = 1, (np.arange(n) < 5)
        s = score.stats(m, np.ones((1, n)))
        self.assertTrue(np.isnan(s["pi_V"][0]))  # c_R - e = 0.15 < 0.2: not identified

    def test_min_pairs_undefined(self):
        score.MIN_PAIRS = 100
        m = mats([(0, "R", 1, 1), (0, "H", 0, 0)], 1)
        s = score.stats(m, np.ones((1, 1)))
        self.assertTrue(np.isnan(s["c_R_en"][0]) and np.isnan(s["e"][0]))

    def test_chance_rate_conditioning_by_hand(self):
        # 6 images, one class "dog". Gold dog on 0,1. y_vi names dog on 1,2 (2 = hallucinated). y_en names dog on 0,2,3,4.
        ids = list(range(6))
        vi = {0: "", 1: "con chó", 2: "con chó", 3: "", 4: "", 5: ""}
        en = {0: "a dog", 1: "", 2: "a dog", 3: "a dog", 4: "a dog", 5: ""}
        vp = {i: "" for i in ids}
        gold = {0: {"dog"}, 1: {"dog"}, 2: set(), 3: set(), 4: set(), 5: set()}
        m = score.arrays(ids, vi, en, vp, gold, ["dog"])
        s = {k: float(v[0]) for k, v in score.stats(m, np.ones((1, 6))).items()}
        # e_dog over images without dog in gold and without dog in y_vi: 3,4,5 -> y_en names it on 3,4 -> 2/3
        self.assertAlmostEqual(s["e"], 2 / 3)
        self.assertAlmostEqual(s["c_R_en"], 0.0)  # image 1: present, y_en silent
        self.assertAlmostEqual(s["c_H_en"], 1.0)  # image 2: hallucinated, y_en names it
        # English arm: y_en mentions on 0 (R), 2, 3, 4 (H); y_vi names dog on 2 only -> EN_c_H = 1/3, EN_c_R = 0
        self.assertAlmostEqual(s["EN_c_R"], 0.0)
        self.assertAlmostEqual(s["EN_c_H"], 1 / 3)
        # EN chance: images without dog in gold and y_en: 1? no (gold), 5 only -> y_vi silent -> 0
        self.assertAlmostEqual(s["EN_e"], 0.0)

    def test_symmetric_arm_mirrors(self):
        ids = list(range(4))
        gold = {0: {"dog"}, 1: {"dog"}, 2: set(), 3: set()}
        vi = {0: "con chó", 1: "", 2: "con chó", 3: "con chó"}
        en = {0: "dog", 1: "dog", 2: "dog", 3: ""}
        m = score.arrays(ids, vi, en, {i: "" for i in ids}, gold, ["dog"])
        # swap: Vietnamese text that names exactly the English sets, and English text naming the Vietnamese sets
        vi2 = {i: ("con chó" if en[i] else "") for i in ids}
        en2 = {i: ("dog" if vi[i] else "") for i in ids}
        m2 = score.arrays(ids, vi2, en2, {i: "" for i in ids}, gold, ["dog"])
        a, b = score.stats(m, np.ones((1, 4))), score.stats(m2, np.ones((1, 4)))
        for x, y in (("EN_c_R", "c_R_en"), ("EN_c_H", "c_H_en"), ("EN_e", "e")):
            self.assertAlmostEqual(float(a[x][0]), float(b[y][0]))

    def test_head_filter_row(self):
        ids = [0, 1]
        vi = {0: "con chó và cái bàn", 1: "chó"}
        en = {0: "dog", 1: "dog"}
        m = score.arrays(ids, vi, en, {0: "", 1: ""}, {0: set(), 1: set()}, ["dog", "dining table"],
                         keep_mention=lambda c, t: not lex.head_listed(t))
        self.assertEqual(int(m["mH"].sum()), 1)  # only image 1's bare "chó" survives

    def test_bootstrap_covers_and_identical_zero(self):
        n = 2000
        rng = np.random.default_rng(1)
        aen = rng.random(n) < 0.5
        pairs = [(i, "R", 1, int(aen[i])) for i in range(n)] + [(i, "H", int(rng.random() < 0.40), int(rng.random() < 0.50)) for i in range(n)]
        m = mats(pairs, n)
        m["den"][:, 0] = 1
        ci = score.bootstrap(m, b=400)
        self.assertTrue(ci["d_lang"][0] < 0.10 < ci["d_lang"][1])
        self.assertTrue(ci["d_lang_adj"][0] < 0.60 < ci["d_lang_adj"][1])  # 0.5 x 1 / 0.5 - 0.4
        self.assertEqual(ci, score.bootstrap(m, b=400))  # seeded
        same = mats([(i, "H", int(i % 3 == 0), int(i % 3 == 0)) for i in range(n)] + [(i, "R", 1, 1) for i in range(n)], n)
        same["den"][:, 0] = 1
        self.assertEqual(score.bootstrap(same, b=200)["d_lang"], [0.0, 0.0])
        self.assertEqual(score.bootstrap(same, b=200)["d_lang_adj"], [0.0, 0.0])

    def test_complete_prefix(self):
        self.assertEqual(score.complete_prefix([5, 3, 9, 1], {"vi": {5, 3, 9, 1}, "en": {5, 3, 9}, "vp": {5, 3, 1}}), [5, 3])
        self.assertEqual(score.complete_prefix([5, 3], {"vi": {3}, "en": {5, 3}, "vp": {5, 3}}), [])


class CoverageNull(unittest.TestCase):
    """CC-545 W3 / X4 / X6: a coverage gap alone must not give GO."""

    def test_exact_proportional_null_gives_k1(self):
        # 1,000 images, one real and one hallucinated Vietnamese mention each. c_R(en) 0.70, c_R(vp) 0.79 (d_cov 0.09);
        # c_H(en) 0.50, c_H(vp) 0.564 = 0.50 x 0.79 / 0.70 to the nearest pair: the same H/R repeat ratio in both arms
        n = 1000
        m = mats([(i, "R", int(i < 700), int(i < 790)) for i in range(n)] +
                 [(i, "H", int(i < 500), int(i < 564)) for i in range(n)], n)
        m["den"][:, 0] = 1
        old = score.MIN_PAIRS
        score.MIN_PAIRS = 100
        try:
            r = score.row(m, b=400)
        finally:
            score.MIN_PAIRS = old
        p = r["point"]
        self.assertAlmostEqual(p["d_cov"], 0.09)
        self.assertGreaterEqual(p["d_lang"], 0.05)  # the raw contrast of round 1 passes G-b's size and escapes K1 ...
        self.assertGreater(r["ci95"]["d_lang"][0], 0)
        self.assertFalse(p["c_H_en"] >= p["c_H_vp"] - 0.02)
        self.assertAlmostEqual(p["c_H_vp_adj"], 0.564 * 0.70 / 0.79)  # ... the adjusted rate does not
        d = decide.decide({"status": "SCORED", "rows": {"all": r, "filtered": r}})
        self.assertEqual(d["outcome"], "KILL")
        self.assertTrue(all(any(x.startswith("K1") for x in d["kill_conditions"][row]) for row in decide.ROWS))

    def test_seeded_random_check5_nulls_never_go(self):
        old = score.MIN_PAIRS
        score.MIN_PAIRS = 100
        try:
            for k, q in enumerate(CHECK5_NULLS):
                r = score.row(null_mats(20261128 + k, 3000, *q), b=400)
                d = decide.decide({"status": "SCORED", "rows": {"all": r, "filtered": r}})
                self.assertNotEqual(d["outcome"], "GO", q)
                self.assertIn(d["outcome"], ("KILL", "HOLD"), q)
        finally:
            score.MIN_PAIRS = old


def fake_ann(path, inst_train, drop_class=False):
    names = sorted(lex.check_classes() - {"dog", "person"}) + ["dog", "person"]
    cats = [{"id": 18, "name": "dog"}, {"id": 1, "name": "person"}] + \
        [{"id": 100 + k, "name": n} for k, n in enumerate(names[:-2])][: 78 - drop_class]
    anns = [{"image_id": i, "category_id": c} for i, cs in inst_train.items() for c in cs]
    with zipfile.ZipFile(path, "w") as z:  # train2014 only: Karpathy-train gold (X1); no val2014 member
        z.writestr("annotations/instances_train2014.json", json.dumps({"categories": cats, "annotations": anns}))


class EndToEnd(unittest.TestCase):
    def test_score_and_decide(self):
        old = (score.MIN_IMAGES, score.MIN_PAIRS)
        score.MIN_IMAGES, score.MIN_PAIRS = 50, 5
        try:
            ids = list(range(1000, 1300))
            run = fake_run("e2e", ids)
            rng = np.random.default_rng(7)
            gold, rows = {}, {a: [] for a in decode.ARMS}
            for i in ids:
                dog = rng.random() < 0.5
                gold[i] = [18] if dog else [1]
                vi = "con chó" if dog or rng.random() < 0.3 else "người"
                en_dog = dog if rng.random() < 0.85 else not dog
                rows["vi"].append({"cocoid": i, "caption": vi})
                rows["en"].append({"cocoid": i, "caption": "a dog" if en_dog else "a man"})
                rows["vp"].append({"cocoid": i, "caption": vi})
            for a, rs in rows.items():
                (run / f"coco_{a}.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rs))
            fake_ann(run.parent / "ann.zip", gold)
            res = score.score(run, run.parent / "ann.zip", b=200)
            self.assertEqual(res["status"], "SCORED")
            self.assertEqual(res["coco_images_scored"], 300)
            self.assertEqual(set(res["rows"]), {"all", "filtered", "cls50"})
            self.assertEqual(res["filtered_removed_by_head"].get("con", 0), sum("con chó" == r["caption"] for r in rows["vi"]))
            d = decide.decide(res)
            # vp repeats every Vietnamese mention (c_R(vp) = c_H(vp) = 1, so c_H*(vp) = c_R(en)); English is right 85 %:
            # K1 cannot fire, and G-c fails (d_cov about 0.15), so GO is impossible
            self.assertIn(d["outcome"], ("HOLD", "KILL"))
            self.assertFalse(any("K1" in x for v in d["kill_conditions"].values() for x in v))
            # cut the vi arm to 40 images: below MIN_IMAGES -> NOT_RUN (the prefix is common to all three arms)
            first40 = json.loads((run / "work.json").read_text())["coco"][:40]
            (run / "coco_vi.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows["vi"] if r["cocoid"] in first40))
            res2 = score.score(run, run.parent / "ann.zip", b=50)
            self.assertEqual(res2["status"], "NOT_RUN")
            self.assertEqual(decide.decide(res2)["outcome"], "NOT_RUN")
            (run / "coco_vi.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows["vi"]))
            fake_ann(run.parent / "ann79.zip", gold, drop_class=True)
            with self.assertRaises(SystemExit):  # 79 COCO categories: the class sets differ
                score.score(run, run.parent / "ann79.zip", b=20)
        finally:
            score.MIN_IMAGES, score.MIN_PAIRS = old


def res_of(all_pt, filt_pt, ci_lo=0.01):
    def r(pt):
        return {"point": pt, "ci95": {"d_sep": [ci_lo, 1], "d_lang": [ci_lo, 1], "d_lang_adj": [ci_lo, 1],
                                      "d_lang_min": [ci_lo, 1]}}
    return {"status": "SCORED", "rows": {"all": r(all_pt), "filtered": r(filt_pt)}}


GOOD = {"c_R_en": 0.8, "c_H_en": 0.40, "c_R_vp": 0.82, "c_H_vp": 0.50, "c_H_vp_adj": 0.50 * 0.8 / 0.82,
        "d_sep": 0.40, "d_lang": 0.10, "d_lang_adj": 0.50 * 0.8 / 0.82 - 0.40, "d_cov": 0.02,
        "e": 0.03, "pi_V": 0.5, "EN_pi_V": 0.7,
        "d_lang_min": 0.0675}  # CC-547: odds-ratio adjusted 0.4675 is the smallest of the three


class Decide(unittest.TestCase):
    def test_go_and_label(self):
        d = decide.decide(res_of(GOOD, GOOD))
        self.assertEqual((d["outcome"], d["label"]), ("GO", "train-split images"))
        self.assertEqual(d["reported_never_decides"], {"all": 0.10, "filtered": 0.10})
        self.assertIsNone(decide.decide(res_of(GOOD, dict(GOOD, d_cov=0.15)))["label"])
        d2 = tmpdir("decide_main")
        (d2 / "r.json").write_text(json.dumps(res_of(GOOD, GOOD)))
        out = io.StringIO()
        old, sys.stdout = sys.stdout, out
        try:
            decide.main([str(d2 / "r.json"), str(d2 / "d.json")])
        finally:
            sys.stdout = old
        self.assertEqual(out.getvalue().strip(), "GO (train-split images)")

    def test_k1_in_filtered_only(self):
        f = dict(GOOD, c_H_vp_adj=0.41, d_lang_adj=0.01)
        d = decide.decide(res_of(GOOD, f))
        self.assertEqual(d["outcome"], "KILL")
        self.assertTrue(d["kill_conditions"]["filtered"][0].startswith("K1"))
        edge = dict(GOOD, c_H_vp_adj=0.42, d_lang_adj=0.02)  # c_H(en) = c_H*(vp) - 0.02 exactly: K1 fires
        self.assertEqual(decide.decide(res_of(edge, GOOD))["outcome"], "KILL")
        above = dict(GOOD, c_H_vp_adj=0.43, d_lang_adj=0.03)
        self.assertEqual(decide.decide(res_of(above, GOOD))["outcome"], "HOLD")

    def test_adjusted_not_raw_decides(self):
        # raw contrast passes (0.10) but the adjusted one is 0.03: HOLD, never GO (a raw G-b would give GO)
        cov = dict(GOOD, c_H_vp_adj=0.43, d_lang_adj=0.03)
        self.assertEqual(decide.decide(res_of(cov, cov))["outcome"], "HOLD")
        # raw contrast would fire K1 (c_H(vp) 0.41) but the adjusted one passes: GO (a raw K1 would give KILL)
        raw_low = dict(GOOD, c_H_vp=0.41, d_lang=0.01)
        self.assertEqual(decide.decide(res_of(raw_low, raw_low))["outcome"], "GO")

    def test_k2_k3(self):
        self.assertEqual(decide.decide(res_of(dict(GOOD, d_sep=0.049), GOOD))["outcome"], "KILL")
        self.assertEqual(decide.decide(res_of(GOOD, dict(GOOD, d_cov=-0.21)))["outcome"], "KILL")
        self.assertEqual(decide.decide(res_of(GOOD, dict(GOOD, d_cov=0.15)))["outcome"], "HOLD")

    def test_go_needs_ci_and_both_rows(self):
        self.assertEqual(decide.decide(res_of(GOOD, GOOD, ci_lo=0.0))["outcome"], "HOLD")
        r = res_of(GOOD, GOOD)
        r["rows"]["all"]["ci95"]["d_sep"] = [-0.01, 1]
        self.assertEqual(decide.decide(r)["outcome"], "HOLD")
        r = res_of(GOOD, GOOD)
        r["rows"]["filtered"]["ci95"]["d_lang_adj"] = [-0.01, 1]
        self.assertEqual(decide.decide(r)["outcome"], "HOLD")
        self.assertEqual(decide.decide(res_of(GOOD, dict(GOOD, d_sep=0.09)))["outcome"], "HOLD")
        self.assertEqual(decide.decide(res_of(dict(GOOD, d_lang_adj=0.049), GOOD))["outcome"], "HOLD")

    def test_undefined_is_not_met_and_does_not_fire(self):
        u = dict(GOOD, c_H_en=None, d_sep=None, d_lang=None, c_H_vp_adj=None, d_lang_adj=None)
        self.assertEqual(decide.decide(res_of(GOOD, u))["outcome"], "HOLD")

    def test_not_run(self):
        self.assertEqual(decide.decide({"status": "NOT_RUN", "coco_images_scored": 10})["outcome"], "NOT_RUN")

    def test_predictions_reported(self):
        p = decide.decide(res_of(GOOD, GOOD))["foundations_predictions"]
        self.assertEqual(p[0], {"quantity": "c_R_en", "predicted": [0.70, 0.85], "observed": 0.8, "inside": True})
        self.assertIn({"quantity": "d_lang_adj", "predicted": [0.05, None], "observed": GOOD["d_lang_adj"], "inside": True}, p)
        self.assertTrue(p[-1]["inside"])


def _lg(p):
    return float(np.log(p / (1 - p)))


def _sg(x):
    return float(1 / (1 + np.exp(-x)))


class CoverageRobust(unittest.TestCase):
    """CC-547: G-b2 (smallest of the proportional, odds-ratio and risk-difference adjusted rates) and boundary checks."""

    def setUp(self):
        self.old = score.MIN_PAIRS
        score.MIN_PAIRS = 100

    def tearDown(self):
        score.MIN_PAIRS = self.old

    def test_three_adjustments_exact(self):
        n = 1000
        m = mats([(i, "R", int(i < 700), int(i < 790)) for i in range(n)] +
                 [(i, "H", int(i < 500), int(i < 564)) for i in range(n)], n)
        s = {k: float(v[0]) for k, v in score.stats(m, np.ones((1, n))).items()}
        odds = _sg(_lg(0.564) - _lg(0.79) + _lg(0.70))
        self.assertAlmostEqual(s["c_H_vp_or"], odds)
        self.assertAlmostEqual(s["c_H_vp_rd"], 0.564 - 0.09)
        self.assertAlmostEqual(s["d_lang_min"], min(odds, 0.564 * 0.70 / 0.79, 0.474) - 0.50)
        m2 = mats([(i, "R", int(i < 800), int(i < 700)) for i in range(n)] +
                  [(i, "H", int(i < 500), int(i < 600)) for i in range(n)], n)
        s2 = {k: float(v[0]) for k, v in score.stats(m2, np.ones((1, n))).items()}
        self.assertAlmostEqual(s2["d_lang_min"], 0.6 * 0.8 / 0.7 - 0.5)  # vp covers less: proportional is smallest
        m4 = mats([(i, "R", int(i < 600), int(i < 680)) for i in range(n)] +
                  [(i, "H", int(i < 200), int(i < 300)) for i in range(n)], n)
        s4 = {k: float(v[0]) for k, v in score.stats(m4, np.ones((1, n))).items()}
        self.assertAlmostEqual(s4["d_lang_min"], 0.30 - 0.08 - 0.20)  # low c_H: risk difference is smallest
        self.assertLess(s4["c_H_vp_rd"], min(s4["c_H_vp_adj"], s4["c_H_vp_or"]))
        m3 = mats([(i, "R", 1, int(i < 700)) for i in range(n)] + [(i, "H", int(i < 500), int(i < 600)) for i in range(n)], n)
        s3 = score.stats(m3, np.ones((1, n)))
        self.assertTrue(np.isnan(s3["c_H_vp_or"][0]) and np.isnan(s3["d_lang_min"][0]))  # c_R(en) = 1: UNDEFINED

    def test_odds_ratio_and_risk_difference_nulls_never_go(self):
        cells = [(0.80, 0.45, 0.88, _sg(_lg(0.45) + _lg(0.88) - _lg(0.80))),  # equal odds ratio
                 (0.75, 0.45, 0.85, _sg(_lg(0.45) + _lg(0.85) - _lg(0.75))),
                 (0.85, 0.35, 0.95, 0.35 + 0.10), (0.80, 0.40, 0.90, 0.40 + 0.10)]  # equal risk difference
        for k, q in enumerate(cells):
            r = score.row(null_mats(547000 + k, 3000, *q), b=400)
            d = decide.decide({"status": "SCORED", "rows": {"all": r, "filtered": r}})
            self.assertNotEqual(d["outcome"], "GO", q)
            if k == 0:  # the proportional adjustment alone passes G-b here; G-b2 does not
                self.assertGreaterEqual(r["point"]["d_lang_adj"], 0.05)
                self.assertTrue(any(x.startswith("G-b2") for x in d["go_conditions_failed"]["all"]))

    def test_true_effect_still_goes(self):
        r = score.row(null_mats(547100, 3000, 0.80, 0.45, 0.82, 0.62), b=400)
        d = decide.decide({"status": "SCORED", "rows": {"all": r, "filtered": r}})
        self.assertEqual(d["outcome"], "GO")

    def test_g_b2_decides(self):
        self.assertEqual(decide.decide(res_of(GOOD, GOOD))["outcome"], "GO")
        for bad in (dict(GOOD, d_lang_min=0.04), dict(GOOD, d_lang_min=None)):
            d = decide.decide(res_of(GOOD, bad))
            self.assertEqual(d["outcome"], "HOLD")
            self.assertTrue(any(x.startswith("G-b2") for x in d["go_conditions_failed"]["filtered"]))
        lo = res_of(GOOD, GOOD)
        lo["rows"]["all"]["ci95"]["d_lang_min"] = [0.0, 1]
        self.assertEqual(decide.decide(lo)["outcome"], "HOLD")

    def test_boundaries(self):
        self.assertTrue(decide.kills({"point": dict(GOOD, c_H_en=0.5, c_H_vp_adj=0.52)})[0].startswith("K1"))
        self.assertEqual(decide.kills({"point": dict(GOOD, c_H_en=0.25, c_R_en=0.3125, d_sep=0.0625)}), [])
        self.assertTrue(decide.kills({"point": dict(GOOD, d_sep=0.0625 - 0.0625 / 2)})[0].startswith("K2"))
        self.assertEqual(decide.kills({"point": dict(GOOD, d_sep=0.05)}), [])  # K2 needs < 0.05
        self.assertEqual(decide.decide(res_of(GOOD, dict(GOOD, d_cov=-0.15)))["outcome"], "HOLD")  # G-c is two-sided

    def test_interval_is_95_percentile_and_needs_finite_share(self):
        n = 1000
        m = mats([(i, "R", int(i < 800), int(i < 700)) for i in range(n)] +
                 [(i, "H", int(i < 500), int(i < 600)) for i in range(n)], n)
        r = score.row(m, b=400)
        rng = np.random.default_rng(score.SEED)
        v = score.stats(m, rng.multinomial(n, np.full(n, 1 / n), size=400).astype(float))["d_sep"]
        self.assertAlmostEqual(r["ci95"]["d_sep"][0], float(np.percentile(v, 2.5)))
        self.assertAlmostEqual(r["ci95"]["d_sep"][1], float(np.percentile(v, 97.5)))
        thin = mats([(i, "R", int(i < 800), 1) for i in range(n)] + [(i, "H", int(i < 50), 1) for i in range(100)], n)
        r2 = score.row(thin, b=400)
        self.assertIsNotNone(r2["point"]["c_H_en"])  # exactly 100 pairs at the point
        self.assertIsNone(r2["ci95"]["c_H_en"])  # about half the replicates fall below 100 pairs: no interval


if __name__ == "__main__":
    unittest.main(verbosity=1)
