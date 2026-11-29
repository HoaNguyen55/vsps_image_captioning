"""Offline tests of the RELATION package on synthetic fakes. No model, image set or network is touched.

    HF_HUB_OFFLINE=1 python3 -I -B tests/test_relation.py
"""
import json
import math
import os
import random
import shutil
import sys
import tempfile
import types
import unittest
import zipfile
from pathlib import Path

for _name in ("torch", "transformers", "accelerate", "torchvision"):
    sys.modules[_name] = types.ModuleType(_name)
os.environ["HF_HUB_OFFLINE"] = "1"
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

import numpy as np  # noqa: E402

from relation import decide, geo, gpu, prep, stats  # noqa: E402

TMP = Path(tempfile.mkdtemp(prefix="rel_test_", dir=os.environ.get("REL_TMP", tempfile.gettempdir())))


def tmpdir(name):
    d = TMP / name
    d.mkdir(parents=True, exist_ok=True)
    return d


CATS = [{"id": k + 1, "name": n} for k, n in enumerate(sorted(prep.entity_vi()))]
CID = {c["name"]: c["id"] for c in CATS}


def make_inputs(d: Path, vsr: dict, boxes: dict, ktrain, size=(640, 480), split="train", folder="train2014"):
    """vsr = {split: [records]}, boxes = {image: {class: [bbox, ...]}}."""
    (d / "vsr").mkdir(exist_ok=True)
    for s in ("train", "dev", "test"):
        (d / "vsr" / f"random_{s}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in vsr.get(s, [])))
    with zipfile.ZipFile(d / "k.zip", "w") as z:
        z.writestr("dataset_coco.json", json.dumps({"images": [{"cocoid": i, "split": split} for i in ktrain]
                                                    + [{"cocoid": 999999, "split": "restval"}]}))
    anns = [{"image_id": i, "category_id": CID[c], "bbox": b, "iscrowd": 0} for i, cs in boxes.items()
            for c, bs in cs.items() for b in bs]
    imgs = [{"id": i, "width": size[0], "height": size[1]} for i in ktrain]
    with zipfile.ZipFile(d / "ann.zip", "w") as z:
        z.writestr(f"annotations/instances_{folder}.json", json.dumps({"categories": CATS, "annotations": anns, "images": imgs}))
    (d / "img").mkdir(exist_ok=True)
    for i in ktrain:
        (d / "img" / f"COCO_{folder}_{i:012d}.jpg").write_bytes(b"img%d" % i)


def rec(img, cap, rel, label):
    return {"image": f"{img:012d}.jpg", "caption": cap, "relation": rel, "label": label}


class Prep(unittest.TestCase):
    def test_six_toy_statements(self):
        d = tmpdir("prep6")
        vsr = {"train": [rec(1, "The dog is on the chair.", "on", 1), rec(1, "The dog is on the chair.", "on", 0),
                         rec(2, "The cat is left of the person.", "left of", 0),
                         rec(2, "The cat is near the person.", "near", 0),
                         rec(3, "The dog is far from the cat.", "far from", 1),
                         rec(3, "The dog is facing the cat.", "facing", 1)],
               "dev": [rec(4, "The dog is left of the dog.", "left of", 1), rec(5, "The dog is left of the cat.", "left of", 1)],
               "test": [rec(888, "The dog is left of the cat.", "left of", 1)]}
        boxes = {1: {"dog": [[0, 0, 10, 10]], "chair": [[0, 20, 10, 10]]}, 2: {"cat": [[0, 0, 5, 5]], "person": [[50, 0, 5, 5]]},
                 3: {"dog": [[0, 0, 5, 5]], "cat": [[100, 0, 5, 5]]}, 4: {"dog": [[0, 0, 5, 5]]}, 5: {"dog": [[0, 0, 1, 1]]}}
        make_inputs(d, vsr, boxes, [1, 2, 3, 4, 5])
        (d / "drop.txt").write_text("5\n")
        (d / "m0.txt").write_text("2\n5\n")
        r = prep.prep(d / "vsr", d / "k.zip", d / "drop.txt", d / "ann.zip", d / "img", d / "out", count_ids=d / "m0.txt")
        self.assertEqual(r["counts"]["counted_ids"], {"images": 1, "statements": 2})
        c = r["counts"]
        self.assertEqual((c["vsr_rows"], c["not_karpathy_train"], c["dropped_owner_ids"], c["unparsed_or_same_class"],
                          c["statements"]), (9, 1, 1, 1, 6))
        rows = [json.loads(x) for x in (d / "out" / "statements.jsonl").read_text().splitlines()]
        kept = [(x["relation"], x["label"], x["vi_reason"]) for x in rows]
        self.assertEqual(kept, [("on", 1, "kept"), ("on", 0, "false_many_to_one"), ("left of", 0, "kept"),
                                ("near", 0, "false_many_to_one"), ("far from", 1, "unmapped"), ("facing", 1, "unmapped")])
        self.assertEqual(rows[2]["q_en"], "In the image, is the cat left of the person? Answer only 'yes' or 'no'.")
        self.assertEqual(rows[2]["q_en_contra"], "In the image, is the cat right of the person? Answer only 'yes' or 'no'.")
        self.assertEqual(rows[2]["q_vi"], "Trong ảnh, con mèo có ở bên trái người không? Chỉ trả lời 'có' hoặc 'không'.")
        self.assertEqual(rows[2]["q_vi_contra"], "Trong ảnh, con mèo có ở bên phải người không? Chỉ trả lời 'có' hoặc 'không'.")
        self.assertEqual(rows[0]["q_vi"], "Trong ảnh, con chó có ở trên cái ghế không? Chỉ trả lời 'có' hoặc 'không'.")
        self.assertIsNone(rows[5]["q_en_contra"])
        self.assertEqual(rows[0]["family"], "on")
        self.assertEqual(json.loads((d / "out" / "boxes.json").read_text())["boxes"]["1"]["chair"], [[0, 20, 10, 10]])
        (d / "img" / "COCO_train2014_000000000003.jpg").unlink()
        with self.assertRaises(SystemExit):
            prep.prep(d / "vsr", d / "k.zip", d / "drop.txt", d / "ann.zip", d / "img", d / "out2")

    def test_fallback_pool_and_class_check(self):
        d = tmpdir("prepfb")
        vsr = {"test": [rec(7, "The dog is left of the cat.", "left of", 1)]}
        make_inputs(d, vsr, {7: {"dog": [[0, 0, 5, 5]], "cat": [[50, 0, 5, 5]]}}, [7], split="test", folder="val2014")
        (d / "drop.txt").write_text("")
        r = prep.prep(d / "vsr", d / "k.zip", d / "drop.txt", d / "ann.zip", d / "img", d / "out", pool="test")
        self.assertEqual((r["pool"], r["counts"]["statements"]), ("test", 1))
        with zipfile.ZipFile(d / "ann2.zip", "w") as z:
            z.writestr("annotations/instances_val2014.json", json.dumps({"categories": CATS[:79], "annotations": [], "images": []}))
        with self.assertRaises(SystemExit):
            prep.prep(d / "vsr", d / "k.zip", d / "drop.txt", d / "ann2.zip", d / "img", d / "out3", pool="test")

    def test_entity_names_and_split(self):
        ent = prep.entity_vi()
        self.assertEqual((ent["person"], ent["dining table"], ent["umbrella"], ent["cow"]), ("người", "bàn ăn", "chiếc ô", "con bò"))
        h = prep.halves(range(100))
        self.assertEqual(sum(h.values()), 50)
        self.assertEqual(h, prep.halves(reversed(range(100))))
        self.assertNotEqual(h, {i: int(i >= 50) for i in range(100)})
        f = prep.folds(range(100))
        self.assertEqual(sorted(set(f.values())), [0, 1, 2, 3, 4])


class Boxes(unittest.TestCase):
    def test_five_planted_outputs(self):
        one = parse = gpu.parse_boxes
        self.assertEqual(one('```json\n[{"bbox_2d": [10, 20, 110, 220], "label": "dog"}]\n```', 320, 240, 640, 480),
                         {"reason": "single", "boxes": [[20.0, 40.0, 200.0, 400.0]]})
        self.assertEqual(parse('[{"bbox_2d": [0,0,5,5]}, {"bbox_2d": [6,6,9,9]}]', 10, 10, 10, 10)["reason"], "multi")
        self.assertEqual(parse("[]", 10, 10, 10, 10), {"reason": "empty", "boxes": []})
        self.assertEqual(parse('[{"bbox_2d": [0, 0, 5]}', 10, 10, 10, 10)["reason"], "malformed")
        self.assertEqual(parse("There is no dog.", 10, 10, 10, 10)["reason"], "malformed")
        self.assertEqual(parse('[{"bbox_2d": [0, 0, 50, 5]}]', 10, 10, 10, 10)["reason"], "outside")
        self.assertEqual(parse('[{"bbox_2d": [5, 0, 2, 5]}]', 10, 10, 10, 10)["reason"], "outside")


class Geo(unittest.TestCase):
    A, B = [0, 0, 10, 10], [30, 0, 10, 10]  # A left of B

    def test_rules(self):
        self.assertEqual(geo.rule("left", self.A, self.B), "S")
        self.assertEqual(geo.rule("right", self.A, self.B), "C")
        self.assertEqual(geo.rule("left", self.A, [1, 0, 10, 10]), "U")  # inside the margin
        up, down = [0, 0, 10, 10], [0, 40, 10, 10]
        self.assertEqual(geo.rule("above", up, down), "S")
        self.assertEqual(geo.rule("below", up, down), "C")
        self.assertEqual(geo.rule("below", down, up), "S")
        self.assertEqual(geo.rule("on", up, down), "S")
        self.assertEqual(geo.rule("on", down, up), "U")  # no REJECTED branch for on
        self.assertEqual(geo.rule("near", up, down), "U")  # no rule for proximity

    def test_own_and_gold_states(self):
        single = {"reason": "single", "boxes": [self.A]}
        other = {"reason": "single", "boxes": [self.B]}
        self.assertEqual(geo.own_state("left", single, other), "S")
        for reason in ("empty", "multi", "malformed", "outside"):
            self.assertEqual(geo.own_state("left", {"reason": reason, "boxes": []}, other), "U")
        self.assertEqual(geo.gold_state("left", [self.A, [100, 0, 5, 5]], [self.B]), "S")  # exists
        self.assertEqual(geo.gold_state("right", [self.A], [self.B, [60, 0, 5, 5]]), "C")  # for all
        self.assertEqual(geo.gold_state("left", [], [self.B]), "U")
        self.assertEqual(geo.gold_state("right", [self.A], [self.B, [1, 0, 10, 10]]), "U")  # C and U: not for all
        two = {"reason": "multi", "boxes": [self.A, self.A]}
        self.assertEqual(geo.own_state("left", two, other), "U")

    def test_features(self):
        f = geo.features("left", [self.A], [self.B])
        self.assertEqual(f[0], 1.0)
        self.assertAlmostEqual(f[1], 3.0)
        self.assertEqual(geo.features("left", [self.A, self.A], [self.B])[:3], [0.0, 0.0, 0.0])

    def test_noise_model_recovers_planted(self):
        rng = random.Random(3)
        calls, sims = [], []
        sigma, g_rate, acc_gold = 0.10, 0.10, 0.85
        for _ in range(20000):
            gold = [100.0, 100.0, 50.0, 50.0]
            if rng.random() < g_rate:
                own = [rng.uniform(300, 500), rng.uniform(300, 500), 50.0, 50.0]
            else:
                own = [gold[0] + rng.gauss(0, sigma) * 50, gold[1] + rng.gauss(0, sigma) * 50, 50.0, 50.0]
            calls.append(({"reason": "single", "boxes": [own]}, [gold]))
        nm = geo.noise(calls)
        self.assertAlmostEqual(nm["sigma_x"], sigma, delta=0.01)
        # IoU < 0.5 also counts the jitter tail as gross: its expected share, from jitter-only boxes, is added
        tail = sum(geo.iou([100 + rng.gauss(0, sigma) * 50, 100 + rng.gauss(0, sigma) * 50, 50, 50], [100, 100, 50, 50]) < 0.5
                   for _ in range(20000)) / 20000
        self.assertAlmostEqual(nm["g_eff"], g_rate + (1 - g_rate) * tail, delta=0.01)
        # simulated statements: large true offsets, label = gold rule flipped with prob 1 - acc_gold, own sign random under a gross error
        hits = n = 0
        for _ in range(20000):
            truth = rng.random() < 0.5
            label = truth if rng.random() < acc_gold else not truth
            gross = rng.random() > (1 - nm["g_eff"]) ** 2
            own_says = (rng.random() < 0.5) if gross else truth
            hits += own_says == label
            n += 1
        self.assertAlmostEqual(geo.predicted_acc(nm["g_eff"], acc_gold), hits / n, delta=0.01)

    def test_p_geo(self):
        self.assertEqual(geo.p_geo(None, 0.1, 0.1, 0.9), 0.5)
        self.assertGreater(geo.p_geo(2.0, 0.1, 0.0, 0.9), 0.89)
        self.assertLess(geo.p_geo(-2.0, 0.1, 0.0, 0.9), 0.11)
        self.assertAlmostEqual(geo.p_geo(0.0, 0.1, 0.0, 0.9), 0.5)


class Curves(unittest.TestCase):
    def test_contra_margin(self):
        self.assertAlmostEqual(float(stats.logit(0.9) - stats.logit(0.2)), 3.584, places=3)

    def test_half_perfect_half_constant(self):
        rng = np.random.default_rng(0)
        n = 2000
        y = rng.integers(0, 2, n)
        perfect = np.arange(n) % 2 == 0
        x = np.where(perfect, y.astype(float), 0.5)
        half = rng.integers(0, 2, n)
        dr, acc, _ = stats.Curve(x, y, half, "prob").read(np.ones((1, n)))
        self.assertAlmostEqual(dr[0], 0.5, delta=0.02)
        self.assertAlmostEqual(acc[0], 1.0)

    def test_pure_noise_zero(self):
        rng = np.random.default_rng(1)
        n = 2000
        dr, acc, idx = stats.Curve(rng.random(n), rng.integers(0, 2, n), rng.integers(0, 2, n), "margin").read(np.ones((1, n)))
        self.assertEqual(dr[0], 0.0)
        self.assertTrue((idx == -1).all())

    def test_min_decided(self):
        n = 400
        k = np.arange(n)
        x = np.where(k < 58, 1.0, 0.5)  # 29 perfect items per half: one short of the 30 decided
        y = np.where(k < 58, 1, (k // 2) % 2)  # the 0.5-scored rest is half true, half false in each half
        dr, _acc, _ = stats.Curve(x, y, k % 2, "prob").read(np.ones((1, n)))
        self.assertEqual(dr[0], 0.0)
        x2 = np.where(k < 62, 1.0, 0.5)  # 31 per half: now the perfect pair qualifies
        dr2, _a, _ = stats.Curve(x2, np.where(k < 62, 1, (k // 2) % 2), k % 2, "prob").read(np.ones((1, n)))
        self.assertAlmostEqual(dr2[0], 31 / 200)

    def test_fusion_planted_label_and_folds(self):
        rng = np.random.default_rng(2)
        n = 1000
        y = rng.integers(0, 2, n)
        img = np.arange(n) // 2
        f = prep.folds(img.tolist())
        fold = np.array([f[i] for i in img])
        for k in range(5):
            self.assertFalse(set(img[fold == k]) & set(img[fold != k]))
        p = stats.oof(np.c_[y, rng.random(n)], y, fold)
        dr, acc, _ = stats.Curve(p, y, np.array([prep.halves(img.tolist())[i] for i in img]), "prob").read(np.ones((1, n)))
        self.assertEqual(dr[0], 1.0)

    def test_oof_does_not_leak(self):
        rng = np.random.default_rng(9)
        n = 200
        y = rng.integers(0, 2, n)
        X = rng.normal(size=(n, 40))
        fold = np.arange(n) % 5
        self.assertLess(stats.auroc(stats.oof(X, y, fold), y), 0.65)

    def test_paired_bootstrap_identical_zero(self):
        rng = np.random.default_rng(3)
        n = 600
        y, x, half = rng.integers(0, 2, n), rng.random(n), rng.integers(0, 2, n)
        img = np.arange(n) // 3
        a, b = stats.Curve(x, y, half, "prob"), stats.Curve(x.copy(), y, half, "prob")
        d = np.concatenate([a.read(W)[0] - b.read(W)[0] for W in stats.weights(img, n // 3, 100)])
        self.assertEqual(stats.ci(d), [0.0, 0.0])
        w1 = np.concatenate([W for W in stats.weights(img, n // 3, 100)])
        w2 = np.concatenate([W for W in stats.weights(img, n // 3, 100)])
        self.assertTrue((w1 == w2).all())

    def test_auroc(self):
        self.assertEqual(stats.auroc([0.1, 0.2, 0.8, 0.9], [0, 0, 1, 1]), 1.0)
        self.assertEqual(stats.auroc([0.5, 0.5], [0, 1]), 0.5)
        self.assertIsNone(stats.auroc([0.1], [1]))

    def test_terciles(self):
        rng = np.random.default_rng(4)
        n = 3000
        absd = rng.uniform(0.25, 3.0, n)
        img = np.arange(n)
        only_small = absd < 0.3
        r = stats.ratio_row(only_small & (rng.random(n) < 0.9), absd, np.ones(n, bool), img, n, 100)
        self.assertEqual(r["ratio"], 0.0)
        uni = rng.random(n) < 0.3
        r = stats.ratio_row(uni, absd, np.ones(n, bool), img, n, 100)
        self.assertAlmostEqual(r["ratio"], 1.0, delta=0.15)
        small = np.zeros(n, bool)
        small[np.argsort(absd)[:49]] = True
        small[np.argsort(absd)[-60:]] = True
        r = stats.ratio_row(rng.random(n) < 0.5, absd, small, img, n, 50)
        self.assertEqual(r["status"], "UNDEFINED")


class Jobs(unittest.TestCase):
    def setUp(self):
        self.d = tmpdir("jobs" + self._testMethodName)
        self.man = {}
        for i in (1, 2, 3):
            p = self.d / f"{i}.jpg"
            p.write_bytes(b"x%d" % i)
            self.man[i] = (p, gpu.sha_file(p))
        self.items = [(i, "en", f"en:{i}{j}", f"q{i}{j}") for i in (1, 2, 3) for j in range(10)]

    def test_resume_and_complete(self):
        calls = []

        def fn(path, it):
            calls.append(it)
            return {"p_yes": 0.7, "mass": 0.9, "top": "Yes"}
        out = self.d / "probe_x"
        self.assertEqual(gpu.run_job(fn, self.items, gpu.pkey, out, self.man, 1.0, "probe", clock=lambda: 0.0), 0)
        self.assertEqual(len(calls), 30)
        self.assertEqual(len(gpu.complete(out, self.items, gpu.pkey)), 30)
        with open(out / "rows.jsonl", "a") as fh:
            fh.write('{"key": "zz"}\n')
        with self.assertRaises(SystemExit):
            gpu.complete(out, self.items, gpu.pkey)

    def test_cap_stop_never_resumed_and_incomplete_unread(self):
        t = [0.0]

        def fn(path, it):
            t[0] += 1800
            return {"p_yes": 0.7, "mass": 0.9, "top": "Yes"}
        out = self.d / "probe_y"
        self.assertEqual(gpu.run_job(fn, self.items, gpu.pkey, out, self.man, 1.0, "probe", clock=lambda: t[0]), 4)
        self.assertIsNone(gpu.complete(out, self.items, gpu.pkey))
        with self.assertRaises(SystemExit):
            gpu.run_job(fn, self.items, gpu.pkey, out, self.man, 99.0, "probe", clock=lambda: 0.0)

    def test_cap_clock_survives_resume(self):
        out = self.d / "probe_c"
        out.mkdir()
        (out / "launch.json").write_text(json.dumps({"t0": -7200.0}))
        rc = gpu.run_job(lambda p, it: {"p_yes": 0.5, "mass": 1.0, "top": "Yes"}, self.items, gpu.pkey, out, self.man,
                         1.0, "probe", clock=lambda: 0.0)
        self.assertEqual(rc, 4)

    def test_smoke_rule_and_faults(self):
        out = self.d / "probe_m"
        rc = gpu.run_job(lambda p, it: {"p_yes": 0.5, "mass": 0.1, "top": "x"}, self.items, gpu.pkey, out, self.man,
                         9.0, "probe", clock=lambda: 0.0)
        self.assertEqual(rc, 2)
        out = self.d / "probe_n"
        rc = gpu.run_job(lambda p, it: {"p_yes": float("nan") if it[2] == "en:35" else 0.5, "mass": 1.0, "top": "x"},
                         self.items, gpu.pkey, out, self.man, 9.0, "probe", clock=lambda: 0.0)
        self.assertEqual(rc, 2)
        self.assertEqual(len(gpu.read_rows(out / "rows.jsonl")), 26)
        self.man[2][0].write_bytes(b"changed")
        out = self.d / "probe_s"
        rc = gpu.run_job(lambda p, it: {"p_yes": 0.5, "mass": 1.0, "top": "x"}, self.items, gpu.pkey, out, self.man,
                         9.0, "probe", clock=lambda: 0.0)
        self.assertEqual(rc, 2)

    def test_items(self):
        rows = [{"image": 5, "family": "left", "s": "dog", "o": "cat", "q_en": "a", "q_en_contra": "b", "q_vi": "c",
                 "q_vi_contra": None},
                {"image": 5, "family": "near", "s": "dog", "o": "person", "q_en": "a", "q_en_contra": None, "q_vi": None,
                 "q_vi_contra": None}]
        it = gpu.probe_items(rows)
        self.assertEqual([(x[1], x[3]) for x in it], [("en", "a"), ("en", "b"), ("vi", "c")])
        self.assertEqual(gpu.ground_items(rows), [(5, "cat"), (5, "dog")])

    def test_convention_check(self):
        gold = {"1": {"dog": [[100, 100, 200, 100]]}}
        x_abs = {"raw": '[{"bbox_2d": [50, 50, 150, 100]}]', "w_res": 320, "h_res": 240, "w": 640, "h": 480}
        self.assertTrue(gpu.convention_check([((1, "dog"), x_abs)], gold)["ok"])
        x_rel = {"raw": '[{"bbox_2d": [156, 208, 469, 417]}]', "w_res": 320, "h_res": 240, "w": 640, "h": 480}
        c = gpu.convention_check([((1, "dog"), x_rel)], gold)
        self.assertFalse(c["ok"])
        self.assertGreater(c["median_iou_relative"], 0.9)

    def test_yes_no_ids(self):
        class Tok:
            def __init__(self, table):
                self.t = table

            def encode(self, w, add_special_tokens=False):
                return [self.t[w]]

            def decode(self, ids):
                return {v: k for k, v in self.t.items()}[ids[0]]
        good = Tok({"Yes": 1, "yes": 2, " Yes": 3, " yes": 4, "No": 5, "no": 6, " No": 7, " no": 8})
        self.assertEqual(gpu.yes_no_ids(good, "en"), ([1, 2, 3, 4], [5, 6, 7, 8]))
        bad = Tok({"Yes": 1, "yes": 2, " Yes": 3, " yes": 4, "No": 5, "no": 6, " No": 7, " no": 1})
        with self.assertRaises(SystemExit):
            gpu.yes_no_ids(bad, "en")
        bad2 = Tok({"Yes": 1, "yes": 2, " Yes": 3, " yes": 4, "No": 5, "no": 6, " No": 7, " no": 9, "x": 9})
        with self.assertRaises(SystemExit):
            gpu.yes_no_ids(bad2, "en")

    def test_snapshot(self):
        d = tmpdir("snap") / "abc123"
        d.mkdir(exist_ok=True)
        (d / "f").write_bytes(b"1")
        pin = {"revision": "abc123", "files": {"f": {"kind": "sha256", "hash": gpu.sha_file(d / "f")}}}
        gpu.check_snapshot(pin, d)
        with self.assertRaises(SystemExit):
            gpu.check_snapshot(dict(pin, revision="zzz"), d)
        (d / "f").write_bytes(b"2")
        with self.assertRaises(SystemExit):
            gpu.check_snapshot(pin, d)

    def test_pins_and_settings(self):
        self.assertEqual(gpu.PINS["internvl3_8b"]["revision"][:8], "259a3b64")
        self.assertEqual(gpu.PINS["qwen25vl_7b"]["revision"][:8], "cc594898")
        self.assertEqual(gpu.PINS["vintern_1b_v3_5"]["revision"][:8], "b98f263e")
        self.assertEqual({f: v["transformers"] for f, v in gpu.FAMILIES.items()},
                         {"qwen": "4.51.3", "vintern": "4.51.3", "internvl3": "4.57.6"})
        self.assertEqual(gpu.QWEN_PIXELS, (256 * 784, 1024 * 784))


def build_run(name, n_img=240, seed=5, families=("qwen", "vintern")):
    """A synthetic run folder: statements, boxes, complete grounding and probe jobs."""
    rng = random.Random(seed)
    d = tmpdir(name)
    run = d / "run"
    run.mkdir(exist_ok=True)
    rows, boxes, man = [], {}, []
    hv, fo = prep.halves(range(n_img)), prep.folds(range(n_img))
    for i in range(n_img):
        fam = ["left", "right", "above", "below"][i % 4]
        rel = {"left": "left of", "right": "right of", "above": "above", "below": "below"}[fam]
        label = int(rng.random() < 0.5)
        dpos = rng.uniform(0.6, 3.0)
        d_claim = dpos if label else -dpos
        if rng.random() < 0.15:
            d_claim = -d_claim  # semantic gap
        b = [100.0, 100.0, 40.0, 40.0]
        dx, dy = {"left": (-d_claim, 0), "right": (d_claim, 0), "above": (0, -d_claim), "below": (0, d_claim)}[fam]
        c = [b[0] - dx * 40, b[1] - dy * 40, 40.0, 40.0]
        boxes[str(i)] = {"dog": [b], "cat": [c]}
        r = {"id": f"train:{i}", "image": i, "vsr_split": ["train", "dev", "test"][i % 3], "relation": rel, "family": fam,
             "s": "dog", "o": "cat", "label": label, "half": hv[i], "fold": fo[i]}
        r |= prep.render({"relation": rel, "label": label}, "dog", "cat", prep.entity_vi())
        rows.append(r)
        p = d / f"{i}.jpg"
        p.write_bytes(b"i%d" % i)
        man.append(f"{i}\t{p}\t{gpu.sha_file(p)}")
    (run / "statements.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    (run / "boxes.json").write_text(json.dumps({"boxes": boxes, "size": {}}))
    (run / "manifest.tsv").write_text("\n".join(man) + "\n")
    (run / "prep.json").write_text(json.dumps({"inputs": {"statements": gpu.sha_file(run / "statements.jsonl"),
                                                           "manifest": gpu.sha_file(run / "manifest.tsv")}}))
    mf = gpu.manifest(run)
    gi = gpu.ground_items(rows)

    def gfn(path, it):
        bx = boxes[str(it[0])][it[1]][0]
        if rng.random() < 0.08:
            bx = [rng.uniform(300, 500), rng.uniform(300, 500), 40, 40]
        j = [round(bx[0]), round(bx[1]), round(bx[0] + bx[2]), round(bx[1] + bx[3])]
        return {"raw": json.dumps([{"bbox_2d": j, "label": it[1]}]), "w_res": 1000, "h_res": 1000, "w": 1000, "h": 1000}
    gpu.run_job(gfn, gi, gpu.gkey, run / "ground", mf, 9.0, "ground", clock=lambda: 0.0)
    lab = {(r["image"], q): r["label"] for r in rows for q in (r["q_en"], r["q_vi"]) if q}
    con = {(r["image"], q): 1 - r["label"] for r in rows for q in (r["q_en_contra"], r["q_vi_contra"]) if q}
    for k, fam in enumerate(families):
        def pfn(path, it, k=k):
            y = lab.get((it[0], it[3]), con.get((it[0], it[3])))
            p = 1 / (1 + math.exp(-((1.2 - 0.4 * k) * (2 * y - 1) + rng.gauss(0, 1))))
            return {"p_yes": p, "mass": 0.95, "top": "x"}
        gpu.run_job(pfn, gpu.probe_items(rows), gpu.pkey, run / f"probe_{fam}", mf, 9.0, "probe", clock=lambda: 0.0)
    return run


def real_run(name, n_img=12):
    """A prepared run folder with real (tiny) JPEG images and no jobs, for driving gpu.main with stub libraries."""
    from PIL import Image
    d = tmpdir(name)
    run = d / "run"
    run.mkdir(exist_ok=True)
    rows, boxes, man = [], {}, []
    hv, fo = prep.halves(range(n_img)), prep.folds(range(n_img))
    for i in range(n_img):
        fam = ["left", "right", "above", "below"][i % 4]
        rel = {"left": "left of", "right": "right of", "above": "above", "below": "below"}[fam]
        r = {"id": f"train:{i}", "image": i, "vsr_split": "train", "family": fam, "half": hv[i], "fold": fo[i]}
        r |= prep.render({"relation": rel, "label": i % 2}, "dog", "cat", prep.entity_vi())
        rows.append(r)
        boxes[str(i)] = {"dog": [[10.0, 10.0, 50.0, 50.0]], "cat": [[200.0, 10.0, 50.0, 50.0]]}
        p = d / f"{i}.jpg"
        Image.new("RGB", (64 + 8 * i, 48)).save(p)
        man.append(f"{i}\t{p}\t{gpu.sha_file(p)}")
    (run / "statements.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    (run / "boxes.json").write_text(json.dumps({"boxes": boxes, "size": {}}))
    (run / "manifest.tsv").write_text("\n".join(man) + "\n")
    (run / "prep.json").write_text(json.dumps({"inputs": {"statements": gpu.sha_file(run / "statements.jsonl"),
                                                           "manifest": gpu.sha_file(run / "manifest.tsv")}}))
    return run


class HostPaths(unittest.TestCase):
    """gpu.main end to end with stub torch / transformers: one model load per job, smoke.json, DONE, NOT RUN."""

    def setUp(self):
        import fake_hf
        self.fake = fake_hf
        self.saved = {k: dict(v, files=dict(v["files"])) for k, v in gpu.PINS.items()}
        for v in gpu.PINS.values():
            v["files"] = {}

    def tearDown(self):
        gpu.PINS.clear()
        gpu.PINS.update(self.saved)
        for name in ("torch", "transformers"):
            sys.modules[name] = types.ModuleType(name)

    def snap(self, run, key):
        p = run.parent / "snap" / gpu.PINS[key]["revision"]
        p.mkdir(parents=True, exist_ok=True)
        return str(p)

    def test_ground_then_probes(self):
        run = real_run("host1")
        self.fake.install("4.51.3")
        self.assertEqual(gpu.main(["ground", "--run", str(run), "--snapshot", self.snap(run, "qwen25vl_7b")]), 0)
        self.assertEqual(self.fake.LOADS["model"], 1)
        sm = json.loads((run / "ground" / "smoke.json").read_text())
        self.assertTrue(sm["starts"] and sm["convention"]["ok"])
        self.assertEqual(sm["longest_image"], 11)  # the widest test image
        self.assertTrue((run / "ground" / "DONE.json").exists())
        self.fake.install("4.51.3")
        self.assertEqual(gpu.main(["probe", "--family", "qwen", "--run", str(run), "--snapshot", self.snap(run, "qwen25vl_7b")]), 0)
        self.assertEqual(self.fake.LOADS["model"], 1)
        rows = gpu.complete(run / "probe_qwen", gpu.probe_items(gpu.statements(run)), gpu.pkey)
        self.assertTrue(all(0.5 < r["p_yes"] < 1 and r["mass"] > 0.5 for r in rows))
        self.fake.install("4.51.3")
        with self.assertRaises(SystemExit):  # InternVL3 refuses the 4.51.3 environment
            gpu.main(["probe", "--family", "internvl3", "--run", str(run), "--snapshot", self.snap(run, "internvl3_8b")])
        self.fake.install("4.57.6")
        self.assertEqual(gpu.main(["probe", "--family", "internvl3", "--run", str(run), "--snapshot", self.snap(run, "internvl3_8b")]), 0)
        self.assertEqual(self.fake.LOADS["model"], 1)

    def test_not_run_when_projection_exceeds_cap(self):
        run = real_run("host2")
        self.fake.install("4.51.3")
        rc = gpu.main(["probe", "--family", "qwen", "--run", str(run), "--snapshot", self.snap(run, "qwen25vl_7b"),
                       "--cap-h", "0"])
        self.assertEqual(rc, 3)
        self.assertFalse(json.loads((run / "probe_qwen" / "smoke.json").read_text())["starts"])
        self.assertTrue((run / "probe_qwen" / "STOP.json").exists())
        self.assertFalse((run / "probe_qwen" / "rows.jsonl").exists())

    def test_wrong_snapshot_refused(self):
        run = real_run("host3")
        self.fake.install("4.51.3")
        with self.assertRaises(SystemExit):
            gpu.main(["ground", "--run", str(run), "--snapshot", str(run)])


class EndToEnd(unittest.TestCase):
    def test_noise_first_then_analyse_and_decide(self):
        old = (stats.MIN_BIN, stats.MIN_DEC)
        stats.MIN_BIN, stats.MIN_DEC = 5, 5
        try:
            run = build_run("e2e")
            with self.assertRaises(SystemExit):
                stats.analyse(run, b=20)
            npred = stats.noise_prediction(run)
            self.assertAlmostEqual(npred["noise"]["g_eff"], 0.08, delta=0.04)
            res = stats.analyse(run, b=30)
            self.assertEqual(res["status"], "SCORED")
            self.assertEqual(res["verifiers"], {"qwen": "RUN", "vintern": "RUN", "internvl3": "NOT RUN"})
            self.assertEqual(res["stronger"], "qwen")
            r = res["by_verifier"]["qwen"]["en"]
            self.assertEqual(set(r["DR85"]), {"W1", "fusion", "geo_only", "fusion_gold", "fusion_pgeo"})
            self.assertTrue(0 <= r["DR85"]["fusion"] <= 1)
            self.assertGreater(r["DR85"]["fusion_gold"], 0.3)
            self.assertIn("vi", res["by_verifier"]["qwen"])
            d = decide.decide(res)
            self.assertIn(d["outcome"], ("GO", "KILL", "INCONCLUSIVE"))
            self.assertIn("InternVL3-8B NOT RUN; G4 read on the verifiers that ran", d["notes"])
            (run / "noise_prediction.json").write_text("{}")
            with self.assertRaises(SystemExit):
                stats.analyse(run, b=10)
        finally:
            stats.MIN_BIN, stats.MIN_DEC = old

    def test_not_run_without_grounding(self):
        run = build_run("e2e_ng", n_img=40, families=("qwen",))
        shutil.rmtree(run / "ground")
        with self.assertRaises(SystemExit):
            stats.noise_prediction(run)


def vrow(H=0.08, H_lo=0.02, H_geo=0.05, Hg_lo=0.01, w1=0.6, fus=0.68, acc_w=0.86, acc_f=0.86, share=0.3, cacc=0.85,
         t_ratio=0.9, t_status="DEFINED", pg=(-0.01, 0.01)):
    return {"H": H, "H_ci95": [H_lo, 0.2], "H_geo": H_geo, "H_geo_ci95": [Hg_lo, 0.2],
            "DR85": {"W1": w1, "fusion": fus}, "ACC85": {"W1": acc_w, "fusion": acc_f},
            "complementarity": {"R_own": {"share_decided_correctly": share, "acc_among_decisions": cacc}},
            "tercile_W1": {"ratio": t_ratio, "status": t_status}, "pgeo_minus_fusion": 0.0, "pgeo_minus_fusion_ci95": list(pg)}


def result(strong=None, other=None, d2=0.01, gold_ratio=0.4, internvl3="RUN"):
    strong, other = strong or {}, other or {}
    return {"status": "SCORED", "stronger": "qwen", "verifiers": {"qwen": "RUN", "vintern": "RUN", "internvl3": internvl3},
            "by_verifier": {"qwen": {lang: vrow(**strong) for lang in ("en", "vi")},
                            "vintern": {lang: vrow(**other) for lang in ("en", "vi")}},
            "d2": {"diff": d2},
            "terciles": {lang: {"R_gold": {"ratio": gold_ratio, "status": "DEFINED"},
                                "noise_model_by_tercile": [{"within_3": True}] * 3} for lang in ("en", "vi")}}


class Decide(unittest.TestCase):
    def test_go(self):
        d = decide.decide(result())
        self.assertEqual(d["outcome"], "GO")
        self.assertTrue(d["noise_cal"]["holds"])

    def test_kills(self):
        for kw, word in ((dict(H_lo=-0.01), "G1"), (dict(w1=0.86), "G2"), (dict(H_geo=0.0, Hg_lo=-0.02), "G5"),
                         (dict(acc_f=0.84), "G6"), (dict(H=0.04, H_lo=0.01), "G1"), (dict(H=0.02, H_lo=0.001), "pivot"), (dict(t_ratio=0.35), "d1")):
            d = decide.decide(result(strong=kw))
            self.assertEqual(d["outcome"], "KILL", kw)
            self.assertTrue(any(k.startswith(word) for k in d["kill"]), (kw, d["kill"]))
        self.assertEqual(decide.decide(result(d2=0.06))["outcome"], "KILL")
        self.assertEqual(decide.decide(result(gold_ratio=0.85))["outcome"], "KILL")

    def test_no_verifier_reaches(self):
        z = dict(w1=0.0, fus=0.0)
        d = decide.decide(result(strong=z, other=z))
        self.assertTrue(any("no verifier reaches" in k for k in d["kill"]))

    def test_inconclusive(self):
        self.assertEqual(decide.decide(result(strong=dict(share=0.1)))["outcome"], "INCONCLUSIVE")
        self.assertEqual(decide.decide(result(strong=dict(cacc=0.79)))["outcome"], "INCONCLUSIVE")
        self.assertEqual(decide.decide(result(other=dict(H=0.04)))["outcome"], "INCONCLUSIVE")
        self.assertEqual(decide.decide(result(strong=dict(t_status="UNDEFINED", t_ratio=None)))["outcome"], "INCONCLUSIVE")

    def test_internvl3_not_run_g4_on_vintern(self):
        r = result(internvl3="NOT RUN")
        d = decide.decide(r)
        self.assertEqual(d["outcome"], "INCONCLUSIVE")  # CC-545 B01: no GO without InternVL3
        self.assertTrue(d["notes"])
        self.assertTrue(any("InternVL3-8B NOT RUN" in x for x in d["inconclusive"]))
        self.assertEqual(decide.decide(result())["outcome"], "GO")
        r["by_verifier"].pop("vintern")
        self.assertEqual(decide.decide(r)["outcome"], "INCONCLUSIVE")

    def test_not_run(self):
        self.assertEqual(decide.decide({"status": "NOT_RUN"})["outcome"], "NOT_RUN")

    def test_fallback_pool_never_go(self):
        r = result()
        r["pool"] = "test"
        d = decide.decide(r)
        self.assertEqual(d["outcome"], "MEASUREMENT_ONLY")
        self.assertIn("GO", d["notes"][-1])

    def test_noise_cal_fails_outside_margin(self):
        self.assertFalse(decide.decide(result(strong=dict(pg=(-0.04, 0.01))))["noise_cal"]["holds"])


if __name__ == "__main__":
    unittest.main(verbosity=1)
