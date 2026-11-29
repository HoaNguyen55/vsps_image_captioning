"""O31 self-tests: synthetic fixtures only (no dataset caption, no image). Run: run_tests.sh.

The package is imported from $O31_SRC (default ./src) so mutants.py can point it at a mutated copy.
"""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import math
import os
import random
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, os.environ.get("O31_SRC", str(HERE / "src")))

import numpy as np  # noqa: E402

from o31 import REPO, REUSED, decode, extract, gate, metrics, no_forbidden, overlap, probe, repo, store, train, verify  # noqa: E402
from o31 import a8, points, t4, vcoco  # noqa: E402  PKG1 (ERRATUM_O31_4, ERRATUM_O31_5)
from o31.verify import REJECTED, SUPPORTED, UNCERTAIN  # noqa: E402

V, I = ("vintern",), ("vintern", "internvl3")
VIN = "5CD-AI/Vintern-1B-v3_5"  # the model string recorded in the stage-1 records (erratum E3)


# ------------------------------------------------------------------ verify
def test_grid_30_points():
    g = verify.grid()
    assert len(g) == 30 and len(set(g)) == 30 and all(r < a for a, r, _ in g)
    assert {f for *_, f in g} == {V, I}


def test_score_and_nan():
    assert abs(verify.score(0.3, 0.1) - 0.75) < 1e-12 and math.isnan(verify.score(0.0, 0.0))


def test_smoke_rule():
    assert verify.smoke_ok([0.5] * 20) and not verify.smoke_ok([0.49] * 20)
    assert not verify.smoke_ok([0.9] * 19)
    assert verify.smoke_ok([0.9] * 10 + [0.1] * 9 + [0.9] + [0.0] * 30)  # only the first 20 count


def test_combine_any_yes_supports():
    assert verify.combine({"vintern": 0.05, "internvl3": 0.95}, I, 0.7, 0.2) == SUPPORTED
    assert verify.combine({"vintern": 0.5, "internvl3": 0.5}, I, 0.7, 0.2) == UNCERTAIN


def test_combine_reject_needs_all_families():
    assert verify.combine({"vintern": 0.05, "internvl3": 0.5}, I, 0.7, 0.2) == UNCERTAIN
    assert verify.combine({"vintern": 0.05, "internvl3": 0.1}, I, 0.7, 0.2) == REJECTED
    assert verify.combine({"vintern": 0.05}, V, 0.7, 0.2) == REJECTED


def test_combine_missing_or_nan_blocks_reject():
    assert verify.combine({"vintern": 0.01}, I, 0.7, 0.2) == UNCERTAIN
    assert verify.combine({"vintern": 0.01, "internvl3": float("nan")}, I, 0.7, 0.2) == UNCERTAIN
    assert verify.combine({}, V, 0.7, 0.2) == UNCERTAIN


def test_combine_thresholds_inclusive():
    assert verify.combine({"vintern": 0.7}, V, 0.7, 0.2) == SUPPORTED
    assert verify.combine({"vintern": 0.2}, V, 0.7, 0.2) == REJECTED


def test_combine_spatial_always_uncertain():
    assert verify.combine({"vintern": 0.99}, V, 0.5, 0.1, "spatial_relation") == UNCERTAIN
    assert verify.combine({"vintern": 0.01}, V, 0.5, 0.1, "spatial_relation") == UNCERTAIN


def test_combine_tau_order_enforced():
    for a, r in ((0.5, 0.5), (0.3, 0.5)):
        try:
            verify.combine({"vintern": 0.4}, V, a, r)
        except ValueError:
            continue
        raise AssertionError("tau_rej >= tau_acc accepted")


def test_combine_equals_max_rule_when_all_present():
    rng = random.Random(1)
    for _ in range(2000):
        s = {"vintern": rng.random(), "internvl3": rng.random()}
        a, r, _f = rng.choice(verify.grid()[15:])
        mx = max(s.values())
        want = SUPPORTED if mx >= a else REJECTED if mx <= r else UNCERTAIN
        assert verify.combine(s, I, a, r) == want


def _rec():
    def p(pid, typ, q, st="SUPPORTED"):
        ev = {"probes": [{"model": VIN, "question_vi": q}, {"model": VIN, "question_vi": q + " không"},
                         {"model": "Qwen/Qwen2.5-VL-7B-Instruct", "question_vi": "khác?"}]} if q else {}
        return {"id": pid, "type": typ, "text_vi": "x", "evidence": ev, "verification": {"status": st}}
    return {"image_id": "1", "propositions": [p("P1", "entity", "Có con chó không?"),
                                              p("P2", "spatial_relation", "Cái ghế ở bên trái?"),
                                              p("P3", "entity", None, "REJECTED"),
                                              p("P4", "entity", None, "SUPPORTED")]}


def test_apply_states_keys_and_copy():
    rec = _rec()
    tab = {"vintern": {verify.qkey("Có con chó không?"): 0.1, verify.qkey("Cái ghế ở bên trái?"): 0.99}}
    out, n = verify.apply_states(rec, tab, V, 0.7, 0.2)
    # E3: no Q+ -> the recorded status stays (P3 REJECTED, P4 SUPPORTED, the latter flagged for a FAULT)
    assert [p["verification"]["status"] for p in out["propositions"]] == [REJECTED, UNCERTAIN, REJECTED, SUPPORTED]
    assert n["no_q"] == 2 and n["no_q_not_rejected"] == 1 and n["miss"] == 0
    assert rec["propositions"][0]["verification"]["status"] == SUPPORTED
    assert verify.affirmative_key(rec["propositions"][0]) == "có con chó không"
    assert verify.affirmative_key({"evidence": {"probes": [{"model": "vintern-1b", "question_vi": "Có chó?"}]}}) is None


def test_fair_model_is_the_e1b_constant():
    import ast
    src = (REPO / "scripts/vsps_j_m0/m0.py").read_text(encoding="utf-8")
    node = next(n for n in ast.walk(ast.parse(src)) if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == "MODEL" for t in n.targets))
    model = ast.literal_eval(node.value)
    assert verify.FAIR_MODEL == model["repo"] == VIN


# ------------------------------------------------------------------ extract
def test_terms_equal_repo_loader():
    repo()
    import score_coco_probe as sc
    assert extract.load_terms() == sc.load_vi_terms()


def test_mentions_order_and_set():
    cap = "Một con chó nằm cạnh chiếc ô tô, phía sau có một người đứng."
    assert extract.ordered_classes(cap) == ["dog", "car", "person"]
    props = extract.entity_propositions(cap)
    assert [p["order"] for p in props] == [0, 1, 2] and all(p["type"] == "entity" for p in props)


def test_mentions_consumption():
    assert extract.ordered_classes("Chiếc ô tô đỏ.") == ["car"]  # not also bowl (tô)
    assert "chair" not in extract.ordered_classes("Một chiếc ghế dài.")


def test_en_classes_consume_phrases():
    assert extract.en_classes("Robot man juggles one hot dog upward.") == {"person", "hot dog"}
    assert extract.en_classes("Frozen hot dog versus purple dog.") == {"hot dog", "dog"}


def test_mentions_random_equivalence():
    repo()
    import score_coco_probe as sc
    terms = [t for t, _ in extract.load_terms()]
    rng = random.Random(7)
    for _ in range(300):
        cap = " ".join(rng.choice(["Có", "một", "và", "cạnh", ",", "đang", "trên"]) + " " + rng.choice(terms)
                       for _ in range(rng.randint(1, 6)))
        ms = extract.mentions(cap, check=False)
        assert {m["cls"] for m in ms} == sc.vi_objects(cap, extract.load_terms())
        assert [m["start"] for m in ms] == sorted(m["start"] for m in ms)


# ------------------------------------------------------------------ store
def test_budget_clip_ceil():
    assert [store.budget(n) for n in (0, 1, 3, 4, 7, 9, 10, 20)] == [5, 5, 5, 6, 11, 14, 15, 15]


def test_n_supp_entities():
    def p(pid, eid, typ="entity", st="SUPPORTED"):
        return {"id": pid, "type": typ, "subject": {"entity_id": eid}, "verification": {"status": st}}
    rec = {"propositions": [p("a", "e1"), p("b", "e1"), p("c", "e2"), p("d", "e3", st="UNCERTAIN"),
                            p("e", "e4", typ="attribute"), {"id": "f", "type": "entity", "verification": {"status": "SUPPORTED"}}]}
    assert store.n_supp_entities(rec) == 3


def test_variant_b_logic():
    from collections import Counter
    c = Counter()
    sft = {"response": "A", "n_uncertain": 2}
    assert store.variant_b(sft, [{"pair_type": "A>B_x", "rejected": "B"}], c)["response"] == "B"
    assert store.variant_b(sft, [{"pair_type": "B>C_x", "chosen": "B2"}], c)["response"] == "B2"
    assert store.variant_b(sft, [], c) is None
    assert store.variant_b({"response": "A", "n_uncertain": 0}, [], c)["variant_detailed"] == "B_equals_A"


def test_rebuild_passes_budget():
    seen = []

    def fake(rec, b):
        seen.append(b)
        return {"prompt": store.DETAILED_MARK + ".", "response": f"b{b}", "image_id": rec["image_id"], "n_uncertain": 0}, None, []
    sup = {"type": "entity", "verification": {"status": "SUPPORTED"}}
    recs = [{"image_id": str(i), "propositions": [dict(sup, id=f"p{j}", subject={"entity_id": f"e{j}"}) for j in range(n)]}
            for i, n in enumerate((0, 2, 8))]
    rows, rep = store.rebuild(recs, scaled=True, build=fake)
    assert seen == [5, 12] and rep["counts"]["skipped_too_few_supported"] == 1 and len(rows) == 2
    seen.clear()
    store.rebuild(recs, scaled=False, build=fake)
    assert seen == [9, 9]


def _fair_rec(heads):
    def ent(eid, cat):
        return {"id": eid, "category_vi": cat, "number": {"value": 1},
                "gender": {"value": "khong_xac_dinh", "evidence": "not_determinable"}}
    return {"image_id": "7", "file_name": "x.jpg", "entities": [ent(f"e{i}", h) for i, h in enumerate(heads)],
            "propositions": [{"id": f"P{i}", "type": "entity", "subject": {"entity_id": f"e{i}"},
                              "predicate": {"lemma_vi": "có"}, "text_vi": f"một {h}",
                              "verification": {"status": "SUPPORTED"}} for i, h in enumerate(heads)]}


def test_rebuild_real_fair_builder_budget_reaches_selector():
    repo()
    from rescap.chair import objects_in
    rec = _fair_rec(["chó", "xe đạp", "ghế", "ô tô", "cây", "mèo", "bàn", "xe máy", "cái ô", "con ngựa", "quả bóng", "tivi"])
    build = store.fair_builder()
    n = {b: len(set(objects_in(build(rec, b)[0]["response"]))) for b in (5, 15)}
    assert n[5] < n[15], n
    rows, rep = store.rebuild([rec], scaled=True)
    assert rep["budgets"] == {"7": 15} and len(store.detailed_captions(rows)) == 1


def test_rebuild_does_not_mutate_caller():
    def mutating(rec, b):
        rec["propositions"][0]["text_vi"] = "changed"
        return None, None, []
    rec = _fair_rec(["chó"])
    before = json.dumps(rec, sort_keys=True)
    store.rebuild([rec], scaled=True, build=mutating)
    assert json.dumps(rec, sort_keys=True) == before


# ------------------------------------------------------------------ gate
def test_funnel_micro_precision_macro_recall():
    g = {"a", "b"}
    r = gate.funnel([(g, {"a", "x", "y"}), ({"c", "d", "e", "f"}, {"c", "d", "e", "f"}), (set(), {"z"})])
    assert r["n"] == 2 and abs(r["P"] - 100 * 5 / 7) < 1e-9 and abs(r["R"] - 100 * (0.5 + 1) / 2) < 1e-9


def test_funnel_matches_recall_funnel_script():
    repo()
    refs = [["Chó tím cãi nhau với mèo bạc.", "Ba chó lùn."], ["Xe máy hồng bay dọc đường mây tím.", "Người khổng lồ ôm xe máy."],
            ["Bàn đá biết hát."], ["Bầu trời kẻ sọc vuông."]]
    caps = {"0": "Chó tím ngủ cạnh ghế bay.", "1": "Xe máy hồng chở người khổng lồ.", "2": "Bàn đá hát."}
    with tempfile.TemporaryDirectory() as d:
        rd = Path(d) / "rec"
        rd.mkdir()
        recs = []
        for i, rr in enumerate(refs):
            rec = {"image_id": str(i), "reference_captions": rr, "selected_ids": [], "propositions": []}
            recs.append(rec)
            (rd / f"{i}.json").write_text(json.dumps(rec, ensure_ascii=False), encoding="utf-8")
        sft = Path(d) / "sft.jsonl"
        sft.write_text("".join(json.dumps({"image_id": k, "prompt": "Mô tả chi tiết bức ảnh này bằng tiếng Việt.",
                                           "response": v}, ensure_ascii=False) + "\n" for k, v in caps.items()),
                       encoding="utf-8")
        out = subprocess.run([sys.executable, "-I", "-B", str(REPO / "scripts/recall_funnel.py"), "--in", str(rd),
                              "--sft", str(sft)], capture_output=True, text=True, check=True).stdout
    line = next(x for x in out.splitlines() if x.startswith("sft_caption"))
    p, r = map(float, re.findall(r"[PR]=\s*([\d.]+)", line))
    mine = gate.store_funnel(recs, caps)
    assert (round(mine["P"], 1), round(mine["R"], 1)) == (p, r), (mine, line)


def test_choose_opstar_floor_and_tie():
    s1 = {"P": 42.0, "R": 36.0}
    pts = [{"op": 0, "P": 39.9, "R": 60.0}, {"op": 1, "P": 40.0, "R": 48.0}, {"op": 2, "P": 41.0, "R": 48.0},
           {"op": 3, "P": 45.0, "R": 40.0}]
    d = gate.choose(pts, s1)
    assert d["P_floor"] == 40.0 and d["op_star"]["op"] == 2 and d["pass"]


def test_choose_pass_boundary_and_infeasible():
    s1 = {"P": 42.0, "R": 36.0}
    assert gate.choose([{"op": 0, "P": 42.0, "R": 47.1}], s1)["pass"]
    assert not gate.choose([{"op": 0, "P": 42.0, "R": 47.09}], s1)["pass"]
    d = gate.choose([{"op": 0, "P": 30.0, "R": 90.0}], s1)
    assert not d["pass"] and d["op_star"] is None


def test_op_mid_over_all_points():
    s1 = {"P": 42.0, "R": 36.0}
    pts = [{"op": 0, "P": 41, "R": 50.0}, {"op": 1, "P": 43, "R": 42.0}, {"op": 2, "P": 44, "R": 44.5},
           {"op": 3, "P": 45, "R": 43.4}, {"op": 4, "P": 30, "R": 43.0}]
    d = gate.choose(pts, s1)
    assert d["mid_target_R"] == 43.0 and d["op_mid"]["op"] == 4  # infeasible (P 30 < 40) but nearest: E7


def test_load_table_first_occurrence():
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "probes.jsonl"
        f.write_text("".join(json.dumps(r) + "\n" for r in (
            {"image": "a.jpg", "q": "k1", "p_yes": 0.9}, {"image": "a.jpg", "q": "k1", "p_yes": 0.1},
            {"image": "b.jpg", "q": "k1", "p_yes": 0.4})), encoding="utf-8")
        t = gate.load_table(f)
    assert t == {"a.jpg": {"k1": 0.9}, "b.jpg": {"k1": 0.4}}


def _gendered(pid, eid, st):
    """A gendered entity proposition with unanimous K=5 evidence (person_uncap criteria 1-4 when UNCERTAIN)."""
    return {"id": pid, "type": "entity", "subject": {"entity_id": eid, "text_vi": "một người phụ nữ"},
            "predicate": {"lemma_vi": "có"}, "text_vi": "một người phụ nữ", "verification": {"status": st},
            "evidence": {"probes": [{"model": VIN, "question_vi": "Trong ảnh có người phụ nữ không?", "polarity": "affirms",
                                     "samples": ["Có."] * 5},
                                    {"model": VIN, "question_vi": "Trong ảnh không có người phụ nữ phải không?",
                                     "polarity": "refutes", "samples": ["Không."] * 5}],
                         "visual_grounding": {"grounding_score": 0.95}, "external_knowledge": {"inference_type": "none"}}}


def _k0_records():
    heads, gold = ["chó", "mèo", "xe máy", "bàn", "ghế", "ô tô", "con ngựa"], ["chó", "mèo", "xe máy"]
    recs, tab = [], {}
    for i in range(4):
        r = _fair_rec(heads)
        r.update(image_id=str(i), file_name=f"{i}.jpg", reference_captions=[f"Một {g} ở đây." for g in gold])
        for j, p in enumerate(r["propositions"]):
            q = f"Trong ảnh có {heads[j]} không?"
            p["evidence"] = {"probes": [{"model": VIN, "question_vi": q}]}
            p["verification"]["status"] = "SUPPORTED" if j < 2 else "UNCERTAIN"
            tab.setdefault(r["file_name"], {})[verify.qkey(q)] = 0.95 if heads[j] in gold else 0.6
        r["entities"].append({"id": "w", "category_vi": "phụ nữ", "number": {"value": 1},
                              "gender": {"value": "nu", "evidence": "visible"}})
        r["propositions"].append(_gendered("PW", "w", "UNCERTAIN"))
        tab[r["file_name"]][verify.qkey("Trong ảnh có người phụ nữ không?")] = 0.45  # UNCERTAIN at every point
        r["propositions"].append({"id": "PR", "type": "entity", "subject": {"entity_id": "e3"}, "text_vi": "một bàn",
                                  "predicate": {"lemma_vi": "có"}, "verification": {"status": "REJECTED"}})
        recs.append(r)
    return recs, tab


def test_k0_driver_end_to_end():
    recs, tab = _k0_records()
    raw = json.dumps(recs, sort_keys=True)
    res = gate.run_k0(recs, {"vintern": tab})
    assert json.dumps(recs, sort_keys=True) == raw
    assert len(res["points"]) == 15 and len(res["skipped"]) == 15 and not res["complete"] and res["decision"] is None
    d = res["preview_no_verdict"]
    lo = [p for p in res["points"] if p["op"][0] <= 0.6]
    assert all(p["P"] < d["P_floor"] for p in lo), (lo, d)  # every head supported: precision falls below the floor
    assert d["op_star"]["op"][0] >= 0.7 and d["op_star"]["R"] > res["s1"]["R"] and d["pass"], (d, res["s1"])
    # S1 = recorded statuses (chó, mèo of 3 gold) -> uncap -> B 9; the uncapped person adds no lexicon gold
    assert abs(res["s1"]["R"] - 200 / 3) < 1e-9, res["s1"]
    # E4: person_uncap runs in BOTH arms and flips the gendered UNCERTAIN in every record
    assert res["s1"]["uncap"]["uncapped"] == 4 and all(p["uncap"]["uncapped"] == 4 for p in res["points"])
    assert all(p["states"]["no_q"] == 4 and p["states"]["no_q_not_rejected"] == 0 for p in res["points"])
    assert all(len(p["sft_sha256"]) == 64 for p in res["points"] + [res["s1"]])
    assert "Trong" not in json.dumps(res, ensure_ascii=False)  # numbers only, no caption text
    bad = json.loads(raw)
    bad[0]["propositions"][-1]["verification"]["status"] = "SUPPORTED"  # no Q+ and not REJECTED
    for case, b, t in (("missing Q+ score", recs, {k: dict(v) for k, v in tab.items()}), ("no-Q+ not rejected", bad, tab)):
        if case == "missing Q+ score":
            t["0.jpg"].pop(next(iter(t["0.jpg"])))
        try:
            gate.run_k0(b, {"vintern": t})
        except SystemExit as e:
            assert "FAULT" in str(e)
        else:
            raise AssertionError(f"{case} accepted")


def test_k0_launcher_isolated_with_stores_and_exclude():
    recs, tab = _k0_records()
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        (d / "rec").mkdir()
        for r in recs:
            (d / "rec" / f"{r['image_id']}.json").write_text(json.dumps(r, ensure_ascii=False), encoding="utf-8")
        (d / "rec" / "_report_shard0.json").write_text("{}", encoding="utf-8")  # generate_stage1 side file: skipped
        rows = [{"image": im, "q": q, "p_yes": v} for im, t in tab.items() for q, v in t.items()]
        (d / "probes.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in rows if x["image"] != "2.jpg"),
                                        encoding="utf-8")
        (d / "g1.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in rows if x["image"] == "2.jpg"),
                                    encoding="utf-8")
        (d / "excl.txt").write_text("3.jpg\n", encoding="utf-8")
        cmd = [sys.executable, "-I", "-B", str(HERE / "k0.py"), "--records", str(d / "rec"), "--table",
               f"vintern={d / 'probes.jsonl'}", "--table", f"vintern={d / 'g1.jsonl'}", "--exclude", str(d / "excl.txt"), "--store-dir", str(d / "stores"),
               "--out", str(d / "k0.json")]
        env = {**os.environ, "O31_SRC": os.environ.get("O31_SRC", str(HERE / "src"))}
        r = subprocess.run(cmd, capture_output=True, text=True, env=env, cwd=d)
        assert r.returncode == 0, r.stderr[-2000:]
        res = json.loads((d / "k0.json").read_text(encoding="utf-8"))
        assert res["inputs"]["n_records"] == 3 and res["inputs"]["n_excluded"] == 1
        assert res["inputs"]["tables"]["vintern"] == [hashlib.sha256((d / f).read_bytes()).hexdigest()
                                                      for f in ("probes.jsonl", "g1.jsonl")]
        assert res["decision"] is None and res["preview_no_verdict"] is not None and len(res["points"]) == 15
        for arm in [res["s1"]] + res["points"]:
            f = d / "stores" / arm["store"] / "sft.jsonl"
            assert hashlib.sha256(f.read_bytes()).hexdigest() == arm["sft_sha256"]
        assert "Trong" not in (d / "k0.json").read_text(encoding="utf-8")


def test_uncap_equals_person_uncap_script():
    recs = []
    for i, st in enumerate(("UNCERTAIN", "SUPPORTED", "REJECTED")):
        r = _fair_rec(["chó"])
        r.update(image_id=str(i), file_name=f"{i}.jpg")
        r["entities"].append({"id": "w", "category_vi": "phụ nữ", "number": {"value": 1}, "gender": {"value": "nu"}})
        r["propositions"].append(_gendered("PW", "w", st))
        recs.append(r)
    got, stats = store.uncap(recs)
    assert stats["uncapped"] == 1 and got[0]["propositions"][-1]["verification"]["status"] == SUPPORTED
    with tempfile.TemporaryDirectory() as d:
        src, dst = Path(d) / "in", Path(d) / "out"
        src.mkdir()
        for i, r in enumerate(recs):
            (src / f"{i:07d}.json").write_text(json.dumps(r, ensure_ascii=False), encoding="utf-8")
        subprocess.run([sys.executable, "-I", "-B", str(REPO / "scripts/person_uncap.py"), "--in", str(src),
                        "--out", str(dst)], capture_output=True, check=True)
        want = [json.loads((dst / f"{i:07d}.json").read_text(encoding="utf-8")) for i in range(len(recs))]
    assert got == want
    try:
        store.uncap(got)
    except SystemExit as e:
        assert "gender_uncap" in str(e)
    else:
        raise AssertionError("already-uncapped input accepted")


# ------------------------------------------------------------------ metrics
def test_counts_aggregate_ratio_of_sums():
    rows = [metrics.counts({"a"}, {"a", "b", "c", "d"}), metrics.counts({"x", "y"}, {"y"})]
    a = metrics.aggregate(rows)
    assert abs(a["R"] - 40.0) < 1e-9 and a["h"] == 0.5 and abs(a["CHAIR_i"] - 100 / 3) < 1e-9 and a["CHAIR_s"] == 50.0
    assert rows[0] == {"m": 1, "tp": 1, "fp": 0, "fn": 3, "g": 4}


def test_statistics_exact():
    S = {"n": 10.0, "tp_S0": 6.0, "g_S0": 10.0, "fp_S0": 4.5, "tp_S1": 4.0, "g_S1": 10.0, "fp_S1": 1.7,
         "tp_S2": 5.5, "g_S2": 10.0, "fp_S2": 2.0, "cmp_x": 7.0, "cmp_y": 6.0, "cmp_k": 10.0,
         "pr_n": 20.0, "pr_o": 17.0, "pr_f": 12.0, "ab_n": 10.0, "ab_o": 3.0, "ab_f": 2.0}
    st = metrics.statistics_of(S)
    want = {"vi.dR21": 15.0, "vi.gap01": 20.0, "vi.rho": 0.75, "vi.D": 0.03 - 0.25 * 0.28, "H3.d": 10.0,
            "H4.dRT": 25.0, "H4.dFA": 10.0}
    assert all(abs(st[k] - v) < 1e-9 for k, v in want.items()), st
    assert np.isnan(metrics.statistics_of({**S, "g_S1": 0.0})["vi.dR21"])


def test_cmp_counts_order():
    g = {"dog", "car"}
    assert metrics.cmp_counts(["cat", "dog", "car", "dog"], ["car"], g) == (0, 1, 1)
    assert metrics.cmp_counts(["dog", "cat", "car"], ["car", "bus"], g) == (1, 1, 2)
    assert metrics.cmp_counts([], ["car"], g) == (0, 0, 0)


def test_cmp_score_k0_counted():
    r = metrics.cmp_score(np.array([1, 0, 2]), np.array([2, 0, 2]))
    assert r == {"CMP": 75.0, "n_used": 2, "n_k0": 1}


def test_index_chunks_equal_one_draw():
    full = np.random.default_rng(5).integers(0, 37, size=(23, 37))
    ch = np.concatenate(list(metrics.index_chunks(37, 23, 5, chunk=4)))
    assert (full == ch).all()


def test_p_null_inclusive_and_nan():
    rep = np.array([-2.0, -1.0, 0.0, np.nan])
    assert metrics.p_null(rep, -2.0, "le") == (1 + 1 + 1) / 5
    assert metrics.p_null(rep, 0.0, "ge") == (1 + 1 + 1) / 5


def test_holm_cummax():
    adj = metrics.holm({"H3": 0.01, "H4": 0.012, "H5a": 0.04, "H5b": 0.045})
    # raw scaled: 0.04, 0.036, 0.08, 0.045 -> step-down cumulative max: 0.04, 0.04, 0.08, 0.08
    assert all(abs(adj[k] - v) < 1e-12 for k, v in {"H3": 0.04, "H4": 0.04, "H5a": 0.08, "H5b": 0.08}.items()), adj


def _cols(n, r0, r1, r2, h0, h1, h2, rng):
    """Synthetic per-image columns: |G| = 4, tp ~ Binomial(4, r), fp ~ Poisson(h)."""
    c = {}
    for k, r, h in (("S0", r0, h0), ("S1", r1, h1), ("S2", r2, h2), ("e0", r0, h0), ("e1", r1, h1), ("e2", r2, h2)):
        c[f"g_{k}"] = np.full(n, 4.0)
        c[f"tp_{k}"] = rng.binomial(4, r, n).astype(float)
        c[f"fp_{k}"] = rng.poisson(h, n).astype(float)
    return c


def test_primary_pass_fail_not_identified():
    rng = np.random.default_rng(0)
    pt, rp = metrics.bootstrap(_cols(800, 0.6, 0.4, 0.55, 0.45, 0.17, 0.10, rng), b=400, seed=1)
    assert metrics.primary(pt, rp)["primary"] == "PASS"
    pt, rp = metrics.bootstrap(_cols(800, 0.6, 0.4, 0.55, 0.45, 0.17, 0.60, rng), b=400, seed=1)
    assert metrics.primary(pt, rp)["H2"] == "FAIL"
    pt, rp = metrics.bootstrap(_cols(800, 0.41, 0.4, 0.55, 0.45, 0.17, 0.10, rng), b=400, seed=1)
    assert metrics.primary(pt, rp)["H1"] == "NOT_IDENTIFIED"


def test_secondary_holm_and_h4_point():
    rng = np.random.default_rng(3)
    n = 600
    c = _cols(n, 0.6, 0.4, 0.55, 0.45, 0.17, 0.10, rng)
    c.update(cmp_x=rng.binomial(3, 0.85, n).astype(float), cmp_y=rng.binomial(3, 0.8, n).astype(float), cmp_k=np.full(n, 3.0),
             pr_n=np.full(n, 3.0), pr_o=rng.binomial(3, 0.85, n).astype(float), pr_f=rng.binomial(3, 0.6, n).astype(float),
             ab_n=np.full(n, 1.0), ab_o=rng.binomial(1, 0.25, n).astype(float), ab_f=rng.binomial(1, 0.28, n).astype(float))
    pt, rp = metrics.bootstrap(c, b=400, seed=2)
    s = metrics.secondary(pt, rp)
    assert all(s[k]["verdict"] == "PASS" for k in ("H3", "H4", "H5a", "H5b")), s
    c["pr_o"] = rng.binomial(3, 0.66, n).astype(float)  # dRT ~ +6 < 10: p small, point condition fails
    pt, rp = metrics.bootstrap(c, b=400, seed=2)
    s = metrics.secondary(pt, rp)
    assert s["H4"]["p_holm"] < 0.05 and s["H4"]["verdict"] == "FAIL"


def test_rehearsal_small():
    rng = np.random.default_rng(4)
    strong = _cols(500, 0.6, 0.3, 0.6, 0.45, 0.17, 0.05, rng)
    assert metrics.rehearsal(strong, b_out=20, b_in=100, n_sub=400, seed=9)["P_PASS"] == 1.0
    weak = _cols(500, 0.6, 0.4, 0.5, 0.45, 0.17, 0.17, rng)
    r = metrics.rehearsal(weak, b_out=20, b_in=100, n_sub=400, seed=9)
    assert r["P_PASS"] < 0.98 and not r["gate"] and "secondary_pass_share_not_gating" not in r


def test_rehearsal_reports_secondary_not_gating():
    rng = np.random.default_rng(6)
    n = 300
    c = _cols(n, 0.6, 0.3, 0.6, 0.45, 0.17, 0.05, rng)
    c.update(cmp_x=rng.binomial(3, 0.9, n).astype(float), cmp_y=rng.binomial(3, 0.8, n).astype(float), cmp_k=np.full(n, 3.0),
             pr_n=np.full(n, 3.0), pr_o=rng.binomial(3, 0.9, n).astype(float), pr_f=rng.binomial(3, 0.5, n).astype(float),
             ab_n=np.full(n, 1.0), ab_o=rng.binomial(1, 0.2, n).astype(float), ab_f=rng.binomial(1, 0.3, n).astype(float))
    r = metrics.rehearsal(c, b_out=4, b_in=60, n_sub=250, seed=3)
    assert set(r["secondary_pass_share_not_gating"]) == {"H3", "H4", "H5a", "H5b"} and r["P_PASS"] == 1.0


def test_seed_mean():
    assert metrics.seed_mean([np.array([1.0, 2]), np.array([3.0, 2]), np.array([2.0, 5])]).tolist() == [2.0, 3.0]


def test_registered_constants():
    assert (metrics.ALPHA, metrics.MARGIN_H2, metrics.RHO_MIN, metrics.GAP_MIN) == (0.05, 0.25, 0.50, 2.0)
    assert (metrics.B_MAIN, metrics.SEED_MAIN) == (10_000, 20261127)
    assert (metrics.B_OUT, metrics.B_IN, metrics.N_SUB, metrics.SEED_REH) == (1_000, 1_000, 4_224, 20261128)
    assert (metrics.H3_NULL, metrics.H4_POINT, metrics.H4_FA) == (-2.0, 10.0, 5.0)
    assert (gate.R_GOAL, gate.FLOOR_DROP) == (47.1, 2.0)
    assert (store.K_SCALE, store.B_MIN, store.B_MAX, store.B_FAIR) == (1.5, 5, 15, 9)
    import inspect
    sig = inspect.signature(metrics.bootstrap).parameters
    assert sig["b"].default == 10_000 and sig["seed"].default == 20261127
    sig = inspect.signature(metrics.rehearsal).parameters
    assert [sig[k].default for k in ("b_out", "b_in", "n_sub", "seed")] == [1_000, 1_000, 4_224, 20261128]


def test_ci_index_hand_computed():
    assert metrics.ci(np.arange(100.0)) == (2.0, 96.0, 0)  # int(0.025*100) = 2, int(0.975*100) - 1 = 96
    assert metrics.ci(np.r_[np.arange(40.0), [np.nan] * 3]) == (1.0, 38.0, 3)


def _pr(dr, d, gap=20.0, rho=0.75):
    point = {"vi.gap01": gap, "vi.rho": rho, "vi.D": float(np.mean(d))}
    return metrics.primary(point, {"vi.dR21": np.asarray(dr, float), "vi.D": np.asarray(d, float)})


def test_h1_h2_boundaries():
    ok_dr, ok_d = np.full(200, 1.0), np.full(200, -0.01)
    assert _pr(ok_dr, ok_d)["primary"] == "PASS"
    assert _pr(np.zeros(200), ok_d)["H1"] == "FAIL"          # CI lower bound must be > 0 (strict)
    assert _pr(ok_dr, np.zeros(200))["H2"] == "FAIL"         # CI upper bound must be < 0 (strict)
    assert _pr(ok_dr, ok_d, rho=0.50)["H1"] == "PASS"         # rho >= 0.50 (inclusive)
    assert _pr(ok_dr, ok_d, rho=0.4999)["H1"] == "FAIL"
    assert _pr(ok_dr, ok_d, gap=2.0)["H1"] == "PASS"          # gap >= 2.0 identified
    assert _pr(ok_dr, ok_d, gap=1.999)["H1"] == "NOT_IDENTIFIED"


def _sec_reps(b=1000, frac=None):
    """Replicates where each member's one-sided p is about `frac` (None: tiny)."""
    def arr(good, bad):
        x = np.full(b, good)
        if frac:
            x[: int(frac * b)] = bad
        return x
    return {"H3.d": arr(5.0, -3.0), "H4.dRT": arr(20.0, -1.0), "H4.dFA": arr(0.0, 6.0),
            "en.dR21": arr(5.0, -1.0), "en.D": arr(-0.1, 0.1)}


def test_secondary_uses_holm_adjusted_p():
    reps = _sec_reps(frac=0.03)
    point = {k: float(np.median(v)) for k, v in reps.items()}
    s = metrics.secondary(point, reps)
    assert all(s[k]["p"] < 0.05 and s[k]["p_holm"] >= 0.05 and s[k]["verdict"] == "FAIL" for k in s if k.startswith("H")), s
    s = metrics.secondary(point, _sec_reps())
    assert all(s[k]["verdict"] == "PASS" for k in ("H3", "H4", "H5a", "H5b")), s


def test_secondary_h4_is_max_of_parts_and_h3_null():
    reps = _sec_reps()
    reps["H4.dFA"] = np.full(1000, 7.0)  # FA part fails (null dFA >= 5 holds everywhere)
    point = {k: float(np.median(v)) for k, v in reps.items()}
    s = metrics.secondary(point, reps)
    assert s["H4"]["p"] == 1.0 and s["H4"]["verdict"] == "FAIL" and s["H3"]["verdict"] == "PASS"
    reps = _sec_reps()
    reps["H3.d"] = np.full(1000, -1.0)  # above the -2.0 null: PASS; a 0.0 null would FAIL it
    s = metrics.secondary({k: float(np.median(v)) for k, v in reps.items()}, reps)
    assert s["H3"]["verdict"] == "PASS"


def test_rehearsal_draws_with_replacement():
    rng = np.random.default_rng(8)
    c = _cols(300, 0.6, 0.3, 0.6, 0.45, 0.17, 0.05, rng)
    r = metrics.rehearsal(c, b_out=3, b_in=20, n_sub=300, seed=1)
    assert 0.55 < r["outer_unique_share"] < 0.72, r  # without replacement it would be exactly 1.0


def test_rehearsal_gate_threshold():
    rng = np.random.default_rng(10)
    c = _cols(400, 0.6, 0.4, 0.515, 0.45, 0.17, 0.10, rng)
    r = metrics.rehearsal(c, b_out=40, b_in=200, n_sub=400, seed=3)
    assert r["P_PASS"] == 0.975 and not r["gate"], r  # 39/40 passes is still below the 0.98 gate


# ------------------------------------------------------------------ overlap
def _feats(ids, shas, ph, dh, sscd, ph_m=None, dh_m=None):
    return {"ids": ids, "sha": shas, "phash": np.array(ph, np.uint64), "dhash": np.array(dh, np.uint64),
            "phash_m": np.array(ph_m if ph_m is not None else ph, np.uint64),
            "dhash_m": np.array(dh_m if dh_m is not None else dh, np.uint64), "sscd": np.array(sscd, np.float32)}


def _unit(*v):
    v = np.array(v, np.float32)
    return v / np.linalg.norm(v)


def test_w4_rules_and_direction():
    far, far2, mid, alt = 0xFFFFFFFFFFFFFFFF, 0xF0F0F0F0F0F0F0F0, 0x00FF00FF00FF00FF, 0xFFFF0000FFFF0000
    pool = _feats(["p0", "p1", "p2", "p3"], ["s0", "s1", "s2", "s3"], [1, 0, 0, far], [1, 0, 0, far],
                  [_unit(1, 0, 0, 0), _unit(0.8, 0.6, 0, 0), _unit(0.45, 0.893, 0, 0), _unit(0, 0, 0, 1)])
    kt = _feats(["k0"], ["s0"], [far2], [far2], [_unit(0, 0, 1, 0)])  # p0 is its byte twin
    uit = _feats(["u0"], ["su"], [0], [0], [_unit(1, 0, 0, 0)])
    # c1 matches u0 only through ITS OWN mirrored hashes (x side) and SSCD 0.6 >= 0.5
    kar = _feats(["c0", "c1"], ["sc0", "sc1"], [mid, alt], [mid, alt], [_unit(0, 0, 1, 0), _unit(0.6, 0, 0.8, 0)],
                 ph_m=[mid, 3], dh_m=[mid, 3])
    out = overlap.w4_pass({"pool": pool, "ktvic_test": kt, "uit_test": uit, "karpathy_test": kar})
    # p0 byte twin; p1 SSCD 0.8 > 0.75 vs u0; p2 hash 0 but SSCD 0.45 < 0.5: kept; p3 far: kept
    assert out["removed"]["pool"] == ["p0", "p1"], out
    assert out["removed"]["karpathy_test"] == ["c1"] and "uit_test" not in out["removed"], out
    assert "pool_vs_tier3" in out["skipped"] and "tier3_vs_uit_test" in out["skipped"]


# ------------------------------------------------------------------ train / decode / custody
def test_n_steps_floor():
    assert train.n_steps(7203) == 2 * 900 and train.n_steps(8) == 2
    try:
        train.n_steps(7)
    except ValueError:
        return
    raise AssertionError("tiny store accepted")


def _tcfg(**k):
    return {"arm": "S2", "seed": 42, "data": "d", "out": "o", "rows_s1": 7203, "steps": 1800, **k}


def test_train_check_refuses():
    train.check(_tcfg())
    for bad in (_tcfg(seed=7), _tcfg(steps=1801), _tcfg(lr=2e-4), _tcfg(lora_r=8), _tcfg(arm="S3"),
                _tcfg(base_model="Qwen/Qwen2.5-VL-3B-Instruct"), _tcfg(vision_tokens=1024)):
        try:
            train.check(bad)
        except ValueError:
            continue
        raise AssertionError(f"accepted {bad}")


def test_train_argv():
    a = train.argv(_tcfg(seed=43))
    for flag, v in (("--lr", "0.0001"), ("--grad-accum", "8"), ("--lora-r", "16"), ("--lora-alpha", "32"),
                    ("--vision-tokens", "512"), ("--seed", "43"), ("--stage", "sft")):
        assert a[a.index(flag) + 1] == v
    assert "--force-4bit" in a


def test_parity_rule():
    b1 = {s: {str(i): [1, 2, i] for i in range(50)} for s in decode.SYSTEMS}
    assert decode.parity(b1, json.loads(json.dumps(b1)))["batch"] == 8
    b8 = json.loads(json.dumps(b1))
    b8["S1"]["3"] = [1, 2, 4]
    r = decode.parity(b1, b8)
    assert r["batch"] == 1 and r["mismatches"] == {"S1": ["3"]}
    short = {s: dict(list(v.items())[:49]) for s, v in b1.items()}
    assert decode.parity(short, short)["batch"] == 1


def test_decode_check():
    decode.check({"system": "S0", "batch": 1, "lang": "vi"})
    for bad in ({"system": "S0", "batch": 8, "lang": "vi"}, {"system": "S0", "batch": 4, "lang": "vi"},
                {"system": "S0", "batch": 1, "lang": "vi", "do_sample": True}):
        try:
            decode.check(bad)
        except ValueError:
            continue
        raise AssertionError(f"accepted {bad}")


def test_no_torch_and_no_forbidden_imports():
    assert "torch" not in sys.modules and "transformers" not in sys.modules
    no_forbidden()
    src = Path(verify.__file__).parent
    for f in src.glob("*.py"):
        assert not re.search(r"\be2b_1c", f.read_text(encoding="utf-8")) or f.name == "__init__.py", f


def test_repo_sha_refuses_changed_file():
    with tempfile.TemporaryDirectory() as d:
        code = ("import sys; sys.path.insert(0, %r); import o31\n"
                "try:\n    o31.repo()\nexcept SystemExit as e:\n    print('REFUSED' if 'FAULT' in str(e) else 'OTHER')\n"
                "else:\n    print('ACCEPTED')") % str(Path(verify.__file__).parent.parent)
        env = {**os.environ, "VSPS_REPO": d}
        out = subprocess.run([sys.executable, "-B", "-c", code], capture_output=True, text=True, env=env).stdout.strip()
    assert out == "REFUSED", out
    assert len(REUSED) >= 15


# ------------------------------------------------------------------ G1/G2 probe runner and student decoder (CC-504 follow-up)
_TINY: dict = {}


def _tiny():
    """A tiny random Qwen2.5-VL (real transformers classes, CPU, nothing downloaded) and its processor."""
    if _TINY:
        return _TINY["proc"], _TINY["net"]
    import torch
    import transformers as tf
    from tokenizers import Tokenizer, models, pre_tokenizers

    torch.manual_seed(0)
    sp = ["<|im_start|>", "<|im_end|>", "<|vision_start|>", "<|vision_end|>", "<|image_pad|>", "<|video_pad|>"]
    words = ["<unk>", "<pad>"] + sp + ["user", "assistant", "có", "không", "Có", "Không", "Trong", "ảnh", "người",
                                       "xe", "chó", "bàn", "Chỉ", "trả", "lời", "'có'", "hoặc", "'không'.", "?",
                                       "Mô", "tả", "chi", "tiết", "bức", "này", "bằng", "tiếng", "Việt."]
    words += [f"w{i}" for i in range(30)]
    tk = Tokenizer(models.WordLevel({w: i for i, w in enumerate(words)}, unk_token="<unk>"))
    tk.pre_tokenizer = pre_tokenizers.WhitespaceSplit()
    tok = tf.Qwen2TokenizerFast(tokenizer_object=tk, unk_token="<unk>", pad_token="<pad>", eos_token="<|im_end|>",
                                additional_special_tokens=sp)
    tpl = ("{% for m in messages %}<|im_start|> {{ m['role'] }} {% for c in m['content'] %}{% if c['type'] == 'image' %}"
           "<|vision_start|> <|image_pad|> <|vision_end|> {% else %}{{ c['text'] }} {% endif %}{% endfor %}<|im_end|> "
           "{% endfor %}{% if add_generation_prompt %}<|im_start|> assistant {% endif %}")
    ip = tf.Qwen2VLImageProcessor(min_pixels=4 * 28 * 28, max_pixels=8 * 28 * 28, patch_size=14, merge_size=2,
                                  temporal_patch_size=2)
    proc = tf.Qwen2_5_VLProcessor(image_processor=ip, tokenizer=tok, chat_template=tpl)
    cfg = tf.Qwen2_5_VLConfig(
        vocab_size=len(words), hidden_size=32, intermediate_size=64, num_hidden_layers=2, num_attention_heads=4,
        num_key_value_heads=2, max_position_embeddings=512, rope_scaling={"type": "mrope", "mrope_section": [1, 1, 2]},
        image_token_id=words.index("<|image_pad|>"), video_token_id=words.index("<|video_pad|>"),
        vision_start_token_id=words.index("<|vision_start|>"), vision_end_token_id=words.index("<|vision_end|>"),
        bos_token_id=2, eos_token_id=3, pad_token_id=1,
        vision_config=dict(depth=2, hidden_size=16, out_hidden_size=32, intermediate_size=32, num_heads=2, patch_size=14,
                           spatial_merge_size=2, temporal_patch_size=2, window_size=56, fullatt_block_indexes=[1]))
    net = tf.Qwen2_5_VLForConditionalGeneration(cfg).eval()
    net.generation_config.pad_token_id, net.generation_config.eos_token_id = 1, 3
    _TINY.update(proc=proc, net=net)
    return proc, net


def _imgs(n):
    from PIL import Image
    return [Image.new("RGB", (40 + 7 * (i % 9), 30 + 11 * (i % 7)), (37 * i % 255, 120, (200 - 13 * i) % 255)) for i in range(n)]


def _probe_records():
    recs = []
    for i in range(3):
        props = []
        for j, h in enumerate(("người", "xe", "chó")):
            q = f"Trong ảnh có {h} không?"
            props.append({"id": f"P{j}", "type": "entity", "verification": {"status": "UNCERTAIN"},
                          "evidence": {"probes": [{"model": VIN, "question_vi": q},
                                                  {"model": VIN, "question_vi": f"Trong ảnh không có {h} phải không?"},
                                                  {"model": "Qwen/Qwen2.5-VL-7B-Instruct", "question_vi": "khác?"}]}})
        props.append({"id": "PR", "type": "entity", "verification": {"status": "REJECTED"}})
        recs.append({"image_id": str(i), "file_name": f"{2 - i}.jpg", "propositions": props})
    return recs


def test_probe_work_modes():
    recs = _probe_records()
    v, i = probe.work(recs, "vintern"), probe.work(recs, "internvl3")
    assert [n for n, _ in v] == ["0.jpg", "1.jpg", "2.jpg"] == [n for n, _ in i]
    assert len(v[0][1]) == 6 and len(i[0][1]) == 3  # E1b: every unique Vintern question; G2: Q+ only (E3)
    assert [k for k, _q in i[0][1]] == [verify.qkey(f"Trong ảnh có {h} không?") for h in ("người", "xe", "chó")]
    assert all(q.endswith("không?") for _k, q in i[0][1])


def test_probe_instruct_equals_m0_and_pins():
    repo()
    import m0
    for q in ("Trong ảnh có chó không?", "Có xe", "x?"):
        assert probe.instruct(q) == m0.instruct(q)
    fam = probe.FAMILIES
    assert fam["vintern"]["repo"] == m0.MODEL["repo"] and fam["vintern"]["revision"] == m0.MODEL["revision"]
    reg = json.loads((REPO / probe.REGISTRY).read_text(encoding="utf-8"))["models"]
    assert reg["internvl3_8b"]["hub_id"] == fam["internvl3"]["repo"] and reg["internvl3_8b"]["revision"] == fam["internvl3"]["revision"]
    assert reg["qwen25vl_7b"]["revision"] == decode.SETTINGS["revision"] and reg["qwen25vl_7b"]["hub_id"] == decode.SETTINGS["base"]
    assert fam["vintern"]["batch"] == (1,) and fam["internvl3"]["batch"] == (1,)  # ERRATUM_O31_G2
    assert (fam["vintern"]["transformers"], fam["internvl3"]["transformers"]) == ("4.51.3", "4.57.6")
    assert (fam["vintern"]["cap_h"], fam["internvl3"]["cap_h"]) == (3.5, 48.0)  # COMPUTE_PLAN v3 G1; ERRATUM_O31_G2 G2
    assert (probe.PROBE_TOL, probe.PARITY_IMAGES, probe.SMOKE_N, probe.MASS_FLOOR) == (1e-3, 50, 20, 0.5)
    assert probe.PROBE_TOL == m0.EQUIV_TOL


def test_yes_no_ids_and_token_ok():
    proc, _net = _tiny()
    tok = proc.tokenizer
    yes, no = probe.yes_no_ids(tok)
    assert {tok.convert_tokens_to_ids(w) for w in ("Có", "có")} <= set(yes) and \
        {tok.convert_tokens_to_ids(w) for w in ("Không", "không")} <= set(no)
    assert probe.token_ok(tok, yes, no) and not probe.token_ok(tok, yes, yes) and not probe.token_ok(tok, no, yes)


def _direct_s(proc, net, im, q):
    import torch
    msgs = [{"role": "user", "content": [{"type": "image"}, {"type": "text", "text": probe.instruct(q)}]}]
    enc = proc(text=[proc.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)], images=[im],
               return_tensors="pt")
    with torch.no_grad():
        pr = torch.softmax(net(**enc).logits[0, -1].float(), dim=-1)
    yes, no = probe.yes_no_ids(proc.tokenizer)
    a, b = pr[yes].sum().item(), pr[no].sum().item()
    return a / (a + b), a + b


def test_hf_probe_score_and_batch_parity():
    proc, net = _tiny()
    fn = probe.make_hf_probe(proc, net)
    ims = _imgs(50)
    qs = ["Trong ảnh có người không?", "Trong ảnh có chó không? w1 w2 w3"]
    s, mass, top, n_tok = fn([ims[0]], [qs[0]])[0]
    ds, dm = _direct_s(proc, net, ims[0], qs[0])
    assert abs(s - ds) < 1e-6 and abs(mass - dm) < 1e-6 and 0 < mass <= 1 and n_tok > 0
    items = [(f"{k}.png", [(verify.qkey(q), q) for q in qs]) for k in range(50)]
    load = {f"{k}.png": ims[k] for k in range(50)}.get
    r1, r2 = probe.probe_rows(fn, items, 1, load), probe.probe_rows(fn, items, 2, load)
    assert probe.batch_parity(r1, r2, 50)["ok"], probe.batch_parity(r1, r2, 50)


def test_batch_parity_rule():
    b1 = [{"image": f"{k}", "q": "a", "p_yes": 0.5, "top": "có"} for k in range(50)]
    near = [dict(r, p_yes=0.5 + 2 ** -10) for r in b1]
    assert probe.batch_parity(b1, near, 50)["ok"]                      # |d| = 0.00098 < 1e-3
    assert not probe.batch_parity(b1, [dict(r, p_yes=0.5011) for r in b1], 50)["ok"]
    assert not probe.batch_parity(b1, [dict(r, top="không") if r["image"] == "3" else r for r in b1], 50)["ok"]
    assert not probe.batch_parity(b1, b1, 49)["ok"] and not probe.batch_parity(b1, b1[:-1], 50)["ok"]


def test_probe_smoke_rule():
    rows = [{"p_yes": 0.4, "mass": 0.5} for _ in range(20)]
    assert probe.smoke(rows)["ok"] and not probe.smoke(rows[:19])["ok"]
    assert not probe.smoke([dict(r, mass=0.49) for r in rows])["ok"]
    assert not probe.smoke([dict(rows[0], p_yes=float("nan"))] + rows[1:])["ok"]


def _fake_probe(calls=None, fail_after=None, batch_bias=0.0):
    def fn(images, questions):
        out = []
        for q in questions:
            if calls is not None:
                calls.append(q)
                if fail_after is not None and len(calls) > fail_after:
                    raise KeyboardInterrupt
            h = int(hashlib.sha256(q.encode()).hexdigest()[:8], 16) / 0xFFFFFFFF
            out.append((min(1.0, h + batch_bias * (len(questions) > 1)), 0.9, "có", 7))
        return out
    return fn


def _items(n_img, n_q=3):
    return [(f"{k:03d}.jpg", [(f"q{k}_{j}", f"Câu {k} {j}?") for j in range(n_q)]) for k in range(n_img)]


def test_run_pass_resume_shards_finalize():
    items = _items(5)
    with tempfile.TemporaryDirectory() as d:
        out = Path(d)
        calls = []
        try:
            probe.run_pass(_fake_probe(calls, fail_after=8), items, out, 1, lambda n: n, 1.0, shard_images=2)
        except KeyboardInterrupt:
            pass
        assert (out / "shard_00000.jsonl").exists() and (out / "shard_00001.jsonl.partial").exists()
        calls2 = []
        assert probe.run_pass(_fake_probe(calls2), items, out, 1, lambda n: n, 1.0, shard_images=2) == 0
        assert len(calls2) == 15 - 8  # only the pairs not yet written
        f = probe.finalize(items, out, shard_images=2)
        assert f["rows"] == 15
        tab = gate.load_table(out / "probes.jsonl")
        assert set(tab) == {n for n, _ in items} and all(len(v) == 3 for v in tab.values())
        assert (out / "probes.jsonl.sha256").read_text().split()[0] == f["sha256"]
        more = items[:4] + [(items[4][0], items[4][1] + [("extra", "Câu thêm?")])]
        try:
            probe.finalize(more, out, shard_images=2)
        except SystemExit as e:
            assert "work pairs" in str(e)
        else:
            raise AssertionError("rows that are not the work pairs accepted")
        (out / "shard_00000.jsonl").write_text("tampered\n")
        try:
            probe.finalize(items, out, shard_images=2)
        except SystemExit as e:
            assert "FAULT" in str(e)
        else:
            raise AssertionError("tampered shard accepted")


def test_run_pass_stops():
    items = _items(3)
    with tempfile.TemporaryDirectory() as d:
        out = Path(d)
        bad = lambda ims, qs: [(float("nan"), 0.0, "x", 1) for _ in qs]  # noqa: E731
        assert probe.run_pass(bad, items, out, 1, lambda n: n, 1.0) == 2 and (out / probe.STOP).exists()
        try:
            probe.run_pass(_fake_probe(), items, out, 1, lambda n: n, 1.0)
        except SystemExit as e:
            assert "REFUSED" in str(e)
        else:
            raise AssertionError("resumed after a STOP")
    with tempfile.TemporaryDirectory() as d:
        assert probe.run_pass(_fake_probe(), items, Path(d), 1, lambda n: n, 0.5, t0=time.time() - 3600) == 4


def test_probe_job_parity_decides_batch():
    items = _items(55, n_q=2)
    probe.FAMILIES["_b8"] = dict(probe.FAMILIES["internvl3"], batch=(1, 8))  # the E4 parity path (no registered user)
    try:
        _parity_cases(items)
    finally:
        del probe.FAMILIES["_b8"]


def _parity_cases(items):
    with tempfile.TemporaryDirectory() as d:
        out = Path(d) / "a"
        assert probe.probe_job(_fake_probe(), items, out, "_b8", lambda n: n) == 0
        assert json.loads((out / "smoke.json").read_text())["batch"] == 8
        assert {json.loads(x)["batch"] for x in (out / "probes.jsonl").read_text().splitlines()} == {8}
        out = Path(d) / "b"  # batch-dependent scores (> 1e-3): parity fails -> batch 1
        assert probe.probe_job(_fake_probe(batch_bias=0.01), items, out, "_b8", lambda n: n) == 0
        assert json.loads((out / "smoke.json").read_text())["batch"] == 1
        out = Path(d) / "c"  # Vintern: batch 1 always (E1b)
        assert probe.probe_job(_fake_probe(), items, out, "vintern", lambda n: n) == 0
        assert json.loads((out / "smoke.json").read_text())["batch"] == 1
        out = Path(d) / "e"
        low = lambda ims, qs: [(0.5, 0.3, "x", 1) for _ in qs]  # noqa: E731
        assert probe.probe_job(low, items, out, "vintern", lambda n: n) == 2 and (out / probe.STOP).exists()


def test_probe_job_internvl3_batch1_erratum_g2():
    """ERRATUM_O31_G2: InternVL3 runs at batch 1 (no batch-8 call, no parity key) under the 48 h G2 cap from t0."""
    items, sizes, fake = _items(55, n_q=9), [], _fake_probe()

    def fn(images, questions):
        sizes.append(len(questions))
        return fake(images, questions)
    with tempfile.TemporaryDirectory() as d:
        out = Path(d) / "g2"
        assert probe.probe_job(fn, items, out, "internvl3", lambda n: n) == 0
        rec = json.loads((out / "smoke.json").read_text())
        assert rec["batch"] == 1 and "parity" not in rec and rec["smoke"]["ok"]
        assert set(sizes) == {1} and len(sizes) == 9 * (50 + 55)
        assert {json.loads(x)["batch"] for x in (out / "probes.jsonl").read_text().splitlines()} == {1}
        for age_h, rc in ((47.5, 0), (48.5, 4)):  # cap from launch.json t0, the wait before a relaunch included
            o = Path(d) / f"cap{age_h}"
            o.mkdir()
            (o / "launch.json").write_text(json.dumps({"t0": time.time() - age_h * 3600}) + "\n")
            assert probe.probe_job(fake, items, o, "internvl3", lambda n: n) == rc
            assert (o / probe.STOP).exists() == (rc == 4)


def test_probe_job_logs_no_question_text():
    import contextlib
    import io
    items = _items(10)
    buf = io.StringIO()
    with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(buf):
        probe.probe_job(_fake_probe(), items, Path(d), "vintern", lambda n: n)
    assert "Câu" not in buf.getvalue() and "DONE" in buf.getvalue()


def test_probe_inputs_custody():
    from PIL import Image
    m0d = REPO / probe.M0_DIR
    touched = {int(x) for x in (m0d / "dev_touched_ids.txt").read_text().split()}
    kar = {int(x) for x in (m0d / "karpathy_test_val_ids.txt").read_text().split()}
    fetched = [n for n in (m0d / "fetch_images.txt").read_text().split()
               if int(n[-16:-4]) in touched and int(n[-16:-4]) not in kar]
    kar_name = next(n for n in (m0d / "fetch_images.txt").read_text().split() if int(n[-16:-4]) in kar)
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        for k, n in enumerate(fetched[:5] + [kar_name, "COCO_val2014_000000000001.jpg", "00000001335.jpg"]):
            Image.new("RGB", (8, 8), (k * 20, 0, 0)).save(d / n)  # synthetic stand-in bytes
        five = fetched[:5]
        probe.explored(five, d, refused=set())
        refused_one = {hashlib.sha256((d / five[2]).read_bytes()).hexdigest()}
        for names, ref in ((five[:4] + [kar_name], set()), (five[:4] + ["COCO_val2014_000000000001.jpg"], set()),
                           (five[:4] + ["00000001335.jpg"], set()), (five[:4], set()), (five[:4] + [five[0]], set()),
                           (five, refused_one)):
            try:
                probe.explored(names, d, refused=ref)
            except SystemExit as e:
                assert "REFUSED" in str(e)
            else:
                raise AssertionError(f"accepted {names}")
    assert len(probe.refused_shas()) >= 558 + 231
    with tempfile.TemporaryDirectory() as d:
        for sub in ("a", "b"):
            (Path(d) / sub).mkdir()
            (Path(d) / sub / "x.json").write_text(json.dumps({"file_name": "1.jpg", "propositions": []}))
        try:
            probe.records([Path(d) / "a", Path(d) / "b"], None)
        except SystemExit as e:
            assert "duplicate" in str(e)
        else:
            raise AssertionError("duplicate record accepted")
        (Path(d) / "ex.txt").write_text("1.jpg\n")
        assert probe.records([Path(d) / "a"], Path(d) / "ex.txt") == []


def test_merge_tables_two_inputs():
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        (d / "a.jsonl").write_text(json.dumps({"image": "1.jpg", "q": "k", "p_yes": 0.2}) + "\n")
        (d / "b.jsonl").write_text(json.dumps({"image": "2.jpg", "q": "k", "p_yes": 0.7}) + "\n")
        assert gate.merge_tables([d / "a.jsonl", d / "b.jsonl"]) == {"1.jpg": {"k": 0.2}, "2.jpg": {"k": 0.7}}
        (d / "c.jsonl").write_text(json.dumps({"image": "1.jpg", "q": "k", "p_yes": 0.9}) + "\n")
        try:
            gate.merge_tables([d / "a.jsonl", d / "c.jsonl"])
        except SystemExit as e:
            assert "FAULT" in str(e)
        else:
            raise AssertionError("overlapping tables accepted")


def test_decode_settings_equal_evaluate():
    import ast
    src = (REPO / "scripts/evaluate.py").read_text(encoding="utf-8")
    assert re.search(r'"--max-new-tokens", type=int, default=160\)', src) and decode.SETTINGS["max_new_tokens"] == 160
    assert re.search(r'"--max-vision-tokens", type=int, default=512\)', src) and decode.SETTINGS["max_pixels"] == 512 * 784
    assert "min_pixels=256 * P" in src and decode.SETTINGS["min_pixels"] == 256 * 784
    assert 'attn_implementation="sdpa"' in src and decode.SETTINGS["attn"] == "sdpa"
    node = next(n for n in ast.walk(ast.parse(src)) if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == "PROMPTS" for t in n.targets))
    assert ast.literal_eval(node.value)["detailed"] == decode.PROMPTS["vi"]


def test_decode_tiny_batch_parity_and_eos():
    proc, net = _tiny()
    gen = decode.make_generate(proc and net, proc, decode.PROMPTS["vi"], max_new_tokens=8) if False else \
        decode.make_generate(net, proc, decode.PROMPTS["vi"], max_new_tokens=8)
    ims = _imgs(5)
    solo = [gen([im])[0] for im in ims]
    batched = gen(ims[:3]) + gen(ims[3:])
    assert [r[0] for r in solo] == [r[0] for r in batched] and [r[2] for r in solo] == [r[2] for r in batched]
    assert decode.until_eos([5, 6, 3, 1, 1], {3, 1}) == ([5, 6, 3], False)
    assert decode.until_eos([5, 6, 7], {3}) == ([5, 6, 7], True)


def test_decode_run_resume_sha_and_custody():
    from PIL import Image
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        items = []
        for k in range(5):
            Image.new("RGB", (30, 30), (k * 40, 0, 0)).save(d / f"{k}.png")
            items.append((str(k), f"{k}.png", hashlib.sha256((d / f"{k}.png").read_bytes()).hexdigest()))
        n_calls = []

        def gen(ims):
            n_calls.append(len(ims))
            if sum(n_calls) > 4 and len(n_calls) == 3:
                raise KeyboardInterrupt
            return [([7, 3], "w1", False) for _ in ims]
        try:
            decode.run(gen, items, d, d / "o", 2)
        except KeyboardInterrupt:
            pass
        n_calls.clear()
        seen = []
        r = decode.run(lambda ims: seen.extend(ims) or [([7, 3], "w1", False) for _ in ims], items, d, d / "o", 2)
        assert len(seen) == 1  # four images were already in the partial file
        assert r["n"] == 5 and json.loads((d / "o.preds.json").read_text()) == {str(k): "w1" for k in range(5)}
        assert (d / "o.preds.json.sha256").read_text().split()[0] == r["sha256"]
        for bad, why in ((lambda: decode.run(gen, items, d, d / "o", 1), "REFUSED"),
                         (lambda: decode.run(gen, [("9", "0.png", "0" * 64)], d, d / "p", 1), "FAULT")):
            try:
                bad()
            except SystemExit as e:
                assert why in str(e), e
            else:
                raise AssertionError(why)


def test_decode_check_and_parity_record():
    decode.check({"system": "S0", "batch": 1, "lang": "vi", "adapter": None})
    decode.check({"system": "S2", "batch": 8, "lang": "vi", "adapter": "a", "parity_passed": True})
    for bad in ({"system": "S0", "batch": 1, "lang": "vi", "adapter": "a"},
                {"system": "S1", "batch": 1, "lang": "vi", "adapter": None},
                {"system": "S1", "batch": 1, "lang": "vi", "adapter": "a", "max_new_tokens": 161}):
        try:
            decode.check(bad)
        except ValueError:
            continue
        raise AssertionError(f"accepted {bad}")
    assert decode.parity_passed({"batch": 8, "mismatches": {}})
    assert not decode.parity_passed({"batch": 8, "mismatches": {"S1": ["3"]}}) and not decode.parity_passed({})


def test_decode_adapter_check_and_effect():
    import copy
    import transformers as tf
    from peft import LoraConfig, PeftModel, get_peft_model
    proc, net = _tiny()
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        net.save_pretrained(d / "base")
        pm = get_peft_model(copy.deepcopy(net), LoraConfig(r=4, lora_alpha=8, target_modules=["q_proj", "v_proj"],
                                                           init_lora_weights=False))
        pm.save_pretrained(d / "ad")
        cfg = json.loads((d / "ad/adapter_config.json").read_text())
        (d / "ad/adapter_config.json").write_text(json.dumps({**cfg, "base_model_name_or_path": decode.SETTINGS["base"]}))
        assert len(decode.check_adapter(d / "ad")) == 64
        (d / "ad/adapter_config.json").write_text(json.dumps({**cfg, "base_model_name_or_path": "Qwen/other"}))
        try:
            decode.check_adapter(d / "ad")
        except SystemExit:
            pass
        else:
            raise AssertionError("adapter of another base accepted")
        m2 = PeftModel.from_pretrained(tf.Qwen2_5_VLForConditionalGeneration.from_pretrained(d / "base").eval(),
                                       str(d / "ad")).eval()
        m2.generation_config.pad_token_id, m2.generation_config.eos_token_id = 1, 3
        im = _imgs(1)
        a = decode.make_generate(net, proc, decode.PROMPTS["vi"], 8)(im)[0][0]
        b = decode.make_generate(m2, proc, decode.PROMPTS["vi"], 8)(im)[0][0]
        assert a != b


def test_g12_launcher_parity_decide():
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        for sname in decode.SYSTEMS:
            t = {str(k): [1, 2, k] for k in range(50)}
            b8 = dict(t, **({"7": [9]} if sname == "S2" else {}))
            (d / f"{sname}.tokens.json").write_text(json.dumps({"b1": t, "b8": b8}))
        env = {**os.environ, "O31_SRC": os.environ.get("O31_SRC", str(HERE / "src"))}
        r = subprocess.run([sys.executable, "-I", "-B", str(HERE / "g12.py"), "parity-decide", "--out", str(d)],
                           capture_output=True, text=True, env=env)
        assert r.returncode == 0, r.stderr[-1500:]
        res = json.loads((d / "parity.json").read_text())
        assert res == {"batch": 1, "mismatches": {"S2": ["7"]}}
        r = subprocess.run([sys.executable, "-I", "-B", str(HERE / "g12.py"), "--help"], capture_output=True, text=True,
                           env=env)
        assert r.returncode == 0 and "smoke" in r.stdout


# ------------------------------------------------------------------ g12c (CC-519 W1-W3, N1, E3-E6)
def _raises(fn, needle):
    try:
        fn()
    except SystemExit as e:
        assert needle in str(e), (needle, str(e))
    else:
        raise AssertionError(f"no SystemExit ({needle})")


def _g12():
    import importlib.util
    spec = importlib.util.spec_from_file_location("g12_under_test", HERE / "g12.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _png(path, k):
    from PIL import Image
    Image.new("RGB", (8, 8), (k % 256, (7 * k) % 256, 3)).save(path, format="PNG")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_probe_cap_clock_survives_resume():
    """K03: a resumed job keeps launch.json t0 (ERRATUM_O31_2 E7), so an old t0 stops it at the cap."""
    with tempfile.TemporaryDirectory() as d:
        out = Path(d)
        (out / "launch.json").write_text(json.dumps({"t0": time.time() - 7200}) + "\n")
        assert probe.probe_job(_fake_probe(), _items(10), out, "vintern", lambda n: n, cap_h=1.0) == 4
        assert json.loads((out / "launch.json").read_text())["t0"] < time.time() - 7000


def test_finalize_refuses_non_finite_after_resume():
    """K09: run_pass writes the non-finite row before its halt; after a resume that pair is skipped, so finalize's
    check is the only guard."""
    items = _items(2)
    with tempfile.TemporaryDirectory() as d:
        out = Path(d)
        bad_q = items[0][1][0][1]
        nan_one = lambda ims, qs: [(float("nan") if q == bad_q else 0.5, 0.9, "có", 7) for q in qs]  # noqa: E731
        assert probe.run_pass(nan_one, items, out, 1, lambda n: n, 1.0) == 2
        (out / probe.STOP).unlink()  # a ruling-permitted resume
        assert probe.run_pass(_fake_probe(), items, out, 1, lambda n: n, 1.0) == 0
        _raises(lambda: probe.finalize(items, out), "non-finite")


def test_probe_explored_fetched_and_touched():
    """K12, K13: a smoke image must be both fetched and touched (lists of a stand-in M0 folder)."""
    m0d = REPO / probe.M0_DIR
    touched = sorted(int(x) for x in (m0d / "dev_touched_ids.txt").read_text().split())
    untouched = next(i for i in range(1, 10**6) if i not in set(touched))
    name = lambda i: f"COCO_val2014_{i:012d}.jpg"  # noqa: E731
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        md = d / "m0"
        md.mkdir()
        (md / "dev_touched_ids.txt").write_bytes((m0d / "dev_touched_ids.txt").read_bytes())
        fetched = [name(i) for i in touched[:5]] + [name(untouched)]
        (md / "fetch_images.txt").write_text("\n".join(fetched) + "\n")
        (md / "karpathy_test_val_ids.txt").write_text("")
        for k, n in enumerate(fetched + [name(touched[5])]):
            _png(d / n, k)
        probe.explored(fetched[:5], d, refused=set(), m0_dir=md)
        _raises(lambda: probe.explored(fetched[:4] + [name(untouched)], d, refused=set(), m0_dir=md), "REFUSED")
        _raises(lambda: probe.explored(fetched[:4] + [name(touched[5])], d, refused=set(), m0_dir=md), "REFUSED")
        (md / "dev_touched_ids.txt").write_text("1\n")
        _raises(lambda: probe.explored(fetched[:5], d, refused=set(), m0_dir=md), "FAULT")


def test_g12_image_loader_refuses_listed_bytes():
    """L04."""
    g = _g12()
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        h = _png(d / "a.png", 1)
        _raises(lambda: g.image_loader(d, {h})("a.png"), "refused image")
        assert g.image_loader(d, {"0" * 64})("a.png").size == (8, 8)


def test_g12_smoke_custody_and_exit_code():
    """L03: custody is checked before any model load; L05: a failed smoke exits 2 (host_selftest relies on it)."""
    import argparse
    g = _g12()
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        names = [f"x{k}.png" for k in range(5)]
        for k, n in enumerate(names):
            _png(d / n, k)
        ns = argparse.Namespace(family="vintern", snapshot=d, images=d, names=names, out=d / "o")
        _raises(lambda: g.cmd_smoke(ns), "REFUSED smoke images")
        saved = probe.explored, probe.load
        try:
            probe.explored = lambda *a, **k: None
            probe.load = lambda fam, snap: ((lambda ims, qs: [(0.5, 0.3, "x", 1) for _ in qs]), {"revision": "r"})
            assert g.cmd_smoke(ns) == 2
            probe.load = lambda fam, snap: ((lambda ims, qs: [(0.5, 0.9, "có", 1) for _ in qs]), {"revision": "r"})
            assert g.cmd_smoke(ns) == 0
        finally:
            probe.explored, probe.load = saved


def test_g12_first_diff():
    """CC-529 W3 (i): the first index where two token-id lists differ; a length difference counts at the shorter length."""
    g = _g12()
    assert g.first_diff([1, 2, 3], [1, 2, 3]) is None and g.first_diff([], []) is None
    assert g.first_diff([1, 2, 3], [1, 5, 3]) == 1
    assert g.first_diff([1, 2], [1, 2, 3]) == 2 and g.first_diff([1, 2, 3], [1, 2]) == 2


def _fake_student_gen(mode):
    """A stand-in for decode.make_generate's gen: images -> [(token ids, caption, hit_max)]. Image k is told by its pixel
    (_png). Invented ids; stop id 9; image 4 runs to the budget (no stop id). No model."""
    calls = {"b1": 0}

    def gen(images):
        out = []
        for j, im in enumerate(images):
            k = im.getpixel((0, 0))[0]
            ids, hit = ([10 + k, 20 + k, 30 + k, 40 + k], True) if k == 4 else ([10 + k, 20 + k, 9], False)
            cap = f"invented caption {k}"
            if len(images) == 5 and mode == "b5" and k in (1, 2, 3):
                ids = ids[:2] if k == 2 else [10 + k, 99, 9]
            if len(images) == 5 and mode == "same" and k == 0 and j == 2:
                ids = [10, 88, 9]
            if len(images) == 1:
                calls["b1"] += 1
                if mode == "repeat" and calls["b1"] == 8:  # image 2 of the second batch-1 pass
                    ids = [12, 77, 9]
            if mode == "empty" and k == 3:
                ids, cap = [9], ""
            out.append((ids, cap, hit))
        return out
    return gen


def _smoke_student(mode):
    """g12 cmd_smoke --family student on five synthetic PNGs, with fakes of decode.load_student and make_generate.
    Returns (exit code, smoke_student.json as text, the printed line)."""
    import argparse
    g = _g12()
    seen = {}
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        names = [f"x{k}.png" for k in range(5)]
        for k, n in enumerate(names):
            _png(d / n, k)
        saved = probe.explored, decode.load_student, decode.make_generate
        buf = io.StringIO()
        try:
            probe.explored = lambda *a, **k: None
            decode.load_student = lambda snap, adapter: seen.update(adapter=adapter) or (None, None, {"revision": "r"})
            decode.make_generate = lambda model, proc, prompt: seen.update(prompt=prompt) or _fake_student_gen(mode)
            with contextlib.redirect_stdout(buf):
                rc = g.cmd_smoke(argparse.Namespace(family="student", snapshot=d, images=d, names=names, out=d / "o"))
        finally:
            probe.explored, decode.load_student, decode.make_generate = saved
        raw = (d / "o" / "smoke_student.json").read_text()
    assert seen == {"adapter": None, "prompt": decode.PROMPTS["vi"]}, seen
    assert "invented caption" not in raw  # ids, positions and counts only, never caption text
    return rc, json.loads(raw), json.loads(buf.getvalue())


def test_g12_smoke_student_b5_recorded_only():
    """CC-529 W3 (v): only batch 5 differs -> exit 0 with token_equal_b5 false; the first differing positions, the
    same-image batch, the stop ids and the token counts are recorded and never decide."""
    rc, rec, line = _smoke_student("ok")
    assert rc == 0 and line == {"family": "student", "ok": True} and rec["ok_student"] and rec["token_equal_b5"], rec
    assert rec["repeat_equal_b1"] and rec["same_image_b5_equal"] and rec["b5_first_diff"] == [None] * 5
    assert rec["b5_n_diff"] == 0 and rec["n"] == 5 and rec["revision"] == "r"
    assert rec["n_tokens"] == [3, 3, 3, 3, 4] == rec["n_tokens_b5"]
    assert rec["hit_max_b1"] == [False] * 4 + [True] and rec["stop_id_b1"] == [9, 9, 9, 9, None]
    assert sorted(rec["image_sha256"]) == [f"x{k}.png" for k in range(5)]
    rc, rec, line = _smoke_student("b5")
    assert rc == 0 and line["ok"] is True and rec["ok_student"] and rec["token_equal_b5"] is False, rec
    assert rec["b5_first_diff"] == [None, 1, 2, 1, None] and rec["b5_n_diff"] == 3, rec
    assert rec["n_tokens_b5"] == [3, 3, 2, 3, 4] and rec["n_tokens"] == [3, 3, 3, 3, 4]
    assert rec["repeat_equal_b1"] and rec["same_image_b5_equal"]
    rc, rec, line = _smoke_student("same")
    assert rc == 0 and rec["token_equal_b5"] and rec["same_image_b5_equal"] is False, rec


def test_g12_smoke_student_repeat_mismatch_exits_2():
    """CC-529 W3 (v): a batch-1 repeat mismatch exits 2 (batch 5 equal)."""
    rc, rec, line = _smoke_student("repeat")
    assert rc == 2 and line == {"family": "student", "ok": False}, (rc, line)
    assert rec["repeat_equal_b1"] is False and rec["ok_student"] is False and rec["token_equal_b5"], rec


def test_g12_smoke_student_empty_caption_exits_2():
    """CC-529 W3 (v): an empty batch-1 caption exits 2 (repeat and batch 5 equal)."""
    rc, rec, line = _smoke_student("empty")
    assert rc == 2 and line["ok"] is False and rec["ok_student"] is False, (rc, rec)
    assert rec["repeat_equal_b1"] and rec["token_equal_b5"] and rec["stop_id_b1"][3] == 9 and rec["n_tokens"][3] == 1


def test_g12_probe_inputs_record_and_default_refused():
    """N1: the refused list defaults to exclusion.json; OUT/inputs.json holds the input shas and counts."""
    import argparse
    g = _g12()
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        (d / "r").mkdir()
        for n in ("1.jpg", "2.jpg"):
            (d / "r" / f"{n[:-4]}.json").write_text(json.dumps({"file_name": n, "propositions": []}))
        (d / "ex.txt").write_text("2.jpg\n")
        seen = {}
        saved = probe.load, probe.probe_job
        try:
            probe.load = lambda fam, snap: (None, {"revision": "rev1"})
            probe.probe_job = lambda fn, items, out, fam, loader: seen.update(items=items, loader=loader) or 0
            ns = argparse.Namespace(family="vintern", records=[d / "r"], exclude=d / "ex.txt", images=d,
                                    snapshot=d, refused_sha=None, out=d / "o")
            assert g.cmd_probe(ns) == 0
            ns.family = "internvl3"
            _raises(lambda: g.cmd_probe(ns), "REFUSED G2")
        finally:
            probe.load, probe.probe_job = saved
        rec = json.loads((d / "o/inputs.json").read_text())
        assert rec["n_records"] == 1 and rec["n_refused"] == len(probe.refused_shas()) and rec["snapshot_revision"] == "rev1"
        assert rec["file_names_sha256"] == probe.sha_lines(["1.jpg"])
        assert rec["exclude_sha256"] == hashlib.sha256(b"2.jpg\n").hexdigest()


def test_g2_one_job_after_g1():
    """ERRATUM_O31_2 E4: G2 runs once over all 3,769 records (3,700 + G1's 69) with both twins excluded."""
    from o31 import stage1
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        a, b = d / "a", d / "b"
        a.mkdir(), b.mkdir()
        for k in range(3700):
            (a / f"{k:011d}.json").write_text("{}")
        (d / "ex.txt").write_text("\n".join(stage1.TWINS) + "\n")
        _raises(lambda: probe.g2_inputs([a], d / "ex.txt"), "REFUSED G2")
        for k in range(69):
            (b / f"n{k}.json").write_text("{}")
        (d / "ex1.txt").write_text(stage1.TWINS[0] + "\n")
        _raises(lambda: probe.g2_inputs([a, b], d / "ex1.txt"), "REFUSED G2")
        probe.g2_inputs([a, b], d / "ex.txt")


def test_decode_e5_e6_prompt_and_g12_refusals():
    """E6: the English prompt is exactly the erratum string (= evaluate.py detailed_en); g12 decode refuses any other
    (L01) and parity-decode refuses 49 images (L02); manifest ids must be unique (D08)."""
    import ast
    e6 = "Describe this image in detail in English."
    assert decode.PROMPTS["en"] == e6 and hashlib.sha256(e6.encode()).hexdigest().startswith("525a4e1b")
    src = (REPO / "scripts/evaluate.py").read_text(encoding="utf-8")
    node = next(n for n in ast.walk(ast.parse(src)) if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == "PROMPTS" for t in n.targets))
    assert ast.literal_eval(node.value)["detailed_en"] == e6
    assert "four" not in (HERE / "g12.py").read_text() and "four_bit" not in (Path(decode.__file__)).read_text()
    g = _g12()
    with tempfile.TemporaryDirectory() as d:
        base = ["decode", "--system", "S0", "--snapshot", d, "--items", d, "--images", d, "--out", f"{d}/o",
                "--lang", "en", "--batch", "1"]
        _raises(lambda: g.main(base), "needs --en-prompt")
        _raises(lambda: g.main(base + ["--en-prompt", "Describe this image."]), "differs from the ERRATUM_O31_2 E6")
        tsv = Path(d) / "i.tsv"
        tsv.write_text("".join(f"{k}\t{k}.png\t{'0' * 64}\n" for k in range(49)))
        _raises(lambda: g.main(["parity-decode", "--system", "S0", "--snapshot", d, "--items", str(tsv), "--images", d,
                                "--out", f"{d}/p"]), "exactly 50")
        tsv.write_text("1\ta.png\th\n1\tb.png\th\n")
        _raises(lambda: decode.read_items(tsv), "not distinct")


# ------------------------------------------------------------------ G1 stage-1 wrapper (W2)
def test_stage1_settings_are_fair():
    """FAIR_ARGS = configs/main.env's stage-1 values (generate_stage1 run unchanged); K = 5 sampled verifier (no
    --logit-verifier), colour cross-check on; counts and pins as registered."""
    from o31 import stage1
    env = dict(re.findall(r"^(\w+)\s*\?=\s*(\S+)", (REPO / "configs/main.env").read_text(), re.M))
    a = list(stage1.FAIR_ARGS)
    flag = lambda f: a[a.index(f) + 1]  # noqa: E731
    assert (flag("--generator"), flag("--verifier"), flag("--max-entities"), flag("--max-pairs"),
            flag("--verifier-tiles")) == (env["GENERATOR"], env["VERIFIER"], env["MAX_ENTITIES"], env["MAX_PAIRS"],
                                          env["VERIFIER_TILES"]) == ("qwen2.5-vl-7b", "vintern-1b", "8", "8", "4")
    assert len(a) == 10 and "--logit-verifier" not in a and "--no-colour-cross-check" not in a
    assert (stage1.N_TRAIN, stage1.N_RECORDS, stage1.N_NEW, stage1.CAP_H) == (3769, 3700, 69, 3.5)
    assert stage1.CAP_H == probe.FAMILIES["vintern"]["cap_h"] and stage1.TRANSFORMERS == "4.51.3"
    assert stage1.TWINS == ("00000003589.jpg", "00000007511.jpg")
    assert stage1.RECORDS_TAR_SHA.startswith("b312de68") and stage1.KTVIC_TRAIN_SHA.startswith("72ee9b57")
    assert stage1.QWEN["revision"] == decode.SETTINGS["revision"] == probe.registry_entry("qwen25vl_7b")["revision"]
    import rescap.pipeline.generate, rescap.pipeline.realize, rescap.pipeline.select, rescap.pipeline.verify  # noqa: E401,F401
    import rescap.vlm.qwen_vl, rescap.vlm.registry, rescap.vlm.vintern  # noqa: E401,F401  (closure: main()'s imports)


def _train_items(n=3769):
    """Invented KTVIC-train items with mixed extensions (F3: .jpg, .png, .jpeg, .JPG)."""
    ext = (".jpg", ".png", ".jpeg", ".JPG")
    return [{"image_id": str(k), "file_name": f"t{k:06d}{ext[k % 4]}", "captions": []} for k in range(1, n + 1)]


def test_stage1_new_items():
    from o31 import stage1
    items = _train_items()
    items[0]["file_name"], items[1]["file_name"] = stage1.TWINS  # the twins hold records
    names = [i["file_name"] for i in items]
    stems = {Path(n).stem for n in names[:3700]}  # the tarball names records by stem (F3)
    new = stage1.new_items(items, stems)
    assert [i["file_name"] for i in new] == names[3700:] and len(new) == 69
    assert {Path(i["file_name"]).suffix for i in new} == {".jpg", ".png", ".jpeg", ".JPG"}
    _raises(lambda: stage1.new_items(items[:-1], stems), "FAULT")
    _raises(lambda: stage1.new_items(items, stems - {Path(stage1.TWINS[0]).stem}), "FAULT")
    _raises(lambda: stage1.new_items(items, stems | {Path(names[-1]).stem}), "FAULT")
    _raises(lambda: stage1.new_items(items, stems | {"zz"}), "FAULT")
    dup = [dict(i) for i in items]
    dup[5]["file_name"] = Path(dup[6]["file_name"]).stem + ".png" if not dup[6]["file_name"].endswith(".png") else \
        Path(dup[6]["file_name"]).stem + ".jpg"
    _raises(lambda: stage1.new_items(dup, stems), "share a stem")


def _stage(d, n_new_images=69):
    """A staged NCS_DATA folder: train_data.json (invented, 3,769 images with mixed extensions incl. the twins), the
    69 new images, and a records tarball of 3,700 empty records named by stem (twins included)."""
    import tarfile
    from o31 import stage1
    kt = d / "datasets" / "ktvic"
    (kt / "images").mkdir(parents=True)
    items = _train_items()
    items[3588]["file_name"], items[100]["file_name"] = stage1.TWINS
    imgs = [{"id": int(i["image_id"]), "filename": i["file_name"]} for i in items]
    anns = [{"image_id": int(i["image_id"]), "caption": f"zqx {i['image_id']} vwk"} for i in items]
    (kt / "train_data.json").write_text(json.dumps({"images": imgs, "annotations": anns}), encoding="utf-8")
    have = [i["file_name"] for i in items[:3700]]  # twins (items 100, 3588) included
    new = [i["file_name"] for i in items if i["file_name"] not in set(have)]
    shas = [_png(kt / "images" / n, k) for k, n in enumerate(new[:n_new_images])]
    tar = d / "records.tar.gz"
    with tarfile.open(tar, "w:gz") as tf:
        for n in have:
            p = d / f"{Path(n).stem}.json"
            p.write_text("{}")
            tf.add(p, arcname=f"stage1/{p.name}")
            p.unlink()
    return kt.parent.parent, kt / "train_data.json", tar, shas, new


def _pins(train, tar):
    from o31 import stage1
    saved = stage1.KTVIC_TRAIN_SHA, stage1.RECORDS_TAR_SHA
    stage1.KTVIC_TRAIN_SHA = hashlib.sha256(train.read_bytes()).hexdigest()
    stage1.RECORDS_TAR_SHA = hashlib.sha256(tar.read_bytes()).hexdigest()
    return saved


def test_stage1_prepare_manifest_and_custody():
    import shutil
    import generate_stage1 as gs
    from o31 import stage1
    with tempfile.TemporaryDirectory() as d:
        stage, train, tar, shas, new = _stage(Path(d))
        _raises(lambda: stage1.prepare(stage, train, tar, gs, refused=set(), screen=new), "72ee9b57")
        saved = _pins(train, tar)
        try:
            got = stage1.prepare(stage, train, tar, gs, refused=set(), screen=new[::-1])
            assert [i["file_name"] for i in got] == new and len(got) == 69
            m = json.loads((stage / "datasets/ktvic" / stage1.MANIFEST).read_text(encoding="utf-8"))["images"]
            assert m == got and m[0]["captions"] == [f"zqx {m[0]['image_id']} vwk"]  # train_data.json captions
            _raises(lambda: stage1.prepare(stage, train, tar, gs, refused=set(), screen=new[:-1] + ["x.jpg"]),
                    "val_manifest")
            other = Path(d) / "elsewhere" / train.name  # same bytes, not the staged copy (A14)
            other.parent.mkdir()
            shutil.copy(train, other)
            _raises(lambda: stage1.prepare(stage, other, tar, gs, refused=set(), screen=new), "staged copy")
            _raises(lambda: stage1.prepare(stage, train, tar, gs, refused={shas[3]}, screen=new), "missing or refused")
            (stage / "datasets/ktvic/images" / new[5]).unlink()
            _raises(lambda: stage1.prepare(stage, train, tar, gs, refused=set(), screen=new), "missing or refused")
            stage1.RECORDS_TAR_SHA = "0" * 64
            _raises(lambda: stage1.prepare(stage, train, tar, gs, refused=set(), screen=new), "b312de68")
        finally:
            stage1.KTVIC_TRAIN_SHA, stage1.RECORDS_TAR_SHA = saved
    names = stage1.screen_names()
    assert len(names) == 69 == len(set(names)) and all(n.endswith(".jpg") for n in names)


def test_stage1_run_argv_records_seed_and_cap():
    import random
    import generate_stage1 as gs
    from o31 import stage1
    ext = (".jpg", ".png", ".jpeg", ".JPG")
    new = [{"image_id": str(k), "file_name": f"n{k:03d}{ext[k % 4]}", "captions": []} for k in range(69)]
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        stage = d / "stage"
        draws = []

        def fake(write=69):
            def main():
                assert sys.argv[1:] == ["--source", stage1.MANIFEST, "--out", str(d / "o" / "records"),
                                        *stage1.FAIR_ARGS], sys.argv
                assert gs.KTVIC == stage / "datasets" / "ktvic"
                draws.append(random.random())
                rd = Path(sys.argv[4])
                rd.mkdir(parents=True, exist_ok=True)
                for i in new[:write]:
                    (rd / f"{Path(i['file_name']).stem}.json").write_text("{}")
                (rd / "_report_shard0of1.json").write_text("{}")
                return 0
            return main
        assert stage1.run(d / "o", stage, new, gs, main=fake(68)) == 5
        assert stage1.run(d / "o", stage, new, gs, main=fake()) == 0
        assert draws == [random.Random(42).random()] * 2  # F2: seeded once before main(), each run
        rec = json.loads((d / "o/g1_stage1.json").read_text())
        assert rec["records"] == 69 and rec["seed"] == 42 and rec["release_commit"] == "1f30d09"
        assert rec["names_sha256"] == probe.sha_lines(sorted(Path(i["file_name"]).stem for i in new))
        t0 = json.loads((d / "o/launch.json").read_text())["t0"]
        (d / "o2").mkdir()
        (d / "o2/launch.json").write_text(json.dumps({"t0": time.time() - 4 * 3600}) + "\n")
        assert stage1.run(d / "o2", stage, new, gs, main=fake()) == 4 and (d / "o2" / probe.STOP).exists()
        _raises(lambda: stage1.run(d / "o2", stage, new, gs, main=fake()), "REFUSED")

        def slow():
            t = time.time()
            while not gs._stop and time.time() - t < 20:
                time.sleep(0.02)
            return 0
        (d / "o3").mkdir()
        (d / "o3/launch.json").write_text(json.dumps({"t0": time.time() - 3.5 * 3600 + 1.0}) + "\n")
        assert stage1.run(d / "o3", stage, new, gs, main=slow) == 4 and (d / "o3" / probe.STOP).exists()
        assert json.loads((d / "o/launch.json").read_text())["t0"] == t0


_RELEASE_STUB = {
    "rescap/__init__.py": "",
    "rescap/pipeline/__init__.py": "",
    "rescap/pipeline/generate.py": "", "rescap/pipeline/verify.py": "", "rescap/pipeline/select.py": "",
    "rescap/pipeline/realize.py": "", "rescap/vlm/__init__.py": "", "rescap/vlm/registry.py": "",
    "rescap/vlm/vintern.py": "",
    "rescap/vlm/qwen_vl.py": "class QwenVLAdapter:\n    attn_implementation = None\n\n    def load(self):\n"
                             "        self.attn_implementation = 'sdpa'\n        return self\n",
    "scripts/generate_stage1.py": (
        "import json, sys\nfrom pathlib import Path\nsys.path.insert(0, str(Path(__file__).resolve().parents[1]))\n"
        "KTVIC = None\n_stop = False\n\n\ndef load_manifest(source):\n"
        "    return json.loads((KTVIC / source).read_text())['images']\n\n\ndef main():\n"
        "    from rescap.vlm.qwen_vl import QwenVLAdapter\n    QwenVLAdapter().load()\n"
        "    out = Path(sys.argv[sys.argv.index('--out') + 1])\n    out.mkdir(parents=True, exist_ok=True)\n"
        "    for i in load_manifest(sys.argv[sys.argv.index('--source') + 1]):\n"
        "        (out / (Path(i['file_name']).stem + '.json')).write_text('{}')\n    return 0\n"),
}


def test_stage1_release_tree_fresh_process():
    """F1 (CC-521 W5): after the HEAD imports of cmd_stage1's order, use_release loads generate_stage1 and rescap from
    the pinned release tree (a stand-in tree here, with its own pins), records the generator's attention
    implementation and the seed; a changed or extra file is refused."""
    from o31 import stage1
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        tree = d / "release"
        for rel, text in _RELEASE_STUB.items():
            (tree / rel).parent.mkdir(parents=True, exist_ok=True)
            (tree / rel).write_text(text)
        pins = {rel: hashlib.sha256((tree / rel).read_bytes()).hexdigest() for rel in _RELEASE_STUB}
        (d / "pins.json").write_text(json.dumps(pins))
        kt = d / "stage/datasets/ktvic"
        kt.mkdir(parents=True)
        new = [{"image_id": "1", "file_name": "a.png", "captions": []}, {"image_id": "2", "file_name": "b.JPG",
                                                                         "captions": []}]
        (kt / stage1.MANIFEST).write_text(json.dumps({"images": new}))
        script = d / "job.py"
        script.write_text(
            "import json, sys\nfrom pathlib import Path\nsys.path.insert(0, sys.argv[1])\n"
            "from o31 import repo, stage1\nrepo()\nimport m0, rescap.pipeline.generate, rescap.vlm.qwen_vl  # HEAD first\n"
            "d = Path(sys.argv[2])\ng = stage1.use_release(d / 'release', json.loads((d / 'pins.json').read_text()))\n"
            "import rescap.pipeline.generate as G, rescap.vlm.qwen_vl as Q\n"
            "rc = stage1.run(d / 'o', d / 'stage', json.loads(sys.argv[3]), g, cap_h=1.0)\n"
            "print(json.dumps({'rc': rc, 'files': [G.__file__, Q.__file__, g.__file__],\n"
            "                  'rec': json.loads((d / 'o/g1_stage1.json').read_text())}))\n")
        r = subprocess.run([sys.executable, "-I", "-B", str(script), str(Path(stage1.__file__).parents[1]), str(d),
                            json.dumps(new)], capture_output=True, text=True, env=os.environ)
        assert r.returncode == 0, r.stderr[-1500:]
        out = json.loads(r.stdout.strip().splitlines()[-1])
        assert out["rc"] == 0 and all(Path(f).resolve().is_relative_to(tree.resolve()) for f in out["files"]), out
        assert out["rec"]["attn_implementation"] == "sdpa" and out["rec"]["seed"] == 42 and out["rec"]["records"] == 2
        assert out["rec"]["generate_stage1_sha256"] == pins["scripts/generate_stage1.py"]
        (tree / "rescap/vlm/registry.py").write_text("# changed\n")
        _raises(lambda: stage1.use_release(tree, pins), "1 changed")
        (tree / "rescap/vlm/registry.py").write_text("")
        (tree / "rescap/extra.py").write_text("")
        _raises(lambda: stage1.use_release(tree, pins), "1 extra or missing")
    assert stage1.RELEASE["scripts/generate_stage1.py"].startswith("e9d911a1c32d4e3a") and len(stage1.RELEASE) == 26
    assert set(stage1.RELEASE_MODULES) <= {k[:-3].replace("/", ".") for k in stage1.RELEASE}


def test_launchers_fresh_process():
    """g12.py stage1 checks the environment first and s35.py pass refuses missing inputs, each in a fresh process
    (no module preloaded by the suite)."""
    env = {**os.environ, "O31_SRC": os.environ.get("O31_SRC", str(HERE / "src")), "QWEN_MAX_PIXELS": "1"}
    with tempfile.TemporaryDirectory() as d:
        r = subprocess.run([sys.executable, "-I", "-B", str(HERE / "g12.py"), "stage1", *sum(
            ([f"--{k}", d] for k in ("stage", "train", "records-tar", "release", "qwen", "vintern", "out")), [])],
            capture_output=True, text=True, env=env, cwd=d)
        assert r.returncode != 0 and "QWEN_MAX_PIXELS" in r.stderr and "Traceback" not in r.stderr, r.stderr[-800:]
        r = subprocess.run([sys.executable, "-I", "-B", str(HERE / "s35.py"), "pass", "--feats", d, "--out", f"{d}/o"],
                           capture_output=True, text=True, env=env, cwd=d)
        assert r.returncode != 0 and "REFUSED a feature file is missing" in r.stderr and "Traceback" not in r.stderr, \
            r.stderr[-800:]


def test_stage1_env_and_model_bindings():
    import argparse
    import m0
    from o31 import stage1
    saved = {k: os.environ.get(k) for k in ("QWEN_MAX_PIXELS", "HF_HUB_OFFLINE", "HF_HOME")}
    try:
        os.environ.pop("QWEN_MAX_PIXELS", None)
        os.environ["HF_HUB_OFFLINE"] = "1"
        stage1.check_env()
        os.environ["QWEN_MAX_PIXELS"] = str(512 * 784)
        _raises(stage1.check_env, "QWEN_MAX_PIXELS")
        os.environ.pop("QWEN_MAX_PIXELS")
        os.environ.pop("HF_HUB_OFFLINE")
        _raises(stage1.check_env, "HF_HUB_OFFLINE")
        os.environ["HF_HUB_OFFLINE"] = "1"
        pin, stage1.TRANSFORMERS = stage1.TRANSFORMERS, "9.9.9"
        try:
            _raises(stage1.check_env, "needs transformers 9.9.9")
        finally:
            stage1.TRANSFORMERS = pin
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            os.environ["HF_HOME"] = str(d / "hf")
            snap = d / "hf/hub/models--Qwen--Qwen2.5-VL-7B-Instruct/snapshots" / stage1.QWEN["revision"]
            snap.mkdir(parents=True)
            _raises(lambda: stage1.check_qwen(snap), "HF cache")  # no refs/main
            (snap.parent.parent / "refs").mkdir()
            (snap.parent.parent / "refs/main").write_text("0" * 40)
            _raises(lambda: stage1.check_qwen(snap), "HF cache")  # refs/main is not the pin (A16)
            (snap.parent.parent / "refs/main").write_text(stage1.QWEN["revision"])
            _raises(lambda: stage1.check_qwen(snap), "pinned file")
            away = d / "copy/hub/models--Qwen--Qwen2.5-VL-7B-Instruct/snapshots" / stage1.QWEN["revision"]
            away.mkdir(parents=True)
            _raises(lambda: stage1.check_qwen(away), "not the HF_HOME cache")  # W7: checked != loaded
            vin = d / "hf/hub/models--5CD-AI--Vintern-1B-v3_5/snapshots" / stage1.VINTERN["revision"]
            vin.mkdir(parents=True)
            stage1.check_vintern(vin)
            _raises(lambda: stage1.check_vintern(d / "copy" / vin.name), "not the HF_HOME cache")
            g = _g12()
            ns = argparse.Namespace(stage=d, train=d, records_tar=d, release=d / "rel", qwen=snap, vintern=d / vin.name,
                                    out=d / "o")
            keep = stage1.check_env, stage1.check_qwen, m0.check_model
            try:
                stage1.check_env = stage1.check_qwen = lambda *a: None

                def sentinel(_snap):
                    raise SystemExit("SENTINEL m0.check_model")
                m0.check_model = sentinel
                _raises(lambda: g.cmd_stage1(ns), "not the HF_HOME cache")  # g12 binds Vintern before its pins
                ns.vintern = vin
                _raises(lambda: g.cmd_stage1(ns), "SENTINEL")  # C02: the Vintern pins are checked
                m0.check_model = lambda *a: None
                seen = []

                def rel(tree):
                    seen.append(tree)
                    raise SystemExit("SENTINEL use_release")
                keep_rel, stage1.use_release = stage1.use_release, rel
                try:
                    _raises(lambda: g.cmd_stage1(ns), "SENTINEL use_release")  # F1 (CC-521r2): g12 loads the 1f30d09 tree
                finally:
                    stage1.use_release = keep_rel
                assert seen == [ns.release]
            finally:
                stage1.check_env, stage1.check_qwen, m0.check_model = keep
    finally:
        for k, v in saved.items():
            os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)


# ------------------------------------------------------------------ §3.5 launcher (W3)
def _s35():
    import importlib.util
    spec = importlib.util.spec_from_file_location("s35_under_test", HERE / "s35.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_s35_sets_and_pins():
    from o31 import stage1
    assert overlap.EXPECT_N == {"pool": 3767, "ktvic_test": 558, "uit_test": 231, "karpathy_test": 5000, "tier3": 4224}
    for k in ("ktvic_test", "uit_test", "karpathy_test"):
        rows = overlap.set_rows(k)
        assert len(rows) == overlap.EXPECT_N[k] and all((r[2] is None) == (k == "karpathy_test") for r in rows)
    assert overlap.set_rows("karpathy_test")[0][1].startswith("COCO_val2014_")
    saved = dict(overlap.LISTS)
    try:
        overlap.LISTS["uit_test"] = (saved["uit_test"][0], "0" * 64, 2)
        _raises(lambda: overlap.set_rows("uit_test"), "differs from its pin")
    finally:
        overlap.LISTS.update(saved)
    items = _train_items()
    items[0]["file_name"], items[1]["file_name"] = stage1.TWINS
    pool = overlap.set_rows("pool", items)
    assert len(pool) == 3767 and not set(stage1.TWINS) & {r[0] for r in pool} and pool == sorted(pool)
    _raises(lambda: overlap.set_rows("pool", _train_items()), "FAULT")
    assert overlap.KV_FEATS_SHA.startswith("9783f7a6")
    import w25
    assert w25.CEN_FEATS["coco_kval"] == overlap.KV_FEATS_SHA


def test_s35_feats_checks():
    import w25
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        sscd = d / "sscd.pt"
        sscd.write_bytes(b"stand-in weights")
        shas = [_png(d / f"{k}.png", k) for k in range(3)]

        def feat(paths, sscd_path, workers=4, unreadable=()):
            n = len(paths)
            return {"sha": [hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in paths],
                    **{k: np.arange(n, dtype=np.uint64) for k in ("phash", "dhash", "phash_m", "dhash_m")},
                    "sscd": np.eye(n, 512, dtype=np.float32), "unreadable": list(unreadable)}
        rows = [(str(k), f"{k}.png", shas[k] if k else None) for k in range(3)]
        _raises(lambda: overlap.feats("x", rows, d, sscd, d / "a.npz", features=feat), "9f26bd4c")
        saved = w25.SSCD_SHA
        w25.SSCD_SHA = hashlib.sha256(sscd.read_bytes()).hexdigest()
        try:
            assert overlap.feats("x", rows, d, sscd, d / "a.npz", features=feat) == {"set": "x", "n": 3}
            f = w25.load(d / "a.npz")
            assert f["ids"] == ["0", "1", "2"] and f["sha"] == shas and not f["unreadable"]
            _raises(lambda: overlap.feats("x", rows, d, sscd, d / "a.npz", features=feat), "REFUSED")
            bad = [rows[0], (rows[1][0], rows[1][1], "0" * 64), rows[2]]
            _raises(lambda: overlap.feats("x", bad, d, sscd, d / "b.npz", features=feat), "differs from the sha")
            un = lambda *a, **k: feat(*a, unreadable=(1,), **k)  # noqa: E731
            _raises(lambda: overlap.feats("x", rows, d, sscd, d / "c.npz", features=un), "cannot be hashed")
        finally:
            w25.SSCD_SHA = saved
        s = _s35()
        (d / "t.json").write_text("{}")
        _raises(lambda: s.main(["feats", "--set", "pool", "--images", str(d), "--sscd", str(sscd), "--train",
                                str(d / "t.json"), "--out", str(d / "p.npz")]), "72ee9b57")


def _save_feats(path, f):
    repo()
    import w25
    w25.save(path, f["ids"], {**f, "unreadable": []}, set=path.stem)


def test_s35_kv_rows():
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        n = 4230
        f = _feats(list(range(n)), [f"s{k}" for k in range(n)], range(n), range(n), np.eye(n, 4, dtype=np.float32))
        _save_feats(d / "kval.npz", f)
        _raises(lambda: overlap.kv_feats(d / "kval.npz", d / "kv.npz", kv_ids=lambda: set(range(4224))), "9783f7a6")
        saved = overlap.KV_FEATS_SHA
        overlap.KV_FEATS_SHA = hashlib.sha256((d / "kval.npz").read_bytes()).hexdigest()
        try:
            want = set(range(3, 4227))
            assert overlap.kv_feats(d / "kval.npz", d / "kv.npz", kv_ids=lambda: want)["n"] == 4224
            import w25
            got = w25.load(d / "kv.npz")
            assert set(got["ids"]) == {str(i) for i in want} and got["sha"][0] == "s3" and int(got["phash"][0]) == 3
            _raises(lambda: overlap.kv_feats(d / "kval.npz", d / "kv2.npz", kv_ids=lambda: set(range(4226, 4230 + 4220))),
                    "FAULT KV-4,224")
            _raises(lambda: overlap.kv_feats(d / "kval.npz", d / "kv3.npz", kv_ids=lambda: set(range(4000))),
                    "FAULT KV-4,224")
        finally:
            overlap.KV_FEATS_SHA = saved


def test_s35_pass_exclude_file():
    from o31 import stage1
    far = 0xFFFFFFFFFFFFFFFF
    sets = {"pool": _feats(["a.jpg", "b.jpg", "c.jpg"], ["s0", "s1", "s2"], [1, 2, 3], [1, 2, 3],
                           [_unit(1, 0, 0, 0), _unit(0, 1, 0, 0), _unit(0, 0, 1, 0)]),
            "ktvic_test": _feats(["k0"], ["s1"], [far], [far], [_unit(0, 0, 0, 1)]),  # b.jpg: byte twin
            "uit_test": _feats(["u0"], ["su"], [0x0F0F0F0F0F0F0F0F], [0x0F0F0F0F0F0F0F0F], [_unit(0, 1, 1, 0)]),
            "karpathy_test": _feats(["c0"], ["sc"], [far], [far], [_unit(0, 0, 0, 1)]),
            "tier3": _feats(["9"], ["s2"], [far], [far], [_unit(0, 0, 0, 1)])}  # c.jpg: byte twin of a KV image
    expect = {k: len(v["ids"]) for k, v in sets.items()}
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        for k, f in sets.items():
            _save_feats(d / f"{k}.npz", f)
        files = {k: d / f"{k}.npz" for k in sets}
        rec = overlap.run_pass(files, d / "out", expect=expect)
        assert rec["removed"]["pool"] == ["b.jpg", "c.jpg"] and rec["removed"]["tier3"] == []
        assert (d / "out/exclude_p1.txt").read_text().split() == sorted(["b.jpg", "c.jpg", *stage1.TWINS])
        assert rec["n_exclude_p1"] == 4 and set(rec["inputs_sha256"]) == set(sets)
        _raises(lambda: overlap.run_pass({k: v for k, v in files.items() if k != "tier3"}, d / "o2", expect=expect),
                "REFUSED")
        _raises(lambda: overlap.run_pass(files, d / "o3", expect={**expect, "pool": 4}), "FAULT pool")
        _raises(lambda: overlap.run_pass(files, d / "o4"), "FAULT")  # the registered counts
        dup = dict(sets["karpathy_test"], ids=["c0", "c0"], sha=["sc", "sd"])
        dup = {k: (np.concatenate([v, v]) if isinstance(v, np.ndarray) else v) for k, v in dup.items()}
        _save_feats(d / "dup.npz", dup)
        _raises(lambda: overlap.run_pass({**files, "karpathy_test": d / "dup.npz"}, d / "o5",
                                         expect={**expect, "karpathy_test": 2}), "distinct")  # N3 (B09)



# ------------------------------------------------------------------ PKG1 (ERRATUM_O31_4, ERRATUM_O31_5): C06, C23, C24, C22, C13
_GRID_FAMS = {"V": ["vintern"], "V+I": ["vintern", "internvl3"]}


def _k0f(R, P=None, sh=None, s1=(36.6, 42.6, "S1"), complete=True):
    """A P1-form k0.json (30 points in E7 order, real op form) with the decision of the committed gate.choose."""
    pts = [{"op": [a, r, list(f)], "R": R[i], "P": P[i] if P else 41.0, "sft_sha256": sh[i] if sh else f"h{i}",
            "store": f"p{i:02d}"} for i, (a, r, f) in enumerate(verify.grid())]
    s = {"R": s1[0], "P": s1[1], "sft_sha256": s1[2], "store": "S1"}
    c = gate.choose(pts, s)
    k = {"s1": s, "points": pts, "complete": complete, "decision": c if complete else None,
         "preview_no_verdict": None if complete else c}
    return json.loads(json.dumps(k))  # as json.loads returns it (E4-1)


def _base_R():
    return [44 - 10 * (a - .5) + r if f == ("vintern",) else 50 - 10 * (a - .5) + r for a, r, f in verify.grid()]


def _ruling1_cases():
    """The fixtures of CC-525r2a ruling 1 (parta_adv.py), in the real k0.json form; expected results from the text."""
    C = {}
    C["distinct stores"] = (_k0f(_base_R()), "IDENTIFIED")
    C["OP* = OP_mid"] = (_k0f([30.0] * 15 + [48.0] * 15), "NOT_IDENTIFIED")
    C["all 30 one store"] = (_k0f([48.0] * 30, sh=["X"] * 30), "NOT_IDENTIFIED")
    C["three grid stores"] = (_k0f([37.5] * 10 + [42.3] * 10 + [48.0] * 10, sh=["A"] * 10 + ["B"] * 10 + ["C"] * 10),
                              "NOT_IDENTIFIED")
    C["label order != R order"] = (_k0f([38.0] * 8 + [40.0] * 7 + [44.0] * 8 + [48.0] * 7,
                                        sh=["A"] * 8 + ["B"] * 7 + ["C"] * 8 + ["D"] * 7), "IDENTIFIED")
    R = [30.0] * 30
    R[29], R[5], R[12], R[20] = 48.0, 44.0, 41.0, 46.5
    C["OP_25 beyond OP_mid"] = (_k0f(R), "IDENTIFIED")
    R = [36.0] * 30
    R[3], R[20], R[29], R[10], R[25] = 39.0, 39.9, 48.0, 42.3, 45.15
    P = [41.0] * 30
    P[3], P[20] = 40.0, 41.5
    C["decimal tie, P differs"] = (_k0f(R, P), "IDENTIFIED")
    C["decimal tie, P equal"] = (_k0f(R), "IDENTIFIED")
    C["b == a"] = (_k0f([47.5] + [30.0] * 29, s1=(47.5, 42.6, "S1")), "NOT_IDENTIFIED")
    R = [47.2] + [60.0] * 14 + [30.0] * 15
    P = [41.0] + [10.0] * 14 + [41.0] * 15
    C["b < a"] = (_k0f(R, P, s1=(55.0, 42.6, "S1")), "NOT_IDENTIFIED")
    C["K0 FAIL (no feasible)"] = (_k0f(_base_R(), P=[30.0] * 30), "NOT RUN")
    C["K0 FAIL (R < 47.1)"] = (_k0f([x - 10 for x in _base_R()], P=[38.0 if i % 2 else 41.0 for i in range(30)]), "NOT RUN")
    R, P, sh = [30.0] * 30, [41.0] * 30, [f"h{i}" for i in range(30)]
    R[4], P[4], sh[4] = 36.6, 42.6, "S1"
    R[29], P[29] = 48.0, 40.8
    R[25] = R[26] = 55.0
    P[25] = P[26] = 30.0
    C["OP_mid byte twin of S1"] = (_k0f(R, P, sh), "NOT_IDENTIFIED")
    return C


def _dyadic(Pa, Pb, ia, ib, same_r=None):
    R = [30.0] * 30
    R[29], R[14], R[27] = 48.5, 42.5, 45.5
    if same_r:
        R[same_r[0]] = R[same_r[1]] = 39.5
    else:
        R[ia], R[ib] = 39.25, 39.75
    P = [41.0] * 30
    if not same_r:
        P[ia], P[ib] = Pa, Pb
    return _k0f(R, P, s1=(36.5, 42.6, "S1"))


def test_points_ruling1_fixtures():
    for name, (k, want) in _ruling1_cases().items():
        got = points.extra_points(k)
        assert got["result"] == want, (name, got["result"], got["reason"])
    by_r = points.extra_points(_ruling1_cases()["label order != R order"][0])
    assert by_r["order_by_R"] != by_r["order_by_label"] and by_r["order_by_R"][0] == "OP_strict"
    beyond = points.extra_points(_ruling1_cases()["OP_25 beyond OP_mid"][0])
    assert beyond["order_by_R"].index("OP_25") > beyond["order_by_R"].index("OP_mid"), beyond["order_by_R"]
    same = points.extra_points(_ruling1_cases()["OP* = OP_mid"][0])
    assert 0.0 in same["gaps"] and same["reason"].startswith("adjacent")
    one = points.extra_points(_ruling1_cases()["all 30 one store"][0])
    assert "step 4" in one["reason"] and one["op_25"] is None
    three = points.extra_points(_ruling1_cases()["three grid stores"][0])
    assert "step 5" in three["reason"] and three["op_25"] is not None


def test_points_ieee_double_tie_and_tie_levels():
    eq = points.extra_points(_ruling1_cases()["decimal tie, P equal"][0])
    assert eq["op_25"]["grid_index"] == 20 and eq["t25"] == 36.6 + 0.25 * (48.0 - 36.6)  # doubles: 39.9 is nearer
    pd = points.extra_points(_ruling1_cases()["decimal tie, P differs"][0])
    assert pd["op_25"]["grid_index"] == 20
    assert points.extra_points(_dyadic(40.9, 41.3, 3, 20))["op_25"]["grid_index"] == 20  # level 1: higher P
    assert points.extra_points(_dyadic(41.3, 40.9, 3, 20))["op_25"]["grid_index"] == 3
    assert points.extra_points(_dyadic(41.0, 41.0, 20, 3))["op_25"]["grid_index"] == 3  # level 2: earlier grid point
    assert points.extra_points(_dyadic(0, 0, 0, 0, same_r=(7, 22)))["op_25"]["grid_index"] == 7


def test_points_floor_not_applied_and_shas_excluded():
    R = [30.0] * 30
    R[29], R[14], R[27], R[3] = 48.5, 42.5, 45.5, 39.5
    P = [41.0] * 30
    P[3] = 20.0  # far below P_floor; still eligible (E4-2 step 3)
    k = _k0f(R, P, s1=(36.5, 42.6, "S1"))
    got = points.extra_points(k)
    assert got["op_25"]["grid_index"] == 3 and got["result"] == "IDENTIFIED"
    sh = [f"h{i}" for i in range(30)]
    sh[2] = k["decision"]["op_mid"]["sft_sha256"]  # a byte twin of OP_mid lies on t25: never eligible
    R2 = list(R)
    R2[2], R2[3] = 39.5, 39.0
    P2 = list(P)
    P2[3] = 41.0
    got = points.extra_points(_k0f(R2, P2, sh, s1=(36.5, 42.6, "S1")))
    assert got["op_25"]["grid_index"] == 3, got["op_25"]


def test_points_equal_r_in_label_order():
    """OP_mid (grid index 5) and OP_25 (grid index 9) share R 42.5: the R order keeps the label order (E4-3)."""
    R = [30.0] * 30
    R[29], R[27], R[5], R[9] = 48.5, 45.5, 42.5, 42.5
    got = points.extra_points(_k0f(R, s1=(36.5, 42.6, "S1")))
    assert got["five"]["OP_mid"]["grid_index"] == 5 and got["five"]["OP_25"]["grid_index"] == 9
    assert got["order_by_R"] == ["OP_strict", "OP_25", "OP_mid", "OP_75", "OP*"] and got["result"] == "NOT_IDENTIFIED"
    assert [e["label"] for e in got["five_in_R_order"]] == got["order_by_R"]
    assert [e["label"] for e in got["five_in_label_order"]] == list(points.LABELS)
    lab = points.extra_points(_ruling1_cases()["label order != R order"][0])
    assert [e["R"] for e in lab["five_in_R_order"]] == sorted(e["R"] for e in lab["five_in_label_order"])


def test_points_refuses_preview_and_bad_order():
    k = _k0f(_base_R(), complete=False)
    _raises(lambda: points.extra_points(k), "REFUSED not P1")
    k = _k0f(_base_R())
    k["decision"] = None
    _raises(lambda: points.extra_points(k), "REFUSED not P1")
    k = _k0f(_base_R())
    k["points"] = k["points"][::-1]
    _raises(lambda: points.extra_points(k), "E7 order")


def test_points_edge_row():
    k = _k0f(_base_R())
    e = points.edge_row(k)
    assert k["decision"]["op_star"]["op"] == [0.5, 0.3, ["vintern", "internvl3"]] and e["edge"] is True
    for a_, r_, want in ((0.7, 0.2, False), (0.9, 0.2, True), (0.5, 0.2, True), (0.7, 0.1, True), (0.7, 0.3, True),
                         (0.6, 0.2, False)):
        R = [30.0] * 30
        R[[i for i, (a, r, f) in enumerate(verify.grid()) if (a, r, f) == (a_, r_, ("vintern", "internvl3"))][0]] = 48.0
        assert points.edge_row(_k0f(R))["edge"] is want, (a_, r_)
    assert points.edge_row(_k0f(_base_R(), P=[30.0] * 30))["edge"] is None


def _ops5_dir(d, k0, name="k0.json"):
    p = Path(d) / name
    p.write_text(json.dumps(k0))
    return p


def _run_ops5(*args):
    env = {**os.environ, "O31_SRC": os.environ.get("O31_SRC", str(HERE / "src"))}
    return subprocess.run([sys.executable, "-I", "-B", str(HERE / "ops5.py"), *map(str, args)], capture_output=True,
                          text=True, env=env)


def test_ops5_writer_once_from_one_p1_file():
    with tempfile.TemporaryDirectory() as d:
        k0 = _k0f(_base_R())
        kp = _ops5_dir(d, k0)
        r = _run_ops5("--k0", kp, "--out", f"{d}/o")
        assert r.returncode == 0, r.stderr[-800:]
        body = json.loads(Path(f"{d}/o/ops5.json").read_text())
        assert {k: body[k] for k in points.extra_points(k0)} == json.loads(json.dumps(points.extra_points(k0)))
        assert body["k0_sha256"] == hashlib.sha256(kp.read_bytes()).hexdigest() and body["result"] == "IDENTIFIED"
        sha = hashlib.sha256(Path(f"{d}/o/ops5.json").read_bytes()).hexdigest()
        assert Path(f"{d}/o/ops5.json.sha256").read_text().split()[0] == sha and sha in r.stdout
        assert body["edge_row_E4_5"]["edge"] is True
        before = Path(f"{d}/o/ops5.json").read_bytes()
        r = _run_ops5("--k0", kp, "--out", f"{d}/o")
        assert r.returncode != 0 and Path(f"{d}/o/ops5.json").read_bytes() == before  # written once
        r = _run_ops5("--k0", kp, "--k0", _ops5_dir(d, k0, "k0b.json"), "--out", f"{d}/two")
        assert r.returncode != 0 and "one k0.json" in r.stderr and not Path(f"{d}/two/ops5.json").exists()
        r = _run_ops5("--k0", _ops5_dir(d, _k0f(_base_R(), complete=False), "prev.json"), "--out", f"{d}/prev")
        assert r.returncode != 0 and "REFUSED not P1" in r.stderr and not Path(f"{d}/prev/ops5.json").exists()
        bad = _k0f(_base_R())
        bad["points"] = bad["points"][:29]
        r = _run_ops5("--k0", _ops5_dir(d, bad, "bad.json"), "--out", f"{d}/bad")
        assert r.returncode != 0 and not Path(f"{d}/bad/ops5.json").exists()  # nothing written before C06 returns


def _all18():
    """The 18 fixture cases of CC-525r2a ruling 1 with their results under the committed text (a preview is refused)."""
    c = dict(_ruling1_cases())
    c["dyadic level 1 (a)"] = (_dyadic(40.9, 41.3, 3, 20), "IDENTIFIED")
    c["dyadic level 1 (b)"] = (_dyadic(41.3, 40.9, 3, 20), "IDENTIFIED")
    c["dyadic level 2"] = (_dyadic(41.0, 41.0, 20, 3), "IDENTIFIED")
    c["identical R, distinct shas"] = (_dyadic(0, 0, 0, 0, same_r=(7, 22)), "IDENTIFIED")
    c["P1 file incomplete"] = (_k0f(_base_R(), complete=False), "REFUSED")
    return c


def test_ops5_equals_c06_on_the_18_fixtures():
    import importlib.util
    spec = importlib.util.spec_from_file_location("ops5_under_test", HERE / "ops5.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    cases = _all18()
    assert len(cases) == 18
    with tempfile.TemporaryDirectory() as d:
        for n, (name, (k0, want)) in enumerate(cases.items()):
            kp, out = _ops5_dir(d, k0, f"k{n}.json"), Path(d) / f"o{n}"
            if want == "REFUSED":
                _raises(lambda: m.main(["--k0", str(kp), "--out", str(out)]), "REFUSED not P1")
                assert not (out / "ops5.json").exists()
                continue
            with contextlib.redirect_stdout(io.StringIO()):
                assert m.main(["--k0", str(kp), "--out", str(out)]) == 0
            body = json.loads((out / "ops5.json").read_text())
            ref = json.loads(json.dumps(points.extra_points(k0)))
            assert body["result"] == want and {k: body[k] for k in ref} == ref, name
            assert (out / "ops5.json.sha256").read_text().split()[0] == hashlib.sha256((out / "ops5.json").read_bytes()).hexdigest()


def _ops5_file(d, k0=None):
    k0 = k0 or _k0f(_base_R())
    _run_ops5("--k0", _ops5_dir(d, k0), "--out", d)
    return Path(d) / "ops5.json"


def test_require_identified_guard():
    with tempfile.TemporaryDirectory() as d:
        o = _ops5_file(d)
        rec = json.loads(o.read_text())
        st = Path(d) / "sft.jsonl"
        st.write_text("invented store row\n")
        _raises(lambda: points.require_identified(o, "OP_25", st), "not the OP_25 store")
        rec_sha = hashlib.sha256(st.read_bytes()).hexdigest()
        rec["five"]["OP_25"]["sft_sha256"] = rec_sha
        o2 = Path(d) / "o2"
        o2.mkdir()
        (o2 / "ops5.json").write_text(json.dumps(rec))
        _raises(lambda: points.require_identified(o2 / "ops5.json", "OP_25", st), "sha256")  # no sha line
        (o2 / "ops5.json.sha256").write_text(hashlib.sha256((o2 / "ops5.json").read_bytes()).hexdigest() + "  ops5.json\n")
        assert points.require_identified(o2 / "ops5.json", "OP_25", st)["sft_sha256"] == rec_sha
        _raises(lambda: points.require_identified(o2 / "ops5.json", "OP_mid", st), "not an E-B3 extra point")
        rec["result"] = "NOT_IDENTIFIED"
        (o2 / "ops5.json").write_text(json.dumps(rec))
        (o2 / "ops5.json.sha256").write_text(hashlib.sha256((o2 / "ops5.json").read_bytes()).hexdigest() + "  ops5.json\n")
        _raises(lambda: points.require_identified(o2 / "ops5.json", "OP_25", st), "not IDENTIFIED")


def _t4_ops5(order):
    return {"schema": points.SCHEMA, "result": "IDENTIFIED", "order_by_R": order,
            "order_by_label": list(points.LABELS)}


def _t4_cols(n=40, seed=3):
    rng = np.random.default_rng(seed)
    g = rng.integers(1, 5, n).astype(float)
    tp = {}
    for j, s in enumerate(("S1", "OP_25", "A-1", "OP_75", "S2")):
        tp[s] = np.minimum(g, rng.binomial(g.astype(int), 0.3 + 0.1 * j)).astype(float)
    return {"g": g, "tp": tp}


def test_t4_statistic_by_hand():
    cols = _t4_cols()
    order = ["OP_strict", "OP_25", "OP_mid", "OP_75", "OP*"]
    res = t4.t4(_t4_ops5(order), lambda: cols, [40.0, 41.0, 43.0], [50.0, 52.0, 51.0], vk_ddof=1, b=300, seed=7)
    g = cols["g"]
    stu = [t4.STUDENT[x] for x in order]
    reps = [[] for _ in range(4)]
    for idx in metrics.index_chunks(len(g), 300, 7):
        r = [100 * cols["tp"][s][idx].sum(1) / g[idx].sum(1) for s in stu]
        for k in range(4):
            reps[k].append(r[k + 1] - r[k])
    v = [float(np.var(np.concatenate(x), ddof=1)) for x in reps]
    s2 = (np.var([40.0, 41.0, 43.0], ddof=1) + np.var([50.0, 52.0, 51.0], ddof=1)) / 2
    pr = [100 * cols["tp"][s].sum() / g.sum() for s in stu]
    z = [(pr[k + 1] - pr[k]) / math.sqrt(v[k] + 2 * s2) for k in range(4)]
    assert res["label"] == "COMPUTED" and abs(res["sigma2_seed"] - s2) < 1e-12
    assert t4.STUDENT == {"OP_strict": "S1", "OP_25": "OP_25", "OP_mid": "A-1", "OP_75": "OP_75", "OP*": "S2"}  # E-B3
    assert all(abs(a - b) < 1e-9 for a, b in zip(res["V"], v)) and all(abs(a - b) < 1e-9 for a, b in zip(res["z"], z))
    assert abs(res["p"] - max(1 - 0.5 * (1 + math.erf(x / math.sqrt(2))) for x in z)) < 1e-12
    assert abs(t4.sigma2_seed([1.0, 2.0, 3.0], [2.0, 4.0, 6.0]) - 2.5) < 1e-12
    assert abs(t4.phi(0.0) - 0.5) < 1e-15 and abs(t4.phi(1.96) - 0.9750021048517795) < 1e-12


def test_t4_order_from_ops5_and_refusals():
    cols = _t4_cols()
    order = ["OP_25", "OP_strict", "OP_mid", "OP*", "OP_75"]  # R order differs from the label order
    res = t4.t4(_t4_ops5(order), lambda: cols, [40.0, 41.0, 43.0], [50.0, 52.0, 51.0], vk_ddof=1, b=50, seed=1)
    g = cols["g"]
    pr = [100 * cols["tp"][t4.STUDENT[x]].sum() / g.sum() for x in order]
    assert res["Delta"] == [pr[k + 1] - pr[k] for k in range(4)] and res["order_by_R"] == order

    def boom():
        raise AssertionError("decodes read although ops5.json is not IDENTIFIED")
    for lab in ("NOT_IDENTIFIED", "NOT RUN"):
        r = t4.t4({"schema": points.SCHEMA, "result": lab}, boom, [], [], vk_ddof=None)
        assert r["label"] == lab and r["p"] == 1.0
    _raises(lambda: t4.t4(_t4_ops5(order), lambda: cols, [1.0, 2.0, 3.0], [1.0, 2.0, 3.0]), "ddof of V_k")


def test_t4_zero_denominator_at_any_k():
    cols = _t4_cols()
    cols["tp"]["A-1"] = cols["tp"]["OP_25"].copy()  # k = 2 has Delta = 0 in every replicate: V_2 = 0
    order = ["OP_strict", "OP_25", "OP_mid", "OP_75", "OP*"]
    res = t4.t4(_t4_ops5(order), lambda: cols, [40.0, 40.0, 40.0], [50.0, 50.0, 50.0], vk_ddof=1, b=50, seed=1)
    assert res["label"] == "NOT_IDENTIFIED" and res["p"] == 1.0 and res["V"][1] == 0.0 and res["V"][0] > 0


def test_t4_reads_ops5_only():
    with tempfile.TemporaryDirectory() as d:
        o = _ops5_file(d)
        assert t4.load_ops5(o)["result"] == "IDENTIFIED"
        k = Path(d) / "k0.json"
        _raises(lambda: t4.load_ops5(k), "never a k0.json")
        (Path(d) / "ops5.json.sha256").write_text("0" * 64 + "  ops5.json\n")
        _raises(lambda: t4.load_ops5(o), "sha256")


def _a8_records():
    heads = ["chó", "mèo", "xe máy", "bàn", "ghế", "ô tô", "con ngựa", "cây", "quả bóng", "tivi", "cái ô", "xe đạp"]
    recs = []
    for i in range(3):
        r = _fair_rec(heads)
        r.update(image_id=str(i), file_name=f"{i}.jpg", reference_captions=[f"Mây tím có {h} lơ lửng." for h in heads[:4]])
        for j, p in enumerate(r["propositions"]):
            p["evidence"] = {"probes": [{"model": VIN, "question_vi": f"Trong ảnh có {heads[j]} không?"}]}
        recs.append(r)
    return recs


def test_a8_is_s1_arm_with_the_scaled_budget():
    recs, tab = _k0_records()
    s1 = gate.run_k0(recs, {"vintern": tab})["s1"]
    mine = a8.arm_store(recs, False, "S1", None)
    keys = ("R", "P", "rows", "sft_sha256", "uncap", "mean_budget", "store", "n")
    assert {k: mine[k] for k in keys} == {k: s1[k] for k in keys}
    recs = _a8_records()
    unc, _ = store.uncap(recs)
    rows, rep = store.rebuild(unc, scaled=True)
    rows9, _ = store.rebuild(unc, scaled=False)
    with tempfile.TemporaryDirectory() as d:
        got = a8.a8_store(recs, d)
        assert got["sft_sha256"] == store.store_sha(rows) != store.store_sha(rows9) and got["store"] == "A8"
        assert got["mean_budget"] == 15 and (Path(d) / "A8" / "sft.jsonl").exists()
        assert hashlib.sha256((Path(d) / "A8" / "sft.jsonl").read_bytes()).hexdigest() == got["sft_sha256"]
    assert [p["verification"]["status"] for p in recs[0]["propositions"]] == ["SUPPORTED"] * 12  # caller unchanged


def test_a8_launcher_refuses_overwrite():
    env = {**os.environ, "O31_SRC": os.environ.get("O31_SRC", str(HERE / "src"))}
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "rec").mkdir()
        for r in _a8_records():
            (Path(d) / "rec" / f"{r['image_id']}.json").write_text(json.dumps(r, ensure_ascii=False), encoding="utf-8")
        (Path(d) / "ex.txt").write_text("2.jpg\n")
        cmd = [sys.executable, "-I", "-B", str(HERE / "a8store.py"), "--records", f"{d}/rec", "--exclude", f"{d}/ex.txt",
               "--store-dir", f"{d}/st", "--out", f"{d}/a8.json"]
        r = subprocess.run(cmd, capture_output=True, text=True, env=env)
        assert r.returncode == 0, r.stderr[-800:]
        res = json.loads(Path(f"{d}/a8.json").read_text())
        assert res["inputs"]["n_records"] == 2 and res["inputs"]["n_excluded"] == 1 and "Mây" not in json.dumps(res)
        r = subprocess.run(cmd, capture_output=True, text=True, env=env)
        assert r.returncode != 0 and "exists" in r.stderr


_PA_CAPS = ["Chó tím ngủ cạnh ghế bay, rồi một chiếc ô tô nhỏ ghé qua.", "Mèo bạc ôm tivi trên bàn đá.",
            "Xe đạp hồng chở chó lùn qua cây cầu mây."]


def _pa_inputs(d, n=10):
    from PIL import Image
    d = Path(d)
    (d / "img").mkdir(exist_ok=True)
    items, preds = [], {}
    for k in range(n):
        f = f"im{k:03d}.png"
        Image.new("RGB", (8, 8), (k * 20 % 255, 9, 9)).save(d / "img" / f)
        items.append((f"id{k}", f, hashlib.sha256((d / "img" / f).read_bytes()).hexdigest()))
        preds[f"id{k}"] = _PA_CAPS[k % 3]
    pp = d / "s0.preds.json"
    pp.write_text(json.dumps(preds, ensure_ascii=False), encoding="utf-8")
    (d / "s0.preds.json.sha256").write_text(hashlib.sha256(pp.read_bytes()).hexdigest() + "  s0.preds.json\n")
    return items, pp


def test_g3v_pa_builder_q_plus_on_matched_phrase():
    with tempfile.TemporaryDirectory() as d:
        items, pp = _pa_inputs(d)
        preds = vcoco.read_decode(pp, items)
        work, units = vcoco.pa_work(preds, items)
        assert [f for f, _ in work] == sorted(f for _i, f, _h in items)
        props = extract.entity_propositions(_PA_CAPS[0])
        assert units[0]["classes"] == [p["cls"] for p in props] == extract.ordered_classes(_PA_CAPS[0])
        assert [q for _k, q in work[0][1]] == [f"Trong ảnh có {p['text_vi']} không" for p in props]
        repo()
        from rescap.pipeline.verify import build_questions
        assert work[0][1][0][1] == build_questions({"type": "entity", "subject": {"text_vi": props[0]["text_vi"]}})[0]
        assert all(k == verify.qkey(q) for _f, qs in work for k, q in qs)
        pp.write_text(pp.read_text(encoding="utf-8") + " ", encoding="utf-8")
        _raises(lambda: vcoco.read_decode(pp, items), "sidecar")
        _raises(lambda: vcoco.check_images(items, Path(d) / "img", set()), "not the registered")
        assert vcoco.check_images(items, Path(d) / "img", {h for _i, _f, h in items}) is None


def _g3v_run(d, items, pp, fam_done=("vintern", "internvl3")):
    preds = vcoco.read_decode(pp, items)
    work, _units = vcoco.pa_work(preds, items)
    rc = {}
    for f in fam_done:
        rc[f] = vcoco.run_family(_fake_probe(), work, Path(d) / "g3v", f, lambda n: n)
    return rc


def test_g3v_job_clock_cap_and_k1():
    with tempfile.TemporaryDirectory() as d:
        items, pp = _pa_inputs(d)
        (Path(d) / "K1_fired.json").write_text('{"fired": true}')  # G3v runs whatever K1 shows (G-5)
        assert _g3v_run(d, items, pp) == {"vintern": 0, "internvl3": 0}
        st = vcoco.status(Path(d) / "g3v")
        assert st == {"vintern": "DONE", "internvl3": "DONE", "row": "DONE"}
        t0 = json.loads((Path(d) / "g3v" / "launch.json").read_text())["t0"]
        assert all(json.loads((Path(d) / "g3v" / f / "launch.json").read_text())["t0"] == t0 for f in vcoco.FAMILIES)
    with tempfile.TemporaryDirectory() as d:
        items, pp = _pa_inputs(d)
        root = Path(d) / "g3v"
        root.mkdir()
        (root / "launch.json").write_text(json.dumps({"t0": time.time() - 2 * 3600, "job": "G3v", "cap_h": 1.0}))
        assert _g3v_run(d, items, pp, ("vintern",)) == {"vintern": 4}
        assert vcoco.status(root)["row"] == "NOT RUN"
    with tempfile.TemporaryDirectory() as d:
        items, pp = _pa_inputs(d)
        root = Path(d) / "g3v"
        root.mkdir()
        (root / "launch.json").write_text(json.dumps({"t0": time.time(), "job": "G3"}))
        _raises(lambda: _g3v_run(d, items, pp, ("vintern",)), "clock of job")
        (root / "launch.json").write_text(json.dumps({"t0": time.time(), "job": "G3v"}))
        (root / "vintern").mkdir()
        (root / "vintern" / "launch.json").write_text(json.dumps({"t0": 1.0, "family": "vintern"}))
        _raises(lambda: _g3v_run(d, items, pp, ("vintern",)), "second launch clock")


def test_g3v_launcher_status_and_size():
    env = {**os.environ, "O31_SRC": os.environ.get("O31_SRC", str(HERE / "src"))}
    with tempfile.TemporaryDirectory() as d:
        items, pp = _pa_inputs(d, n=10)  # >= 20 probes for the smoke rule; not the 231 of G-1
        tsv = Path(d) / "items.tsv"
        tsv.write_text("".join("\t".join(it) + "\n" for it in items))
        r = subprocess.run([sys.executable, "-I", "-B", str(HERE / "g3v.py"), "run", "--family", "vintern", "--preds",
                            str(pp), "--items", str(tsv), "--images", f"{d}/img", "--snapshot", d, "--out", f"{d}/g"],
                           capture_output=True, text=True, env=env)
        assert r.returncode != 0 and "231 UIT-ViIC test images" in r.stderr and not Path(f"{d}/g").exists()
        _g3v_run(d, items, pp, ("vintern",))
        r = subprocess.run([sys.executable, "-I", "-B", str(HERE / "g3v.py"), "status", "--out", f"{d}/g3v"],
                           capture_output=True, text=True, env=env)
        assert json.loads(r.stdout) == {"vintern": "DONE", "internvl3": "INCOMPLETE", "row": "INCOMPLETE"}


def test_host_selftest_calls_scripts_through_bash():
    """A committed script may lose its mode bit (git archive gives 644): every .sh is called through bash."""
    lines = (HERE / "host_selftest.sh").read_text(encoding="utf-8").splitlines()
    calls = [ln for ln in lines if re.search(r'"\$HERE/[^"]+\.sh"', ln) and not ln.lstrip().startswith("#")]
    assert calls and all(re.search(r'\bbash "\$HERE/[^"]+\.sh"', ln) for ln in calls), calls
    rt = (HERE / "run_tests.sh").read_text(encoding="utf-8")
    assert "sha256sum -c PROTECTED_071c8dc.sha256" in rt


def _w_k0(R, sh=None, s1=(36.0, 42.5, "S1"), P=None):
    """CC-530: P1-form file; OP* and OP_mid from the committed gate.choose; all P 41.0 unless given."""
    return _k0f(R, P or [41.0] * 30, sh, s1=s1)


def test_cc530_separation_boundary_and_s1_twin():
    """CC-530 W2: an adjacent gap of exactly 1.0 is IDENTIFIED and one of 0.995 is not (E4-3, < 1.0); a byte twin of the
    S1 store is never eligible (E4-2 step 3) although it lies nearest t25."""
    R = [30.0] * 30
    R[29], R[14], R[3], R[20] = 48.0, 42.0, 37.0, 45.0  # OP*, OP_mid (target 42.0), t25 = 39.0, t75 = 45.0
    got = points.extra_points(_w_k0(R))
    assert got["op_25"]["grid_index"] == 3 and got["gaps"][0] == 1.0 and got["result"] == "IDENTIFIED", got["gaps"]
    R[3] = 36.995
    got = points.extra_points(_w_k0(R))
    assert got["op_25"]["grid_index"] == 3 and got["gaps"][0] < 1.0 and got["result"] == "NOT_IDENTIFIED", got["gaps"]
    R = [30.0] * 30
    R[29], R[14], R[3], R[20] = 48.0, 42.0, 36.0, 45.0
    sh = [f"h{i}" for i in range(30)]
    sh[3] = "S1"  # byte twin of the S1 store: same bytes, same R and P
    P = [41.0] * 30
    P[3] = 42.5
    got = points.extra_points(_w_k0(R, sh, P=P))
    assert got["op_25"]["grid_index"] == 20 and got["op_25"]["sft_sha256"] != "S1", got["op_25"]
    _raises(lambda: points.extra_points({**_w_k0(R), "complete": "true"}), "REFUSED not P1")


def test_cc530_edge_row_reads_op_star_only():
    """CC-530 W2: E4-5 reads OP*, not OP_mid: interior OP* (0.70, 0.20, V+I) with an edge OP_mid (0.50, 0.10, V)."""
    R = [30.0] * 30
    R[22], R[0] = 48.0, 42.0
    k = _w_k0(R)
    assert k["decision"]["op_star"]["op"] == [0.7, 0.2, ["vintern", "internvl3"]] and k["decision"]["op_mid"]["op"][:2] == [0.5, 0.1]
    assert points.edge_row(k)["edge"] is False


def test_cc530_ops5_output_hygiene():
    """CC-530 W2: stdout holds the result and the sha only, stderr is empty, the file is read-only, k0_sha256 is the sha of
    the raw bytes as gate.main writes them (indent 1), and the guard refuses another schema."""
    with tempfile.TemporaryDirectory() as d:
        k0 = _k0f(_base_R())
        kp = Path(d) / "k0.json"
        kp.write_text(json.dumps(k0, indent=1) + "\n", encoding="utf-8")
        r = _run_ops5("--k0", kp, "--out", f"{d}/o")
        assert r.returncode == 0 and r.stderr == "" and set(json.loads(r.stdout)) == {"result", "ops5_sha256"}, r.stdout
        o = Path(d) / "o" / "ops5.json"
        assert o.stat().st_mode & 0o222 == 0
        rec = json.loads(o.read_text())
        assert rec["k0_sha256"] == hashlib.sha256(kp.read_bytes()).hexdigest()
        st = Path(d) / "sft.jsonl"
        st.write_text("invented store row\n")
        rec["five"]["OP_25"]["sft_sha256"] = hashlib.sha256(st.read_bytes()).hexdigest()
        rec["schema"] = "o31.ops5.v0"
        o2 = Path(d) / "o2"
        o2.mkdir()
        (o2 / "ops5.json").write_text(json.dumps(rec))
        (o2 / "ops5.json.sha256").write_text(hashlib.sha256((o2 / "ops5.json").read_bytes()).hexdigest() + "  ops5.json\n")
        _raises(lambda: points.require_identified(o2 / "ops5.json", "OP_25", st), "not IDENTIFIED")


def test_cc530_g3v_cap_reaches_the_pass_and_input_refusals():
    """CC-530 W2: the 1 h G3v cap is the cap of probe_job's pass (G-5); read_decode refuses an id mismatch; pa_work
    refuses two P-a propositions with one question; sigma2_seed refuses other than three seeds per student."""
    seen, orig = {}, probe.probe_job
    probe.probe_job = lambda *a, **k: seen.update(k) or 0
    try:
        with tempfile.TemporaryDirectory() as d:
            assert vcoco.run_family(None, [], Path(d) / "g3v", "vintern", None) == 0
    finally:
        probe.probe_job = orig
    assert seen.get("cap_h") == vcoco.G3V_CAP_H == 1.0, seen
    with tempfile.TemporaryDirectory() as d:
        items, pp = _pa_inputs(d)
        _raises(lambda: vcoco.read_decode(pp, items[:-1]), "image ids differ")
        orig_ep = extract.entity_propositions
        extract.entity_propositions = lambda c: [{"cls": "dog", "text_vi": "chó"}, {"cls": "cat", "text_vi": "chó"}]
        try:
            _raises(lambda: vcoco.pa_work(vcoco.read_decode(pp, items), items), "share one question")
        finally:
            extract.entity_propositions = orig_ep
    _raises(lambda: t4.sigma2_seed([1.0, 2.0], [1.0, 2.0, 3.0]), "three tier-2")


# ------------------------------------------------------------------ G3 package (o31_g3code): items owed before G3's t0
os.environ.setdefault("HF_HUB_OFFLINE", "1")  # no test, and no mutant of one, may fetch a model


def _rc(fn):
    try:
        return fn()
    except SystemExit as e:
        return str(e)


def _launcher(name):
    import importlib.util
    spec = importlib.util.spec_from_file_location(f"{name}_under_test", HERE / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_cc519_w5_pad_id_stops_a_caption():
    """CC-519 W5 (judge mutant D06): the decoder's stop set holds the generation config's pad id beside its eos ids."""
    import torch

    class GC:
        eos_token_id, pad_token_id = 7, 9

    class Net:
        generation_config, device = GC(), "cpu"

        def generate(self, input_ids, **k):
            return torch.cat([input_ids, torch.tensor([[5, 9, 3, 3]] * input_ids.shape[0])], 1)

    class Enc(dict):
        def __init__(self, n):
            super().__init__(input_ids=torch.zeros((n, 2), dtype=torch.long))
            self.input_ids = self["input_ids"]

        def to(self, dev):
            return self

    class Tok:
        padding_side = "right"

    class Proc:
        tokenizer = Tok()

        def apply_chat_template(self, m, **k):
            return "t"

        def __call__(self, text, images, **k):
            return Enc(len(images))

        def batch_decode(self, ids, **k):
            return ["w" * len(ids[0])]
    out = decode.make_generate(Net(), Proc(), decode.PROMPTS["vi"])(["im", "im"])
    assert out == [([5, 9], "ww", False)] * 2, out


def test_cc530_w1_check_p1_refusals():
    """CC-530 W1: s1, every grid point, op_star and op_mid need a finite numeric R and P and a string sft_sha256; a
    decision entry must be one of the 30 points; the refusals carry no value."""
    k = _k0f(_base_R())
    points.check_p1(k)
    fail = _k0f([30.0] * 30, P=[30.0] * 30)  # K0 FAIL with no feasible point: no op_star, no op_mid
    assert fail["decision"]["op_star"] is None
    points.check_p1(fail)
    cases = [(lambda x: x["s1"].update(R=None), "finite numeric"), (lambda x: x["points"][3].update(P=float("nan")),
             "finite numeric"), (lambda x: x["points"][4].update(sft_sha256=5), "string sft_sha256"),
             (lambda x: x["s1"].update(R=True), "finite numeric"),
             (lambda x: x["decision"]["op_star"].update(R=x["decision"]["op_star"]["R"] + 1), "op_star is not one"),
             (lambda x: x["decision"].update(op_mid=dict(x["s1"])), "op_mid is not one"),
             (lambda x: x["decision"].update(op_star=None), "op_star is not one")]
    for mut, needle in cases:
        k2 = json.loads(json.dumps(k))
        mut(k2)
        _raises(lambda: points.check_p1(k2), needle)
    k2 = json.loads(json.dumps(k))
    k2["decision"]["op_mid"]["P"] += 0.5
    _raises(lambda: points.extra_points(k2), "op_mid is not one")  # was pts.index's ValueError


def test_cc530_w6_a8store_refuses_an_existing_store():
    env = {**os.environ, "O31_SRC": os.environ.get("O31_SRC", str(HERE / "src"))}
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "rec").mkdir()
        for r in _a8_records():
            (Path(d) / "rec" / f"{r['image_id']}.json").write_text(json.dumps(r, ensure_ascii=False), encoding="utf-8")
        cmd = [sys.executable, "-I", "-B", str(HERE / "a8store.py"), "--records", f"{d}/rec", "--store-dir", f"{d}/st",
               "--out", f"{d}/a8.json"]
        assert subprocess.run(cmd, capture_output=True, text=True, env=env).returncode == 0
        before = (Path(d) / "st/A8/sft.jsonl").read_bytes()
        Path(f"{d}/a8.json").unlink()
        r = subprocess.run(cmd, capture_output=True, text=True, env=env)
        assert r.returncode != 0 and "A8/sft.jsonl exists" in r.stderr and not Path(f"{d}/a8.json").exists()
        assert (Path(d) / "st/A8/sft.jsonl").read_bytes() == before
        assert subprocess.run(cmd[:-1] + [f"{d}/a8b.json"], capture_output=True, text=True, env=env).returncode != 0
        (Path(d) / "st/A8/sft.jsonl").unlink()  # the a8.json check on its own (CC-530 judge mutant J36)
        assert subprocess.run(cmd[:-1] + [f"{d}/a8c.json"], capture_output=True, text=True, env=env).returncode == 0
        r = subprocess.run(cmd[:-1] + [f"{d}/a8c.json"], capture_output=True, text=True, env=env)
        assert r.returncode != 0 and "a8c.json exists" in r.stderr, r.stderr[-300:]


def test_cc530_w4_w5_g3v_inputs():
    """CC-530 W4: the second family process finds the same pa_inputs/pa_units bytes or refuses; W5: --items is the
    pinned data/lb/sets/uitviic_test.tsv, checked before any file is written."""
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        vcoco.write_pa(d, {"n": 1}, [{"image_id": "a", "classes": ["dog"]}])
        first = (d / "pa_units.json").read_bytes()
        vcoco.write_pa(d, {"n": 1}, [{"image_id": "a", "classes": ["dog"]}])
        _raises(lambda: vcoco.write_pa(d, {"n": 1}, [{"image_id": "a", "classes": ["cat"]}]), "pa_units.json exists")
        _raises(lambda: vcoco.write_pa(d, {"n": 2}, []), "pa_inputs.json exists")
        assert (d / "pa_units.json").read_bytes() == first
        pinned = REPO / "data/lb/sets/uitviic_test.tsv"
        vcoco.check_items_file(pinned)
        (d / "copy.tsv").write_bytes(pinned.read_bytes() + b"\n")
        _raises(lambda: vcoco.check_items_file(d / "copy.tsv"), "not the pinned")
        tsv = d / "items.tsv"
        tsv.write_text("".join(f"id{k}\tim{k}.png\t{'0' * 64}\n" for k in range(vcoco.UIT_TEST_N)))
        env = {**os.environ, "O31_SRC": os.environ.get("O31_SRC", str(HERE / "src"))}
        r = subprocess.run([sys.executable, "-I", "-B", str(HERE / "g3v.py"), "run", "--family", "vintern", "--preds",
                            str(d / "none.json"), "--items", str(tsv), "--images", str(d), "--snapshot", str(d), "--out",
                            str(d / "g")], capture_output=True, text=True, env=env)
        assert r.returncode != 0 and "not the pinned" in r.stderr and not (d / "g").exists()


def test_cd9_modules_record_check():
    """ERRATUM_O31_7 CD-9 (C56): form, the strict t0 deadline, who gave it, the later record, E7-15 investigator-only,
    defaults M3-M5 and M7-M9 kept, M1, M2 and M6 dropped."""
    from datetime import datetime, timezone
    from o31 import modules

    t0 = datetime(2026, 11, 30, 6, 0, 0, tzinfo=timezone.utc).timestamp()

    def rec(utc, dec, by="agent", ref="LOG-1"):
        return {"decisions": dec, "recorded_utc": utc, "given_by": {k: {"by": by, "ref": ref} for k in dec}}
    d = modules.decisions([], t0)
    assert {m: v["decision"] for m, v in d.items()} == {"M1": "drop", "M2": "drop", "M3": "keep", "M4": "keep",
                                                       "M5": "keep", "M6": "drop", "M7": "keep", "M8": "keep",
                                                       "M9": "keep", "E7-15": "void"}
    assert modules.decisions([rec("2026-11-30T05:59:59Z", {"M7": "drop"})], t0)["M7"] == {"decision": "drop",
                                                                                          "cause": "record"}
    for late in ("2026-11-30T06:00:00Z", "2026-11-30T06:00:01Z", "2026-11-30 05:00:00", None):
        assert modules.decisions([rec(late, {"M7": "drop"})], t0)["M7"]["cause"] == "default", late
    nostamp = rec("x", {"M7": "drop"})
    del nostamp["recorded_utc"]
    nowho = rec("2026-11-29T01:00:00Z", {"M7": "drop"})
    del nowho["given_by"]["M7"]
    noref = rec("2026-11-29T01:00:00Z", {"M7": "drop"}, ref="")
    for r in (nostamp, nowho, noref, rec("2026-11-29T01:00:00Z", {"M7": "maybe"})):
        assert modules.decisions([r], t0)["M7"]["cause"] == "default"
    a, b = rec("2026-11-29T01:00:00Z", {"M8": "keep"}), rec("2026-11-29T02:00:00Z", {"M8": "drop"})
    assert modules.decisions([a, b], t0)["M8"]["decision"] == modules.decisions([b, a], t0)["M8"]["decision"] == "drop"
    assert modules.decisions([rec("2026-11-29T01:00:00Z", {"E7-15": "yes"})], t0)["E7-15"]["decision"] == "void"
    yes = rec("2026-11-29T01:00:00Z", {"E7-15": "yes"}, by="investigator", ref="PI message")
    assert modules.decisions([yes], t0)["E7-15"]["decision"] == "yes"
    no = rec("2026-11-29T03:00:00Z", {"E7-15": "no"}, by="investigator", ref="PI message 2")
    assert modules.decisions([yes, no], t0)["E7-15"]["decision"] == "void"
    with tempfile.TemporaryDirectory() as dd:
        lj = Path(dd) / "launch.json"
        lj.write_text(json.dumps({"t0": t0, "job": "G3", "cap_h": 20.0}))
        assert modules.require_kept("M3", [], lj)["decision"] == "keep"
        _raises(lambda: modules.require_kept("M1", [], lj), "dropped")
        _raises(lambda: modules.require_kept("M7", [rec("2026-11-29T01:00:00Z", {"M7": "drop"})], lj), "dropped")
        lj.write_text(json.dumps({"t0": t0, "job": "G3v"}))
        _raises(lambda: modules.require_kept("M3", [], lj), "not G3")


def _g3_clock(root, age_h=0.0):
    root.mkdir(parents=True, exist_ok=True)
    (root / "launch.json").write_text(json.dumps({"t0": time.time() - age_h * 3600, "job": "G3", "cap_h": 20.0}))


def test_g3_clock_once_and_cap():
    g3 = _launcher("g3")
    assert (g3.JOB, g3.CAP_H, g3.SEED) == ("G3", 20.0, 42)
    with tempfile.TemporaryDirectory() as d:
        root = Path(d) / "G3"
        _raises(lambda: g3.guarded(root, "x", lambda: 7), "does not exist")
        with contextlib.redirect_stdout(io.StringIO()):
            assert g3.main(["clock", "--root", str(root)]) == 0
        rec = json.loads((root / "launch.json").read_text())
        assert rec["job"] == "G3" and rec["cap_h"] == 20.0 and abs(rec["t0"] - time.time()) < 60
        _raises(lambda: g3.main(["clock", "--root", str(root)]), "written once")
        assert json.loads((root / "launch.json").read_text()) == rec
        assert g3.guarded(root, "x", lambda: 7) == 7
        (root / "launch.json").chmod(0o644)
        _g3_clock(root, 19.5)
        assert g3.guarded(root, "x", lambda: 7) == 7
        _g3_clock(root, 20.01)
        with contextlib.redirect_stdout(io.StringIO()):
            assert g3.guarded(root, "x", lambda: 7) == 4
        assert "CAP_STOP before x" in (root / "STOP.json").read_text()
        _g3_clock(root, 1.0)
        _raises(lambda: g3.guarded(root, "x", lambda: 7), "no resume")
        (root / "STOP.json").unlink()
        (root / "launch.json").write_text(json.dumps({"t0": time.time(), "job": "G3v", "cap_h": 1.0}))
        _raises(lambda: g3.guarded(root, "x", lambda: 7), "not G3's clock")
        code = (f"import importlib.util, json, time; from pathlib import Path; "
                f"s = importlib.util.spec_from_file_location('g3', {str(HERE / 'g3.py')!r}); "
                f"m = importlib.util.module_from_spec(s); s.loader.exec_module(m); root = Path({str(root)!r}); "
                f"(root / 'launch.json').write_text(json.dumps({{'t0': time.time() - 20 * 3600 + 1.5, 'job': 'G3', "
                f"'cap_h': 20.0}})); m.guarded(root, 'sleeper', lambda: time.sleep(20))")  # 1.5 s left in the child
        env = {**os.environ, "O31_SRC": os.environ.get("O31_SRC", str(HERE / "src"))}
        t1 = time.time()
        r = subprocess.run([sys.executable, "-I", "-B", "-c", code], capture_output=True, text=True, env=env, timeout=60)
        assert r.returncode == 4 and time.time() - t1 < 15, (r.returncode, r.stderr[-500:])
        assert "CAP_STOP during sleeper" in (root / "STOP.json").read_text()


def _g3_stores(d, rows_s1=24, k0_pass=True):
    """An invented P1-form k0.json whose s1, op_star and op_mid entries name real invented stores (E5)."""
    d = Path(d)
    k = _k0f(_base_R()) if k0_pass else _k0f([40.0] * 15 + [41.0] * 15)
    dec = k["decision"]
    i_star, i_mid = k["points"].index(dec["op_star"]), k["points"].index(dec["op_mid"])
    assert i_star != i_mid
    for e, n, tag in ((k["s1"], rows_s1, "s1"), (k["points"][i_star], 30, "star"), (k["points"][i_mid], 28, "mid")):
        f = d / "st" / e["store"] / "sft.jsonl"
        f.parent.mkdir(parents=True)
        f.write_text("".join(json.dumps({"image_id": str(j), "file_name": f"{j}.jpg", "prompt": "invented prompt",
                                         "response": f"invented {tag} " + "x" * (j * 7 % 23)}) + "\n"
                             for j in range(n)), encoding="utf-8")
        e["sft_sha256"] = hashlib.sha256(f.read_bytes()).hexdigest()
    k["s1"]["rows"] = rows_s1
    dec["op_star"], dec["op_mid"] = k["points"][i_star], k["points"][i_mid]
    kp = d / "k0.json"
    kp.write_text(json.dumps(k))
    return kp, hashlib.sha256(kp.read_bytes()).hexdigest(), k


def _fake_launch(seen, step_delta=0):
    def launch(cfg):
        seen.append(dict(cfg))
        out = Path(cfg["out"])
        out.mkdir(parents=True, exist_ok=True)
        (out / "adapter_model.safetensors").write_bytes(b"invented adapter")
        (out / "metrics.jsonl").write_text(json.dumps({"loss": 1.0, "step": 1}) + "\n" +
                                           json.dumps({"train_runtime": 1.0, "step": cfg["steps"] + step_delta}) + "\n")
        return 0
    return launch


def test_g3_train_e5_e8_record_and_refusals():
    g3 = _launcher("g3")
    orig = train.launch
    seen = []
    try:
        train.launch = _fake_launch(seen)  # set first: nothing below may start a real training
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            kp, ksha, k = _g3_stores(d)
            root = d / "G3"
            base = ["train", "--root", str(root), "--k0", str(kp), "--k0-sha", ksha, "--store-dir", str(d / "st")]
            _raises(lambda: g3.main(base + ["--arm", "S2", "--out", str(d / "a2")]), "does not exist")
            _g3_clock(root)
            for arm, key in (("S2", "op_star"), ("A-1", "op_mid"), ("S1", None)):
                assert _rc(lambda: g3.main(base + ["--arm", arm, "--out", str(d / f"ad_{arm}")])) == 0
                e = k["s1"] if key is None else k["decision"][key]
                cfg = seen[-1]
                assert cfg["data"] == str(d / "st" / e["store"]) and cfg["seed"] == 42 and cfg["arm"] == arm
                assert cfg["steps"] == 6 and cfg["rows_s1"] == 24  # 2 x floor(24 / 8), S1's rows for every arm
                rec = json.loads((root / f"train_{arm}.json").read_text())
                assert rec["store_sha256"] == e["sft_sha256"] and rec["k0_sha256"] == ksha and rec["seed"] == 42
                assert rec["n_steps"] == rec["global_step"] == 6 and rec["global_step_equals_n_steps"]
                assert rec["adapter_sha256"] == hashlib.sha256(b"invented adapter").hexdigest()
                assert "invented" not in json.dumps(rec)
            _raises(lambda: g3.main(base + ["--arm", "S2", "--out", str(d / "x")]), "train_S2.json exists")
            (root / "train_S2.json").unlink()
            _raises(lambda: g3.main(base + ["--arm", "S2", "--out", str(d / "ad_S2")]), "not empty")
            _raises(lambda: g3.main(base[:6] + ["0" * 64] + base[7:] + ["--arm", "S2", "--out", str(d / "y")]),
                    "sha of the P1 record")
            train.launch = _fake_launch(seen, step_delta=-1)
            with contextlib.redirect_stdout(io.StringIO()):
                assert g3.main(base + ["--arm", "S2", "--out", str(d / "z")]) == 3
            assert not json.loads((root / "train_S2.json").read_text())["global_step_equals_n_steps"]
            s1 = d / "st" / k["s1"]["store"] / "sft.jsonl"
            s1.write_text(s1.read_text() + "{}\n")
            (root / "train_S2.json").unlink()
            _raises(lambda: g3.main(base + ["--arm", "S2", "--out", str(d / "w")]), "S1 store is not")
        with tempfile.TemporaryDirectory() as d:
            kp, ksha, k = _g3_stores(d, k0_pass=False)
            _g3_clock(Path(d) / "G3")
            _raises(lambda: g3.main(["train", "--root", f"{d}/G3", "--k0", str(kp), "--k0-sha", ksha, "--store-dir",
                                     f"{d}/st", "--arm", "S1", "--out", f"{d}/o"]), "K0 FAIL")
        with tempfile.TemporaryDirectory() as d:
            kp, _s, k = _g3_stores(d)
            k["s1"]["rows"] = 23
            kp.write_text(json.dumps(k))
            _g3_clock(Path(d) / "G3")
            _raises(lambda: g3.main(["train", "--root", f"{d}/G3", "--k0", str(kp), "--k0-sha",
                                     hashlib.sha256(kp.read_bytes()).hexdigest(), "--store-dir", f"{d}/st", "--arm",
                                     "S1", "--out", f"{d}/o"]), "row count")
    finally:
        train.launch = orig
    assert len(seen) == 4


def test_g3_h5_longest_rows_dry_check():
    g3 = _launcher("g3")
    orig, seen = train.launch, []
    try:
        train.launch = _fake_launch(seen)
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            kp, ksha, k = _g3_stores(d)
            argv = ["h5", "--k0", str(kp), "--k0-sha", ksha, "--store-dir", str(d / "st"), "--arm", "S2", "--out",
                    str(d / "h5")]
            assert g3.main(argv) == 0
            src = [json.loads(x) for x in (d / "st" / k["decision"]["op_star"]["store"] / "sft.jsonl").read_text()
                   .splitlines()]
            got = [json.loads(x) for x in (d / "h5/data/sft.jsonl").read_text().splitlines()]
            want = sorted(sorted(range(30), key=lambda i: (-len(src[i]["response"]), i))[:16])
            assert got == [src[i] for i in want] and len(got) == 16
            assert min(len(r["response"]) for r in got) >= max(len(src[i]["response"]) for i in range(30)
                                                                 if i not in want)
            rec = json.loads((d / "h5/h5.json").read_text())
            assert rec["n_steps"] == rec["global_step"] == 4 and rec["rows"] == 16 and seen[-1]["steps"] == 4
            assert seen[-1]["data"] == str(d / "h5/data") and rec["seed"] == 42
            _raises(lambda: g3.main(argv), "h5.json exists")
    finally:
        train.launch = orig


def _g3_decode_fixture(d, n):
    items = []
    for k in range(n):
        f = d / "img" / f"{k}.png"
        f.parent.mkdir(parents=True, exist_ok=True)
        items.append((str(k), f.name, _png(f, k)))
    tsv = d / "items.tsv"
    tsv.write_text("".join("\t".join(it) + "\n" for it in items))
    return tsv


def test_g3_decode_records_under_the_clock():
    """CD-7 and CC-529 N5: g12.py decode / parity-decode run unchanged after the cap check; the record holds start and
    end stamps and seconds per decoded image; refused after a STOP and for a second run."""
    g3 = _launcher("g3")
    saved = decode.load_student, decode.make_generate
    calls = []
    try:
        decode.load_student = lambda snap, adapter: (None, None, {"base_revision": "r", "adapter_sha256": None,
                                                                   "base_dtype": "bfloat16"})
        decode.make_generate = lambda m, p, prompt: (lambda ims: calls.append(len(ims)) or
                                                     [([7, 3], "invented caption", False) for _ in ims])
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            tsv, root = _g3_decode_fixture(d, 6), d / "G3"
            _g3_clock(root)
            q13 = root / "Q13" / "parity.json"
            argv = ["decode", "--root", str(root), "--", "--system", "S0", "--snapshot", str(d), "--items", str(tsv),
                    "--images", str(d / "img"), "--parity-record", str(q13), "--lang", "vi", "--batch", "1", "--out",
                    str(d / "S0_ktvic")]
            assert g3.TIER1 == {REUSED["data/lb/sets/ktvic_test.tsv"], REUSED["data/lb/sets/uitviic_test.tsv"]}
            _raises(lambda: g3.main(argv), "pinned KTVIC test 558 or UIT-ViIC test 231")
            g3.TIER1 = g3.TIER1 | {hashlib.sha256(tsv.read_bytes()).hexdigest()}  # the invented list stands in
            _raises(lambda: g3.main(argv), "G3's own Q13 record")  # no ROOT/Q13/parity.json yet
            q13.parent.mkdir()
            q13.write_text(json.dumps({"batch": 1, "mismatches": {"S0": "image set"}}))
            _raises(lambda: g3.main(argv[:-3] + ["8"] + argv[-2:]), "G3's own Q13 record")  # not the record's batch
            (d / "elsewhere.json").write_text(q13.read_text())
            _raises(lambda: g3.main([str(d / "elsewhere.json") if x == str(q13) else x for x in argv]),
                    "G3's own Q13 record")
            _raises(lambda: g3.main(argv[:5] + ["A-2"] + argv[6:]), "not a G3 system")
            (d / "ad").mkdir()
            (d / "ad" / "adapter_model.safetensors").write_bytes(b"invented adapter")
            s1 = argv[:5] + ["S1", "--adapter", str(d / "ad")] + argv[6:-1] + [str(d / "S1_ktvic")]
            _raises(lambda: g3.main(s1), "no complete G3 training record for S1")
            (root / "train_S1.json").write_text(json.dumps({"rc": 0, "global_step_equals_n_steps": True,
                                                            "adapter_sha256": "0" * 64}))
            _raises(lambda: g3.main(s1), "not the one G3 trained")
            (root / "train_S1.json").write_text(json.dumps({"rc": 0, "global_step_equals_n_steps": False,
                                                            "adapter_sha256": hashlib.sha256(b"invented adapter")
                                                            .hexdigest()}))
            _raises(lambda: g3.main(s1), "no complete G3 training record")
            (root / "train_S1.json").write_text(json.dumps({"rc": 0, "global_step_equals_n_steps": True,
                                                            "adapter_sha256": hashlib.sha256(b"invented adapter")
                                                            .hexdigest()}))
            with contextlib.redirect_stdout(io.StringIO()):
                assert g3.main(s1) == 0
            assert json.loads((d / "S1_ktvic.g3.json").read_text())["system"] == "S1"
            calls.clear()
            with contextlib.redirect_stdout(io.StringIO()):
                assert g3.main(argv) == 0
            rec = json.loads((d / "S0_ktvic.g3.json").read_text())
            assert rec["n_images"] == rec["n_decodes"] == 6 and rec["rc"] == 0
            assert rec["start_utc"] <= rec["end_utc"] and abs(rec["s_per_image"] * 6 - rec["wall_s"]) < 1e-9
            assert rec["launch_t0"] == json.loads((root / "launch.json").read_text())["t0"]
            assert (d / "S0_ktvic.preds.json").exists() and "invented" not in json.dumps(rec)
            _raises(lambda: g3.main(argv), "g3.json exists")
            tsv50 = _g3_decode_fixture(d / "p", 50)
            pargv = ["parity-decode", "--root", str(root), "--", "--system", "S1", "--snapshot", str(d), "--adapter",
                     str(d / "ad"), "--items", str(tsv50), "--images", str(d / "p/img"), "--out", str(root / "Q13")]
            _raises(lambda: g3.main(pargv[:5] + ["A-1"] + pargv[6:]), "not a G3 system")
            _raises(lambda: g3.main(pargv), "pinned 50-image list")
            g3.PARITY50 = hashlib.sha256(tsv50.read_bytes()).hexdigest()  # the invented list stands in
            _raises(lambda: g3.main(pargv[:-1] + [str(d / "Q13")]), "pinned 50-image list")
            with contextlib.redirect_stdout(io.StringIO()):
                assert g3.main(pargv) == 0
            rec = json.loads((root / "Q13" / "S1.g3.json").read_text())
            assert rec["n_images"] == 50 and rec["n_decodes"] == 100
            assert abs(rec["s_per_image"] * 100 - rec["wall_s"]) < 1e-9
            (root / "STOP.json").write_text("{}")
            n = len(calls)
            argv[-1] = str(d / "S0_uit")
            _raises(lambda: g3.main(argv), "no resume")
            assert len(calls) == n and not (d / "S0_uit.g3.json").exists()
    finally:
        decode.load_student, decode.make_generate = saved


def test_g3_smoke8_full_batch_at_the_token_cap():
    """CC-534 N4: one batch of 8 copies of the largest smoke image, resized in memory to the 512-visual-token cap."""
    g3 = _launcher("g3")
    saved = probe.explored, decode.load_student, decode.make_generate
    seen = []
    try:
        probe.explored = lambda *a, **k: None
        decode.load_student = lambda snap, adapter: (None, None, {"base_revision": "r", "adapter_sha256": adapter,
                                                                   "base_dtype": "bfloat16"})
        for mode, rc in (("ok", 0), ("empty", 2)):
            decode.make_generate = lambda m, p, prompt: (lambda ims: seen.append(ims) or
                                                         [([5, 3], "" if mode == "empty" and j == 3 else "cap", False)
                                                          for j in range(len(ims))])
            with tempfile.TemporaryDirectory() as d:
                d = Path(d)
                names = [f"x{k}.png" for k in range(5)]
                from PIL import Image
                for k, n in enumerate(names):
                    Image.new("RGB", (20 + 9 * k, 15 + 4 * k), (k, 2, 3)).save(d / n)
                with contextlib.redirect_stdout(io.StringIO()):
                    assert g3.main(["smoke8", "--snapshot", str(d), "--images", str(d), "--names", *names, "--out",
                                    str(d / "o")]) == rc
                ims = seen[-1]
                assert len(ims) == 8 and all(im is ims[0] for im in ims)
                px = ims[0].width * ims[0].height
                assert decode.SETTINGS["max_pixels"] <= px <= decode.SETTINGS["max_pixels"] * 1.01
                assert abs(ims[0].width / ims[0].height - 56 / 31) < 0.01  # the largest image, aspect kept
                rec = json.loads((d / "o" / "smoke8.json").read_text())
                assert rec["batch"] == 8 and rec["ok"] == (rc == 0) and len(rec["n_tokens"]) == 8
                assert '"cap"' not in json.dumps(rec)
                _raises(lambda: g3.main(["smoke8", "--snapshot", str(d), "--images", str(d), "--names", *names,
                                         "--out", str(d / "o")]), "smoke8.json exists")
    finally:
        probe.explored, decode.load_student, decode.make_generate = saved


def _b1_args(d, names):
    import argparse
    return argparse.Namespace(snapshot=d, images=d, names=names, out=d / "o")


def test_b1cmp_processes_and_compare():
    """CC-532 ruling 4 (d): process A runs the pinned evaluate.generate unchanged with stand-ins for file_names and
    KTVIC, its ids taken from batch_decode; process B is decode.make_generate at batch 1; the record holds equality,
    positions, counts and shas only."""
    import torch
    b1 = _launcher("b1cmp")
    repo()
    import evaluate as ev
    saved = (probe.explored, decode.load_student, decode.make_generate, ev.KTVIC, ev.file_names, ev.load_model,
             os.environ.get("HF_HUB_OFFLINE"))
    seq = {f"x{k}.png": [11 + k, 12, 3] for k in range(5)}
    try:
        probe.explored = lambda *a, **k: None
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            names = sorted(seq)
            for k, n in enumerate(names):
                _png(d / n, k)
            opened = []

            class Enc(dict):
                def __init__(self, im):
                    super().__init__(input_ids=torch.zeros((1, 4), dtype=torch.long))
                    self.input_ids, self.im = self["input_ids"], im

                def to(self, dev):
                    return self

            msgs = []

            class Proc:
                def apply_chat_template(self, m, **k):
                    msgs.append(m)
                    return "t"

                def __call__(self, text, images, **k):
                    opened.append(images[0])
                    return Enc(images[0])

                def batch_decode(self, ids, **k):
                    return ["invented caption"]

            class Net:
                device = "cpu"

                def generate(self, input_ids, **k):
                    assert k == {"max_new_tokens": 160, "do_sample": False}, k
                    n = names[len(opened) - 1]
                    return torch.cat([input_ids, torch.tensor([seq[n]])], 1)
            ev.load_model = lambda args: (Net(), Proc())  # set first: nothing below may load a real model
            os.environ.pop("HF_HUB_OFFLINE", None)
            _raises(lambda: b1.run_evaluate(_b1_args(d, names), ev=ev), "HF_HUB_OFFLINE")
            os.environ["HF_HUB_OFFLINE"] = "1"
            assert not (d / "o" / "a.ids.json").exists() and not opened
            with contextlib.redirect_stdout(io.StringIO()):
                assert b1.run_evaluate(_b1_args(d, names), ev=ev) == 0
            a = json.loads((d / "o" / "a.ids.json").read_text())
            assert a["ids"] == seq and all(a["nonempty"].values()) and len(opened) == 5
            sent = json.dumps(msgs, ensure_ascii=False)  # CC-535 J19: process A asks evaluate's "detailed" prompt
            assert ev.PROMPTS["detailed"] != ev.PROMPTS["detailed_en"] and json.dumps(ev.PROMPTS["detailed"], ensure_ascii=False)[1:-1] in sent
            assert json.dumps(ev.PROMPTS["detailed_en"], ensure_ascii=False)[1:-1] not in sent
            assert (d / "o" / "ktvic" / "images").resolve() == d.resolve()
            _raises(lambda: b1.run_evaluate(_b1_args(d, names), ev=ev), "exists")
            decode.load_student = lambda snap, adapter: seen.append(adapter) or (None, None, {})
            seen, sizes = [], []
            decode.make_generate = lambda m, p, prompt: seen.append(prompt) or (
                lambda ims: sizes.append(len(ims)) or [(seq[names[len(sizes) - 1]], "invented caption", False)])
            assert b1.run_decode(_b1_args(d, names)) == 0
            assert seen == [None, decode.PROMPTS["vi"]] and sizes == [1] * 5
            with contextlib.redirect_stdout(io.StringIO()):
                assert b1.compare(d / "o") == 0
            rec = json.loads((d / "o" / "b1cmp.json").read_text())
            assert rec["all_equal"] and rec["n"] == 5 and "invented" not in json.dumps(rec)
            assert rec["per_image"]["x0.png"]["sha256_evaluate"] == b1.ids_sha([11, 12, 3])
            b = json.loads((d / "o" / "b.ids.json").read_text())
            b["ids"]["x2.png"] = [13, 12, 4]
            b["ids"]["x4.png"] = [15, 12]
            (d / "o" / "b.ids.json").write_text(json.dumps(b))
            with contextlib.redirect_stdout(io.StringIO()):
                assert b1.compare(d / "o") == 2
            per = json.loads((d / "o" / "b1cmp.json").read_text())["per_image"]
            assert per["x2.png"]["first_diff"] == 2 and per["x4.png"]["first_diff"] == 2 and not per["x4.png"]["ids_equal"]
            assert per["x4.png"]["n_tokens_decode"] == 2 and per["x0.png"]["first_diff"] is None
            del b["ids"]["x1.png"]
            (d / "o" / "b.ids.json").write_text(json.dumps(b))
            _raises(lambda: b1.compare(d / "o"), "different images")
        probe.explored = saved[0]
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            names = [f"x{k}.png" for k in range(5)]
            for k, n in enumerate(names):
                _png(d / n, k)
            _raises(lambda: b1.run_decode(_b1_args(d, names)), "smoke images")
    finally:
        (probe.explored, decode.load_student, decode.make_generate, ev.KTVIC, ev.file_names, ev.load_model) = saved[:6]
        if saved[6] is None:
            os.environ.pop("HF_HUB_OFFLINE", None)
        else:
            os.environ["HF_HUB_OFFLINE"] = saved[6]


# ------------------------------------------------------------------ package B (o31_g3code_b): the G3 read, K1, K3
_KT_REFS = {"1": ["một người đàn ông hôm nay đứng cạnh chiếc xe máy", "người đàn ông và chiếc xe máy"],
            "8": ["có hai con chó và một cái bàn"], "9": ["một người đang đi bộ"]}
_KT_CAPS = {"S0": {"1": "một người đứng cạnh xe máy và con chó", "8": "con chó dưới cái bàn", "9": "một người"},
            "S1": {"1": "người đàn ông", "8": "con chó", "9": "một người"},
            "S2": {"1": "người đàn ông và chiếc xe máy", "8": "con chó và cái bàn", "9": "một người và con chó"},
            "A-1": {"1": "xe máy", "8": "cái bàn", "9": "con chó"}}


def test_g3read_ktvic_gold_readings_and_refusal():
    """ERRATUM_O31_KG KG-1: the KTVIC gold is 'plain', the union of objects_in over the references (object_prf, K0's
    funnel); 'chair_vi' (rescap.chair's own gold with hypernyms) stays coded; columns refuse any other reading."""
    from o31 import g3read
    repo()
    from rescap.chair import _gold_objects, objects_in
    assert g3read.KTVIC_GOLD == "plain" and g3read.KTVIC_READINGS == ("plain", "chair_vi")
    _raises(lambda: g3read.columns("ktvic", _KT_CAPS, _KT_REFS, None, None), "is not one of KTVIC_READINGS")
    assert g3read.columns("ktvic", _KT_CAPS, _KT_REFS, None, g3read.KTVIC_GOLD)["gold_form"] == "plain"
    r = _KT_REFS["1"]
    assert g3read.ktvic_gold(r, "plain") == set().union(*[set(objects_in(x)) for x in r]) == {"đàn ông", "xe máy"}
    assert g3read.ktvic_gold(r, "chair_vi") == set(_gold_objects(r)) and "người" in g3read.ktvic_gold(r, "chair_vi")
    assert g3read.ktvic_mentions("một người đứng cạnh xe máy và con chó", "plain") == ["người", "xe máy", "chó"]


def test_g3read_columns_rows_and_stats_by_hand():
    from o31 import g3read
    c = g3read.columns("ktvic", _KT_CAPS, _KT_REFS, None, "plain")
    assert c["ids"] == ["1", "8", "9"]
    # gold: 1 {đàn ông, xe máy}; 8 {chó, bàn}; 9 {người}
    assert (c["m_S0"], c["tp_S0"], c["fp_S0"], c["g_S0"]) == ([3, 2, 1], [1, 2, 1], [2, 0, 0], [2, 2, 1])
    assert (c["tp_S1"], c["fp_S1"]) == ([1, 1, 1], [0, 0, 0]) and (c["tp_S2"], c["fp_S2"]) == ([2, 2, 1], [0, 0, 1])
    assert (c["cmp_x"], c["cmp_y"], c["cmp_k"]) == ([1, 1, 1], [1, 1, 1], [1, 1, 1])
    asym = {**_KT_CAPS, "S1": {"1": "con chó", "8": "con chó", "9": "con chó"}}
    ca = g3read.columns("ktvic", asym, _KT_REFS, None, "plain")
    assert (ca["cmp_x"], ca["cmp_y"]) == ([1, 1, 1], [0, 1, 0])  # X = S2, Y = S1 (H3)
    rows = g3read.rows(c)
    assert abs(rows["S0"]["R"] - 100 * 4 / 5) < 1e-12 and abs(rows["S0"]["h"] - 2 / 3) < 1e-12
    assert abs(rows["S2"]["R"] - 100.0) < 1e-12 and abs(rows["A-1"]["objects_per_caption"] - 1.0) < 1e-12
    full = g3read.stats(c)
    keep0 = {k: np.asarray(c[k], float) for k in c if k not in ("ids", "gold_form") and "A-1" not in k and not k.startswith("m_")}
    _p0, reps0 = metrics.bootstrap(keep0, 10_000, 20261127)
    assert full["vi.D"]["ci95"] == list(metrics.ci(reps0["vi.D"])[:2])
    st = g3read.stats(c, b=300, seed=5)
    r0, r1, r2, h0, h1, h2 = 80.0, 60.0, 100.0, 2 / 3, 0.0, 1 / 3
    assert abs(st["vi.rho"]["point"] - (r2 - r1) / (r0 - r1)) < 1e-9 and abs(st["vi.gap01"]["point"] - 20.0) < 1e-9
    assert abs(st["vi.D"]["point"] - ((h2 - h1) - 0.25 * (h0 - h1))) < 1e-9 and st["H3.d"]["point"] == 0.0
    point, reps = metrics.bootstrap({k: np.asarray(c[k], float) for k in c if k not in ("ids", "gold_form") and "A-1" not in k
                                     and not k.startswith("m_")}, 300, 5)
    lo, hi, und = metrics.ci(reps["vi.rho"])
    assert st["vi.rho"]["ci95"] == [lo, hi] and st["vi.rho"]["undefined"] == und
    assert g3read.ktvic_mentions("cái ly và chiếc nón", "chair_vi") == ["cốc", "mũ"]
    assert g3read.ktvic_mentions("cái ly và chiếc nón", "plain") == ["ly", "nón"]
    cv = g3read.columns("ktvic", _KT_CAPS, _KT_REFS, None, "chair_vi")
    assert cv["tp_S0"][2] == 1 and cv["g_S0"][2] >= 1 and cv["tp_S1"][0] == 1
    assert c["fp_S0"][0] == 2 and cv["fp_S0"][0] == 1  # 'người' counts as a hypernym of the gold man under chair_vi
    bad = {**_KT_CAPS, "S1": {"1": "x", "8": "y"}}
    _raises(lambda: g3read.columns("ktvic", bad, _KT_REFS, None, "plain"), "exactly the list's images")
    _raises(lambda: g3read.columns("ktvic", {k: v for k, v in _KT_CAPS.items() if k != "S2"}, _KT_REFS, None,
                                   "plain"), "every system")


def test_g3read_uit_gold_inputs_and_refusals():
    from o31 import g3read
    assert g3read.uit_gold(["Một con chó nằm cạnh chiếc ghế."], {"person"}) == {"dog", "chair", "person"}
    inst = g3read.uit_instances(REPO / g3read.UIT_GOLD[0])
    items = g3read.items_of("uit", REPO / "data/lb/sets/uitviic_test.tsv")
    assert len(items) == 231 and all(i in inst for i, _f, _h in items)
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        (d / "g.json").write_bytes((REPO / g3read.UIT_GOLD[0]).read_bytes() + b" ")
        _raises(lambda: g3read.uit_instances(d / "g.json"), "not data/uitviic/instance_gold.json")
        (d / "t.tsv").write_bytes((REPO / "data/lb/sets/ktvic_test.tsv").read_bytes())
        _raises(lambda: g3read.items_of("uit", d / "t.tsv"), "not the pinned")
        assert len(g3read.items_of("ktvic", d / "t.tsv")) == 558
        (d / "r.json").write_text(json.dumps({"annotations": [{"image_id": 1, "caption": "a"}, {"image_id": 1,
                                                                                              "caption": ""}]}))
        assert g3read.references(d / "r.json", ["1"]) == {"1": ["a"]}
        _raises(lambda: g3read.references(d / "r.json", ["1", "2"]), "no reference caption")
    cols = g3read.columns("uit", {s: {"1": "Một con chó.", "2": "Một cái ghế."} for s in g3read.SYSTEMS},
                          {"1": ["Con mèo."], "2": ["Cái ghế."]}, {"1": {"dog"}})
    assert cols["tp_S0"] == [1, 1] and cols["g_S0"] == [2, 1] and cols["fp_S1"] == [0, 0]
    ci = g3read.columns("uit", {s: {"1": "Một con chó.", "2": "Một cái ghế."} for s in g3read.SYSTEMS},
                        {"1": ["Con mèo."], "2": ["Cái ghế."]}, {"1": {"dog"}}, gold_form="instances")
    assert ci["tp_S0"] == [1, 0] and ci["g_S0"] == [1, 0] and ci["fp_S0"] == [0, 1] and ci["gold_form"] == "instances"
    _raises(lambda: g3read.columns("uit", {s: {"1": "x"} for s in g3read.SYSTEMS}, {"1": ["y"]}), "instance gold")


def _k1_stats(gap, rho, d):
    return {"vi.gap01": {"point": gap}, "vi.rho": {"point": rho}, "vi.D": {"point": d}}


def test_g3read_k1_rule():
    from o31 import g3read
    k = g3read.k1
    assert (g3read.K1_RHO, g3read.K1_D) == (0.30, 0.0)
    assert k(_k1_stats(5, 0.29, -1), _k1_stats(5, 0.1, -1))["status"] == "FIRED"
    assert k(_k1_stats(5, 0.30, -1), _k1_stats(5, 0.1, -1))["status"] == "NOT FIRED"  # strict <
    assert k(_k1_stats(5, 0.9, 0.01), _k1_stats(5, 0.9, 0.02))["status"] == "FIRED"
    assert k(_k1_stats(5, 0.9, 0.0), _k1_stats(5, 0.9, 0.02))["status"] == "NOT FIRED"  # strict >
    assert k(_k1_stats(5, 0.9, 0.1), _k1_stats(5, 0.9, -0.1))["fired"] is False
    r = k(_k1_stats(-1, 2.0, -1), _k1_stats(5, 0.1, -1))  # KG-2: gap <= 0 on KTVIC meets the rho clause there
    assert r["fired"] is True and r["status"] == "FIRED" and r["rho_undefined"] == ["ktvic"] and r["rho_clause"]
    r = k(_k1_stats(0, float("nan"), -1), _k1_stats(5, 0.1, -1))
    assert r["fired"] is True and r["rho_undefined"] == ["ktvic"]
    assert k(_k1_stats(-1, 2.0, 0.1), _k1_stats(5, 0.9, 0.2))["status"] == "FIRED"  # the D clause decides alone
    r = k(_k1_stats(-1, 2.0, -1), _k1_stats(5, 0.5, -1))  # UIT's rho >= 0.30 decides
    assert r["status"] == "NOT FIRED" and r["fired"] is False and r["rho_undefined"] == ["ktvic"]
    assert k(_k1_stats(5, 0.1, -1), _k1_stats(5, 0.2, -1))["rho_undefined"] == []
    assert k(_k1_stats(5, 0.1, -1), _k1_stats(3, float("nan"), -1))["rho_undefined"] == ["uit"]


def _g3read_uit_fixture(d):
    from o31 import g3read
    items = g3read.items_of("uit", REPO / "data/lb/sets/uitviic_test.tsv")
    caps = ("Một con chó nằm cạnh chiếc ghế.", "Người đàn ông hôm nay cầm quả bóng.", "Một chiếc xe buýt.")
    paths = {}
    for j, s in enumerate(g3read.SYSTEMS):
        p = d / f"{s}.preds.json"
        p.write_text(json.dumps({i: caps[(k + j) % 3] for k, (i, _f, _h) in enumerate(items)}, ensure_ascii=False),
                     encoding="utf-8")
        (d / f"{s}.preds.json.sha256").write_text(hashlib.sha256(p.read_bytes()).hexdigest() + f"  {p.name}\n")
        paths[s] = p
    (d / "refs.json").write_text(json.dumps({"annotations": [{"image_id": int(i), "caption": caps[k % 3]}
                                                             for k, (i, _f, _h) in enumerate(items)]},
                                            ensure_ascii=False), encoding="utf-8")
    return items, paths


def test_g3read_launcher_uit_ktvic_and_k1():
    from o31 import g3read
    env = {**os.environ, "O31_SRC": os.environ.get("O31_SRC", str(HERE / "src"))}
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        items, paths = _g3read_uit_fixture(d)
        cmd = [sys.executable, "-I", "-B", str(HERE / "g3score.py"), "score", "--set", "uit", "--items",
               str(REPO / "data/lb/sets/uitviic_test.tsv"), "--refs", str(d / "refs.json"), "--instance-gold",
               str(REPO / g3read.UIT_GOLD[0]), "--preds", *[f"{s}={p}" for s, p in paths.items()], "--out", str(d / "o")]
        r = subprocess.run(cmd, capture_output=True, text=True, env=env)
        assert r.returncode == 0, r.stderr[-1500:]
        rec = json.loads((d / "o" / "g3read_uit.json").read_text())
        assert rec["n"] == 231 and rec["K3"]["rule"] == "K3 (ERRATUM_O31_8 E8-1)" and rec["K3"]["set"] == "uit"
        assert rec["K3"]["per_system"]["S1"]["n"] == 231 and rec["stats"]["H3.d"]["label"].startswith("development")
        cols = json.loads((d / "o" / "cols_uit.json").read_text())
        preds = g3read.read_preds(paths, items)
        assert all(list(v) == [i for i, _f, _h in items] for v in preds.values())
        rev = d / "rev.preds.json"
        rev.write_text(json.dumps(dict(reversed(list(preds["S1"].items()))), ensure_ascii=False), encoding="utf-8")
        (d / "rev.preds.json.sha256").write_text(hashlib.sha256(rev.read_bytes()).hexdigest() + "  x\n")
        assert list(g3read.read_preds({**paths, "S1": rev}, items)["S1"]) == [i for i, _f, _h in items]
        (d / "rev.preds.json.sha256").write_text("0" * 64 + "  x\n")
        _raises(lambda: g3read.read_preds({**paths, "S1": rev}, items), "sidecar")
        mine = g3read.columns("uit", preds, g3read.references(d / "refs.json", [i for i, _f, _h in items]),
                              g3read.uit_instances(REPO / g3read.UIT_GOLD[0]))
        assert cols == mine and rec["rows"] == json.loads(json.dumps(g3read.rows(mine)))
        mi = g3read.columns("uit", preds, g3read.references(d / "refs.json", [i for i, _f, _h in items]),
                            g3read.uit_instances(REPO / g3read.UIT_GOLD[0]), gold_form="instances")
        assert rec["instance_gold_rows"]["rows"] == json.loads(json.dumps(g3read.rows(mi)))
        assert rec["instance_gold_rows"]["rows"] != rec["rows"]  # GS1: the added rows use instances only (G-2)
        assert rec["inputs"]["cols_sha256"] == hashlib.sha256((d / "o" / "cols_uit.json").read_bytes()).hexdigest()
        assert "chó" not in (d / "o" / "g3read_uit.json").read_text() and "chó" not in json.dumps(cols)
        before = (d / "o" / "cols_uit.json").read_bytes()
        assert subprocess.run(cmd, capture_output=True, text=True, env=env).returncode != 0  # written once
        assert (d / "o" / "cols_uit.json").read_bytes() == before
        (d / "o" / "g3read_uit.json").chmod(0o644)
        (d / "o" / "g3read_uit.json").unlink()
        (d / "o" / "cols_uit.json").chmod(0o644)
        assert subprocess.run(cmd, capture_output=True, text=True, env=env).returncode != 0  # cols_uit.json written once
        assert not (d / "o" / "g3read_uit.json").exists()
        kti = g3read.items_of("ktvic", REPO / "data/lb/sets/ktvic_test.tsv")
        kp = {}
        for s in g3read.SYSTEMS:
            kp[s] = d / f"kt_{s}.preds.json"
            kp[s].write_text(json.dumps({i: "con chó" for i, _f, _h in kti}, ensure_ascii=False), encoding="utf-8")
            (d / f"kt_{s}.preds.json.sha256").write_text(hashlib.sha256(kp[s].read_bytes()).hexdigest() + "  x\n")
        (d / "ktrefs.json").write_text(json.dumps({"annotations": [{"image_id": i, "caption": "con chó"}
                                                                   for i, _f, _h in kti]}, ensure_ascii=False))
        kt = cmd[:6] + ["ktvic", "--items", str(REPO / "data/lb/sets/ktvic_test.tsv"), "--refs", str(d / "ktrefs.json"),
                        "--preds", *[f"{s}={p}" for s, p in kp.items()], "--out", str(d / "k")]
        r = subprocess.run(kt, capture_output=True, text=True, env=env)
        assert r.returncode == 0, r.stderr[-500:]
        kr = json.loads((d / "k" / "g3read_ktvic.json").read_text())
        assert kr["gold"] == "113-noun lexicon, plain union (ERRATUM_O31_KG KG-1)" and kr["n"] == 558
        assert json.loads((d / "k" / "cols_ktvic.json").read_text())["gold_form"] == "plain"
        assert kr["K3"]["per_system"]["S2"]["n"] == 558 and kr["K3"]["stopped"] == [] and "instance_gold_rows" not in kr
        r = subprocess.run(cmd[:6] + ["ktvic"] + cmd[7:-1] + [str(d / "k2")],
                           capture_output=True, text=True, env=env)
        assert r.returncode != 0 and "not the pinned" in r.stderr  # the UIT list given as KTVIC's
        (d / "kt.json").write_text(json.dumps({"set": "ktvic", "stats": _k1_stats(5, 0.1, -1), "K3": {"stopped": ["S2"]}}))
        (d / "u.json").write_text(json.dumps({"set": "uit", "stats": _k1_stats(5, 0.2, -1), "K3": {"stopped": ["A-1"]}}))
        k1c = [sys.executable, "-I", "-B", str(HERE / "g3score.py"), "k1", "--ktvic", str(d / "kt.json"), "--uit"]
        r = subprocess.run(k1c + [str(d / "u.json"), "--out", str(d / "k1.json")], capture_output=True, text=True, env=env)
        assert r.returncode == 0 and json.loads((d / "k1.json").read_text())["status"] == "FIRED", r.stderr[-500:]
        assert json.loads((d / "k1.json").read_text())["K3_stopped"] == ["A-1", "S2"]
        r = subprocess.run(k1c + [str(d / "kt.json"), "--out", str(d / "k1b.json")], capture_output=True, text=True,
                           env=env)
        assert r.returncode != 0 and "needs the KTVIC and the UIT-ViIC" in r.stderr


def test_k3_e8_1_set_and_shares():
    """ERRATUM_O31_8 E8-1: the two expressions written out equal MT4 G6's file (read by AST, never imported) on every
    code point below U+30000; the share is over the list's images; empty captions do not fail and are counted."""
    from o31 import lang
    assert lang.K3_MAX == 2.0 and lang.STUDENTS == ("S1", "S2", "A-1") and lang.LIST_N == {"ktvic": 558, "uit": 231}
    cjk, out = (re.compile(x) for x in lang.file_patterns())
    assert "clean_supervision" not in sys.modules
    for cp in range(0x30000):
        ch = chr(cp)
        assert bool(lang.CJK.match(ch)) == bool(cjk.match(ch)) and bool(lang.OUT_OF_SCRIPT.match(ch)) == bool(out.match(ch)), cp
    assert not lang.fails("Một người đàn ông hôm nay đứng cạnh chiếc xe máy, \u201cmàu đỏ\u201d\u2026\nhai dòng")
    assert lang.fails("Một người 男 đứng") and lang.fails("xe Ж") and lang.fails("bóng \u2605") and lang.fails("\uff21")
    assert not lang.fails("") and lang.bad_chars("a男Жb") == 2
    caps = lambda bad, n=231, empty=0: {str(i): ("xe 车" if i < bad else "" if i < bad + empty else "xe máy")  # noqa: E731
                                        for i in range(n)}
    r = lang.k3({"S0": caps(30), "S1": caps(4), "S2": caps(5, empty=3), "A-1": caps(0)}, "uit")
    assert r["stopped"] == ["S2"] and not r["per_system"]["S0"]["stops"]  # S0 is never stopped
    assert r["per_system"]["S2"]["failing"] == 5 and r["per_system"]["S2"]["empty"] == 3
    assert abs(r["per_system"]["S2"]["share_pct"] - 100 * 5 / 231) < 1e-12 and r["per_system"]["S1"]["share_pct"] < 2.0
    chars = 5 * 4 + 223 * 6
    assert abs(r["per_system"]["S2"]["char_share_pct"] - 100 * 5 / chars) < 1e-12
    _raises(lambda: lang.k3({"S1": caps(0, n=230)}, "uit"), "all 231 captions")
    assert lang.k3({"S1": caps(12, n=558)}, "ktvic")["stopped"] == ["S1"]  # 12 / 558 = 2.15 % > 2.0
    assert lang.k3({"S1": caps(11, n=558)}, "ktvic")["stopped"] == []  # 11 / 558 = 1.97 %
    real_n = dict(lang.LIST_N)
    try:  # a share of exactly 2.0 does not stop ("greater than")
        lang.LIST_N["uit"] = 100
        assert lang.k3({"S1": caps(2, n=100)}, "uit")["stopped"] == []
    finally:
        lang.LIST_N.clear()
        lang.LIST_N.update(real_n)
    real = lang.MT4_G6
    try:
        lang.MT4_G6 = (real[0], "0" * 64, real[2])
        _raises(lang.file_patterns, "differs from its pin")
    finally:
        lang.MT4_G6 = real

def tr_mod():
    from o31 import transfer
    return transfer


def test_power_pr0_tables_by_hand():
    from o31 import power
    t = power.pr0()
    assert [round(r["largest_h_S2"], 3) for r in t] == [0.220, 0.210, 0.200, 0.180, 0.160]
    assert all(abs(r["required_D"] + 4.0107 * r["se"]) < 1e-3 for r in t)
    p = power.pr0_prime()
    assert [(round(r["rho_98"], 3), round(r["R_S2_98"], 1), round(r["rho_99"], 3), round(r["R_S2_99"], 1)) for r in p] \
        == [(0.541, 55.3, 0.547, 55.4), (0.562, 55.7, 0.570, 55.8), (0.582, 56.0, 0.593, 56.2), (0.603, 56.4, 0.616, 56.6)]
    assert power.SE_DDOF == 1 and abs(power.project(1.0) - math.sqrt(231 / 4224)) < 1e-15
    assert power.joint_bounds(0.99, 0.995) == {"bounds": [max(0.0, 0.99 + 0.995 - 1), 0.99], "upper_below_098": False}
    assert power.joint_bounds(0.97, 0.995)["upper_below_098"] and power.joint_bounds(None, 0.9)["bounds"] is None
    assert power.joint_bounds(0.3, 0.4)["bounds"][0] == 0.0


def _pr1_cols(seed=7, n=231, gap=10):
    rng = np.random.default_rng(seed)
    g = rng.integers(1, 5, n)
    c = {"gold_form": "instances"}
    for s, p, fp in (("S0", 0.7, 0.9), ("S1", 0.4, 0.2), ("S2", 0.6, 0.3)):
        c[f"g_{s}"] = g
        c[f"tp_{s}"] = rng.binomial(g, p if gap else 0.5)
        c[f"fp_{s}"] = rng.poisson(fp, n)
    return c


def test_power_pr1_cd3_and_e7_9():
    from statistics import NormalDist
    from o31 import power
    c = _pr1_cols()
    r = power.pr1(c, b=400, seed=3)
    keep = {k: np.asarray(v, float) for k, v in c.items() if k != "gold_form"}
    point, reps = metrics.bootstrap(keep, 400, 3)
    se = float(np.std(reps["vi.D"], ddof=1))
    assert r["H2"] == "IDENTIFIED" and abs(r["SE_231"] - se) < 1e-15 and r["SE_231"] > float(np.std(reps["vi.D"]))
    assert abs(r["P_H2"] - NormalDist().cdf(-point["vi.D"] / (se * math.sqrt(231 / 4224)) - 1.96)) < 1e-12
    rho = np.where(reps["vi.gap01"] > 0, reps["vi.rho"], np.nan)
    assert r["rho_ci95"] == list(metrics.ci(rho)[:2]) and r["rho_undefined"] == int(np.isnan(rho).sum())
    se_rho = float(np.std(rho[~np.isnan(rho)], ddof=1)) * math.sqrt(231 / 4224)
    assert abs(r["H1"]["P_H1"] - NormalDist().cdf((point["vi.rho"] - 0.5) / se_rho)) < 1e-12
    assert r["joint"]["bounds"][1] == min(r["H1"]["P_H1"], r["P_H2"])
    _raises(lambda: power.pr1({**c, "gold_form": "union"}), "instance gold only")
    _raises(lambda: power.pr1({k: (v[:200] if k != "gold_form" else v) for k, v in c.items()}), "231")
    flat = _pr1_cols(gap=0)
    for s in ("S0", "S1"):
        flat[f"tp_{s}"] = flat["tp_S2"]
    r0 = power.pr1(flat, b=200, seed=1)
    assert r0["H1"]["H1"] == "NOT_IDENTIFIED" and "2.0" in r0["H1"]["reason"]
    z = _pr1_cols()
    z["fp_S0"] = z["fp_S1"] = z["fp_S2"] = np.zeros(231, int)
    z["g_S0"] = z["g_S1"] = z["g_S2"] = np.zeros(231, int)  # every R undefined, D defined
    z["tp_S0"] = z["tp_S1"] = z["tp_S2"] = np.zeros(231, int)
    rz = power.pr1(z, b=100, seed=1)
    assert rz["H2"] == "NOT_IDENTIFIED" and "SE" in rz["reason"] and rz["H1"]["H1"] == "NOT_IDENTIFIED"
    orig = metrics.bootstrap
    try:  # a forced undefined replicate of D (h divides by N, so only a stand-in can make one)
        def fake(cols, b, seed):
            p, reps = orig(cols, b, seed)
            reps["vi.D"] = reps["vi.D"].copy()
            reps["vi.D"][5] = np.nan
            return p, reps
        metrics.bootstrap = fake
        ru = power.pr1(c, b=100, seed=1)
    finally:
        metrics.bootstrap = orig
    assert ru["H2"] == "NOT_IDENTIFIED" and ru["D_undefined"] == 1 and "P_H2" not in ru and ru["joint"]["bounds"] is None


def test_report_rows_cd4_seed_draws_and_r_b():
    from o31 import report_rows as rr
    d = rr.seed_draws()
    assert d.shape == (10000, 3) and (d == np.random.default_rng(20261130).integers(0, 3, size=(10000, 3))).all()
    assert d[:2].tolist() == np.random.default_rng(20261130).integers(0, 3, size=(2, 3)).tolist()
    _raises(lambda: rr.seed_draws(500), "10,000")
    rng = np.random.default_rng(2)
    n = 40
    g = rng.integers(1, 4, n)
    s0 = {"tp_S0": rng.binomial(g, 0.7), "g_S0": g, "fp_S0": rng.poisson(1, n)}
    one = {"tp_S1": rng.binomial(g, 0.4), "g_S1": g, "fp_S1": rng.poisson(0.3, n), "tp_S2": rng.binomial(g, 0.6),
           "g_S2": g, "fp_S2": rng.poisson(0.4, n), "cmp_x": rng.integers(0, 3, n), "cmp_y": rng.integers(0, 3, n),
           "cmp_k": np.full(n, 3)}
    same = rr.r_b(s0, {0: one, 1: one, 2: one}, b=300, seed=4, draws=np.zeros((300, 3), int))
    _p, reps = metrics.bootstrap({**s0, **one}, 300, 4)
    assert same["D"] == metrics.ci(reps["vi.D"]) and same["H3.d"] == metrics.ci(reps["H3.d"])
    other = {k: (v + 1 if k.startswith("fp_S2") else v) for k, v in one.items()}
    dr = np.zeros((300, 3), int)
    dr[:, 0] = 1  # seed index 1 drawn once per replicate, for S1 and S2 alike
    mixed = rr.r_b(s0, {0: one, 1: other, 2: one}, b=300, seed=4, draws=dr)
    assert mixed["D"][0] > same["D"][0]
    _raises(lambda: rr.r_b(s0, {0: one, 1: one, 2: one}, b=300, draws=np.zeros((300, 2), int)), "one row")


def test_report_rows_cd5_lexicon_validity():
    from o31 import report_rows as rr
    refs = {"1": ["Một con chó.", "Một người.", "Cảnh đường phố.", "Có người.", "Bức ảnh."],
            "2": ["Một con chó và con mèo.", "Con mèo."], "3": ["Con mèo."]}
    present = {"1": {"person"}, "2": {"cat"}, "3": set()}
    r = rr.lexicon_validity(refs, present)
    assert r["per_class"]["dog"] == {"mentioned": 2, "tp": 0, "present": 0, "precision": 0.0, "recall": None}
    assert r["per_class"]["person"]["mentioned"] == 1 and r["per_class"]["person"]["recall"] == 1.0
    assert r["per_class"]["cat"] == {"mentioned": 2, "tp": 1, "present": 1, "precision": 0.5, "recall": 1.0}
    assert r["n_reference_captions"] == 8
    assert abs(r["h_ref"] - (1 + 0 + 0 + 0 + 0 + 1 + 0 + 1) / 8) < 1e-12  # per reference caption, not per image
    pc = {f"c{k}": {"mentioned": 5, "precision": p} for k, p in enumerate([0.1, 0.2, 0.3, 0.4, 0.5, 0.5, 0.5, 0.9])}
    ranked = sorted((d["precision"], c) for c, d in pc.items())
    cut = ranked[4][0]
    assert [c for p, c in ranked if p <= cut] == ["c0", "c1", "c2", "c3", "c4", "c5", "c6"]
    many = {str(i): ["Một con chó."] * 1 for i in range(8)}
    pres = {str(i): ({"dog"} if i < 3 else set()) for i in range(8)}
    many.update({str(10 + i): [["Con mèo.", "Cái ghế.", "Chiếc xe buýt.", "Con ngựa.", "Cái bàn."][i % 5]]
                 for i in range(25)})
    pres.update({str(10 + i): ({"cat", "chair", "bus", "horse", "dining table"} if i < 10 else set()) for i in range(25)})
    r2 = rr.lexicon_validity(many, pres)
    assert len(r2["lowest5_with_ties"]) >= 5


def test_report_rows_cd6_distinct_bleu_overlap():
    from o31 import report_rows as rr
    a, b = "a b c d e".split(), "a b c x".split()
    assert abs(rr.distinct2([a, b]) - 5 / 7) < 1e-12  # pooled: bigrams ab bc cd de ab bc cx
    assert abs(rr.distinct2([a, b]) - (4 / 4 + 3 / 3) / 2) > 1e-6  # not the mean over captions
    same = rr.self_bleu4([a, list(a), list(a)])
    assert abs(same["self_bleu4"] - 1.0) < 1e-12 and same["n_scored"] == 3
    one = rr.sentence_bleu4(a, [b])
    p = [3 / 5, 2 / 4, 1 / 3, 0.1 / 2]
    assert abs(one - math.exp(sum(math.log(x) for x in p) / 4)) < 1e-12  # 4-gram: no match -> 0.1; bp 1 (5 > 4)
    short = "a b c".split()
    r = rr.self_bleu4([a, short, b])
    assert r["n_short"] == 1 and r["n_scored"] == 2
    assert abs(r["self_bleu4"] - (rr.sentence_bleu4(a, [short, b]) + rr.sentence_bleu4(b, [a, short])) / 2) < 1e-12
    assert rr.sentence_bleu4("a b c d".split(), ["a b c d e".split(), "a b c".split()]) == 1.0  # tie -> shorter
    assert abs(rr.sentence_bleu4("a b c d".split(), ["a b c d e f".split()]) - math.exp(1 - 6 / 4)) < 1e-12
    o = rr.store_overlap(["a b c d a b c d".split(), "x y".split(), "a b c q".split()], {tuple("a b c d".split())})
    assert o["n_without_4gram"] == 1 and abs(o["share"] - (2 / 5 + 0) / 2) < 1e-12  # repeats count per position
    ids = [str(i) for i in range(231)]
    assert sorted(rr.sample_ids(ids)) == sorted(ids)
    big = [f"{i:05d}" for i in range(5000)]
    s = rr.sample_ids(big)
    assert len(s) == 500 and s == [sorted(big)[i] for i in np.random.default_rng(20261131).choice(5000, 500, replace=False)]
    assert rr.sample_ids(big[::-1]) == s  # the input order does not matter: ids are sorted first
    _raises(lambda: rr.sample_ids([str(i) for i in range(600)]), "OPEN B11")  # "10" < "9" as strings


def test_report_rows_cd7_cost_and_r_g():
    from o31 import report_rows as rr
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        (d / "launch.json").write_text(json.dumps({"t0": 1000.0}))
        (d / "end.json").write_text(json.dumps({"end": 1000.0 + 7200}))
        assert rr.job_hours(d / "launch.json", d / "end.json") == 2.0
        (d / "bad.json").write_text(json.dumps({"end": 10.0}))
        _raises(lambda: rr.job_hours(d / "launch.json", d / "bad.json"), "before its launch")
    assert rr.cost_cell([2.0, 1.0], 540) == {"hours": 3.0, "gpu_s_per_image": 20.0}
    assert rr.cost_cell(None) == {"value": "not recorded"} == rr.cost_cell([])
    recs = [{"stats": {"seconds": 100.0 + i}} for i in range(69)]
    assert rr.stage1_seconds(recs) == {"mean_s": 134.0, "n": 69, "fair_rest": "not recorded"}
    _raises(lambda: rr.stage1_seconds(recs[:68]), "69 G1 records")
    rows = [{"hit_max": i < 2} for i in range(558)]
    h = rr.hit_max_share(rows)
    assert h == {"n": 558, "hit_max": 2, "share": 2 / 558}
    s = rr.l533_sentence(h)
    assert s["sentence"].startswith("S0 reaches the 160-token cap in 0.36 % of its captions")
    assert rr.l533_sentence(rr.hit_max_share([{"hit_max": False}] * 5))["sentence"] is None
    tiny = rr.l533_sentence(rr.hit_max_share([{"hit_max": True}] + [{"hit_max": False}] * 4999))
    assert tiny["sentence"] is not None and "0.02 %" in tiny["sentence"]
    _raises(lambda: rr.hit_max_share([{"hit_max": 1}]), "boolean hit_max")


def test_reading_l400_l436():
    from o31 import reading
    base = {"A3-S1_ci": (-1.0, 2.0), "S2-A8_ci": (-0.5, 0.5)}
    r = reading.l400({"k": {"S2-S1": 4.0, "S2-A3": 2.0, "A8-S1": 1.0, **base},
                      "u": {"S2-S1": 4.0, "S2-A3": 1.96, "A8-S1": 1.96, **base},
                      "m": {"S2-S1": 4.0, "S2-A3": 0.5, "A8-S1": 3.0, **base},
                      "z": {"S2-S1": 0.0, "S2-A3": 5.0, "A8-S1": 5.0, **base},
                      "v": {"S2-S1": 4.0, "S2-A3": 3.0, "A8-S1": 0.0, "A3-S1_ci": (0.1, 2.0), "S2-A8_ci": (-1, 1)}})
    assert r["k"]["key"] == "recall gain from the budget rule" and r["k"]["decompositions"] == ["S2-A3"]
    assert r["u"]["budget_explains_most"] is False and r["u"]["key"] is None
    assert r["m"]["decompositions"] == ["A8-S1"] and r["z"]["key"] == "no recall gain"
    assert r["v"]["budget_explains_most"] and r["v"]["key"] is None  # a verifier interval excludes 0
    assert reading.l436(0.979)["fires"] and not reading.l436(0.98)["fires"] and reading.l436(None)["fires"] is None


def test_controls_cd1_sentences_and_j_star():
    from o31 import controls
    breaks = ["\n", "\r", "\r\n", "\x0b", "\x0c", "\x1c", "\x1d", "\x1e", "\x85", "\u2028", "\u2029"]
    for b in breaks:
        assert controls.sentences(f"Con chó{b}con mèo") == ["Con chó", "con mèo"], repr(b)
    assert controls.sentences("Một. Hai!  Ba? Bốn… năm\n\n   \nsáu bị cắt") == ["Một.", "Hai!", "Ba?", "Bốn…", "năm",
                                                                                "sáu bị cắt"]
    assert controls.sentences("A.B ok") == ["A.B ok"]  # no white space after the stop
    assert controls.truncate("Một. Hai. Ba", 2) == "Một. Hai." and controls.truncate("Một. Hai", 5) == "Một. Hai"
    assert controls.truncate("Một.\nHai.\nBa.", 3) == "Một. Hai. Ba."
    assert controls.n_other_breaks({"a": "x\u2028y", "b": "x\ny", "c": "x\ry"}) == 2
    caps0 = {str(i): "Con chó. Cái ghế. Con mèo. Chiếc xe buýt." for i in range(231)}
    caps2 = {str(i): "Con chó và cái ghế." for i in range(231)}
    j = controls.choose_j(caps0, caps2)
    assert j["j_star"] == 2 and j["mean_m_by_j"][1] == 1.0 and j["mean_m_by_j"][12] == 4.0 and j["target_mean_m"] == 2.0
    tie = {str(i): "Con chó và con mèo." for i in range(231)}
    tie0 = {str(i): ("Con chó. Cái ghế. Con mèo." if i % 2 else "Con chó.") for i in range(231)}
    assert controls.choose_j(tie0, {str(i): "Con chó và con mèo." for i in range(231)})["j_star"] == 3  # ties: smaller j
    t2 = {str(i): ("Con chó. Cái ghế. Con mèo. Xe buýt." if i < 115 else "Con chó. Cái ghế.") for i in range(230)}
    t2["230"] = "Con chó. Cái ghế."
    res = controls.choose_j(t2, {k: "Con chó, cái ghế và một nửa." for k in t2})
    assert res["j_star"] == 2  # exact 2.0 at j = 2 and above
    _raises(lambda: controls.choose_j({"1": "x"}, {"1": "x"}), "231")
    assert tie  # unused fixture kept for readability


def test_controls_cmp_columns_identity_and_c36():
    from o31 import controls
    rng = random.Random(5)
    cls = [f"c{i}" for i in range(8)]
    ids = [str(i) for i in range(60)]
    gold = {i: set(rng.sample(cls, rng.randint(0, 4))) for i in ids}
    y = {i: rng.sample(cls, rng.randint(0, 5)) for i in ids}
    xs = [{i: rng.sample(cls, rng.randint(0, 5)) for i in ids} for _ in range(3)]
    one = controls.cmp_columns(xs[:1], y, gold, ids)
    k, gk = one["k"].sum(), one["g_k"].sum()
    d_cmr = 100 * (one["tp_x"].sum() - one["tp_y"].sum()) / gk
    d_cmp = 100 * (one["tp_x"].sum() - one["tp_y"].sum()) / k
    assert abs(d_cmr - (k / gk) * d_cmp) < 1e-9 and one["n_k0"] == int((one["k"] == 0).sum()) > 0
    three = controls.cmp_columns(xs, y, gold, ids)
    per = [controls.cmp_columns([x], y, gold, ids) for x in xs]
    assert np.allclose(three["tp_x"], np.mean([p["tp_x"] for p in per], axis=0))
    assert np.allclose(three["k"], np.mean([p["k"] for p in per], axis=0))
    caps2 = {i: "Con chó và con mèo." for i in ids}
    y0 = {i: ("Con chó." if int(i) % 3 else "Con mèo và con chó và cái ghế.") for i in ids}
    g = {i: {"dog"} for i in ids}
    r = controls.c36_rows([caps2], y0, g, ids, b=300)
    assert r["n_k0"] == 0 and r["dm"]["point"] == 2 - (40 * 1 + 20 * 3) / 60
    k = [1 if int(i) % 3 else 2 for i in ids]
    tpx = [1] * 60
    tpy = [1] * 60  # Y keeps cat, dog where k = 2
    assert abs(r["CMP_X"]["point"] - 100 * sum(tpx) / sum(k)) < 1e-9
    assert abs(r["CMP_Y"]["point"] - 100 * sum(tpy) / sum(k)) < 1e-9
    assert abs(r["CMR_X"]["point"] - 100 * sum(tpx) / 60) < 1e-9 and r["dCMP"]["ci95"][0] <= r["dCMP"]["point"]
    z = controls.c36_rows([{i: "Bầu trời." for i in ids}], y0, g, ids, b=50)
    assert z["n_k0"] == 60 and z["CMP_X"]["undefined"] == 50


def test_controls_s0_filter_cd2():
    from o31 import controls
    V = {"dog": verify.SUPPORTED, "chair": verify.REJECTED, "cat": verify.UNCERTAIN}
    cap = "Con chó nằm.  Cái ghế ở đây. Con chó và cái ghế. Bầu trời xanh"
    r = controls.s0_filter(cap, V)
    assert r["text"] == "Con chó nằm. Bầu trời xanh" and r["n_dropped"] == 2 and r["classes"] == ["dog"]
    same = "Con chó nằm.\nBầu trời xanh."
    assert controls.s0_filter(same, V)["text"] == same  # nothing removed: byte-identical
    r = controls.s0_filter("Con chó. Một con ngựa. Con mèo.", V)
    assert r["text"] == "Con chó." and r["unprobed_classes"] == ["horse"] and r["n_dropped_for_unprobed"] == 1
    units = [{"cls": "dog", "qkey": "q1"}, {"cls": "cat", "qkey": "q2"}]
    tabs = {"vintern": {"im": {"q1": 0.95, "q2": 0.05}}, "internvl3": {"im": {"q1": 0.1}}}
    v = controls.class_verdicts("im", units, tabs, [0.7, 0.2, ["vintern", "internvl3"]])
    assert v == {"dog": verify.SUPPORTED, "cat": verify.UNCERTAIN}  # internvl3 missing for q2: never refutes (E2)


def test_cues_e7_11():
    from o31 import cues
    import unicodedata
    def c(s):
        return [m["cued"] for m in cues.cued_mentions(s)]
    assert c("Không có con chó.") == [True] and c("Có thể thấy một con chó.") == [False]
    assert c("Có thể nhìn thấy con chó.") == [False] and c("Có thể có con chó.") == [True]
    assert c("Không khí trong lành và một con chó.") == [False]  # no single-syllable cue
    assert c("Dường như a b c d con chó.") == [True] and c("Dường như a b c d e con chó.") == [False]
    assert c("Con chó, không có.") == [False]  # a cue after the mention
    s = "Trông giống một con chó."
    assert cues.cued_mentions(unicodedata.normalize("NFD", s)) == cues.cued_mentions(s)
    two = cues.caption_cues("Có vẻ trời mưa. Con chó.")
    assert [m["cued"] for m in two] == [False]  # a cue in the previous sentence
    assert [m["cls"] for m in cues.cued_mentions("Con chó và con chó.")] == ["dog", "dog"]
    r = cues.rows({"1": "Không có con chó. Một con mèo.", "2": "Có lẽ là cái ghế."}, {"1": {"cat"}, "2": {"chair"}})
    assert (r["hallucinated"], r["hallucinated_cued"], r["correct"], r["correct_cued"]) == (1, 1, 2, 1)
    assert r["h_without_cued"] == 0.0 and r["CHAIR_i_without_cued"] == 0.0
    r2 = cues.rows({"1": "Con chó."}, {"1": set()})
    assert r2["h_without_cued"] == 1.0 and r2["CHAIR_i_without_cued"] == 100.0


def test_transfer_funnel_counts_and_ratios():
    """C07, ported from pkg2 unchanged (module and test)."""
    rng = random.Random(3)
    cls = [f"o{i}" for i in range(9)]
    pairs = [(set(rng.sample(cls, rng.randint(0, 4))), set(rng.sample(cls, rng.randint(0, 5)))) for _ in range(40)]
    f, ref = tr_mod().funnel_counts(pairs), gate.funnel(pairs)
    assert f["R"] == ref["R"] and f["P"] == ref["P"] and f["n"] == ref["n"]
    keep = [(g, m) for g, m in pairs if g]
    assert f["h"] == sum(len(m - g) for g, m in keep) / len(keep) and len(keep) < len(pairs)
    sup = {k: {"R": 30.0 + 4 * i, "h": 0.5 - 0.05 * i} for i, k in enumerate(tr_mod().LABELS)}
    stu = {k: {"R": 20.0 + 2 * i + 1, "h": 0.6 - 0.02 * i} for i, k in enumerate(tr_mod().LABELS)}
    r = tr_mod().ratios(sup, stu)
    assert abs(r["slope_R"] - 0.5) < 1e-12 and abs(r["slope_h"] - 0.4) < 1e-12
    assert abs(r["TR_R"] - 8 / 16) < 1e-12 and abs(r["TR_h"] - (-0.08 / -0.2)) < 1e-12
    two = tr_mod().ratios({k: sup[k] for k in ("OP_strict", "OP*")}, {k: stu[k] for k in ("OP_strict", "OP*")})
    assert "slope_R" not in two and abs(two["TR_R"] - 0.5) < 1e-12


def test_transfer_lexicon_pairs_and_sup_point():
    recs = _a8_records()
    refs = {r["image_id"]: r["reference_captions"] for r in recs}
    pairs = tr_mod().lexicon_pairs(refs, {"0": "Một con chó.", "1": ""})
    repo()
    from rescap.chair import objects_in
    assert pairs[0] == (set().union(*[set(objects_in(c)) for c in refs["0"]]), set(objects_in("Một con chó.")))
    assert pairs[2][1] == set()  # no caption -> nothing mentioned
    unc, _ = store.uncap(recs)
    rows, _ = store.rebuild(unc, scaled=False)
    k0p = gate.store_funnel(recs, store.detailed_captions(rows))
    got = tr_mod().sup_point(recs, rows, k0p)
    assert got["R"] == k0p["R"] and got["h"] == tr_mod().funnel_counts(
        tr_mod().lexicon_pairs(refs, store.detailed_captions(rows), [r["image_id"] for r in recs]))["h"]
    _raises(lambda: tr_mod().sup_point(recs, rows, {**k0p, "R": k0p["R"] + 1e-9}), "does not give")



def _k1_file(d, fired):
    p = Path(d) / "k1.json"
    p.write_text(json.dumps({"rule": "K1", "fired": fired, "status": {True: "FIRED", False: "NOT FIRED"}.get(fired, "OPEN"),
                             "K3_stopped": []}))
    return p, hashlib.sha256(p.read_bytes()).hexdigest()


def test_jobs_clock_cap_and_g5_gate():
    from o31 import jobs
    assert jobs.JOBS["S0-two-t1"] == (1.0, None) and jobs.JOBS["EB3-sft"][0] == 12.0 and jobs.JOBS["M7"] == (2.0, "M7")  # ERRATUM_O31_8 E8-4
    assert jobs.JOBS["A8"][0] == 7.0 and jobs.JOBS["EB5"][0] == 3.0 and jobs.JOBS["M9"][0] == 2.0
    with tempfile.TemporaryDirectory() as d:
        p, s = _k1_file(d, False)
        assert jobs.require_k1_not_fired(p, s)["fired"] is False
        _raises(lambda: jobs.require_k1_not_fired(p, "0" * 64), "sha of the G3-read record")
        for fired in (True, None):
            p, s = _k1_file(d, fired)
            _raises(lambda: jobs.require_k1_not_fired(p, s), "no added GPU job runs")
        root = Path(d) / "job"
        t0 = jobs.clock(root, "S0-two-t1")
        assert jobs.clock(root, "S0-two-t1") == t0
        _raises(lambda: jobs.clock(root, "M7"), "not the clock of M7")
        _raises(lambda: jobs.clock(root, "nope"), "unknown job")
        assert jobs.guarded(root, "S0-two-t1", "x", lambda: 5) == 5
        (root / "launch.json").chmod(0o644)
        (root / "launch.json").write_text(json.dumps({"t0": time.time() - 1.01 * 3600, "job": "S0-two-t1", "cap_h": 1.0}))
        with contextlib.redirect_stdout(io.StringIO()):
            assert jobs.guarded(root, "S0-two-t1", "x", lambda: 5) == 4
        _raises(lambda: jobs.guarded(root, "S0-two-t1", "x", lambda: 5), "no resume")
        r2 = Path(d) / "j2"
        jobs.clock(r2, "M8")
        e = jobs.end(r2, "M8")
        assert e["job"] == "M8" and not e["stopped"]
        try:
            jobs.end(r2, "M8")
        except FileExistsError:
            pass
        else:
            raise AssertionError("end.json written twice")


def test_s0two_prompt_gate_and_record():
    s0two = _launcher("s0two")
    p = s0two.plan(1, {})
    assert hashlib.sha256(p["prompt"].encode()).hexdigest() == s0two.TWO_SHA and p["max_new_tokens"] == 160
    try:
        s0two.plan(8, {})
    except ValueError as e:
        assert "parity" in str(e)
    else:
        raise AssertionError("batch 8 without a parity record")
    orig = s0two.TWO_SHA
    try:
        s0two.TWO_SHA = "0" * 64
        _raises(s0two.two_prompt, "differs from the E-B1 (c) sha256")
    finally:
        s0two.TWO_SHA = orig
    saved = decode.load_student, decode.make_generate
    seen = []
    try:
        decode.load_student = lambda snap, adapter: (None, None, {"base_revision": "r", "adapter_sha256": adapter,
                                                                   "base_dtype": "bfloat16"})
        decode.make_generate = lambda m, pr, prompt, mx=160: seen.append((prompt, mx)) or (
            lambda ims: [([5, 3], "invented caption", k == 0) for k in range(len(ims))])
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            tsv = _g3_decode_fixture(d, 4)
            k1, ks = _k1_file(d, False)
            argv = ["--root", str(d / "job"), "--k1", str(k1), "--k1-sha", ks, "--snapshot", str(d), "--items", str(tsv),
                    "--images", str(d / "img"), "--batch", "1", "--out", str(d / "two")]
            _raises(lambda: s0two.main(argv), "pinned KTVIC test 558 or UIT-ViIC test 231")
            assert not (d / "job").exists()
            s0two.TIER1 = s0two.TIER1 | {hashlib.sha256(tsv.read_bytes()).hexdigest()}
            with contextlib.redirect_stdout(io.StringIO()):
                assert s0two.main(argv) == 0
            rec = json.loads((d / "two.run.json").read_text())
            assert rec["system"] == "S0-two" and rec["prompt_sha256"] == s0two.TWO_SHA and rec["n"] == 4
            assert rec["hit_max"] == {"n": 4, "hit_max": 4, "share": 1.0} and rec["job"] == "S0-two-t1"
            assert seen == [(p["prompt"], 160)] and "invented" not in json.dumps(rec)
            assert json.loads((d / "job" / "launch.json").read_text())["cap_h"] == 1.0
            _raises(lambda: s0two.main(argv), "run.json exists")
            k1f, kf = _k1_file(d, True)
            _raises(lambda: s0two.main(argv[:2] + ["--k1", str(k1f), "--k1-sha", kf] + argv[6:]), "no added GPU job")
    finally:
        decode.load_student, decode.make_generate = saved


def _uit_decodes(d, caps_by_sys):
    from o31 import g3read
    items = g3read.items_of("uit", REPO / "data/lb/sets/uitviic_test.tsv")
    paths = {}
    for s, fn in caps_by_sys.items():
        p = d / f"{s}.preds.json"
        p.write_text(json.dumps({i: fn(k) for k, (i, _f, _h) in enumerate(items)}, ensure_ascii=False), encoding="utf-8")
        (d / f"{s}.preds.json.sha256").write_text(hashlib.sha256(p.read_bytes()).hexdigest() + "  x\n")
        paths[s] = p
    return items, paths


def test_t1rows_jstar_eb1_records():
    t1 = _launcher("t1rows")
    from o31 import controls, g3read
    uit = str(REPO / "data/lb/sets/uitviic_test.tsv")
    gold = str(REPO / g3read.UIT_GOLD[0])
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        items, paths = _uit_decodes(d, {"S0": lambda k: "Một người. Một quả bóng. Một cái ghế. Một con chó.",
                                        "S1": lambda k: "Một người.", "S2": lambda k: "Một người và quả bóng.",
                                        "S0-two": lambda k: "Một người. Một quả bóng."})
        with contextlib.redirect_stdout(io.StringIO()):
            assert t1.main(["jstar", "--items", uit, "--s0", str(paths["S0"]), "--s2", str(paths["S2"]),
                            "--out", str(d / "j.json")]) == 0
        j = json.loads((d / "j.json").read_text())
        assert j["j_star"] == 2 and j["inputs"]["s0_sha256"] == hashlib.sha256(paths["S0"].read_bytes()).hexdigest()
        _raises(lambda: t1.main(["jstar", "--items", uit, "--s0", str(paths["S0"]), "--s2", str(paths["S2"]),
                                 "--out", str(d / "j.json")]), "exists")
        parts = d / "S0.partial.jsonl"
        parts.write_text("".join(json.dumps({"image_id": i, "hit_max": k < 3}) + "\n" for k, (i, _f, _h) in enumerate(items)))
        argv = ["eb1", "--items", uit, "--instance-gold", gold, "--jstar", str(d / "j.json"), "--preds",
                *[f"{s}={p}" for s, p in paths.items()], "--partial", f"S0={parts}", "--out", str(d / "e.json")]
        with contextlib.redirect_stdout(io.StringIO()):
            assert t1.main(argv) == 0
        e = json.loads((d / "e.json").read_text())
        assert e["j_star"] == 2 and set(e["rows"]) == {"S0", "S1", "S2", "S0-two", "S0-trunc"}
        assert e["rows"]["S0-trunc"]["classes_per_caption"] == 2.0 and e["rows"]["S0"]["classes_per_caption"] == 4.0
        assert set(e["count_matched"]) == {"S0", "S0-trunc", "S0-two"} and e["count_matched"]["S0-two"]["dm"]["point"] == 0
        assert e["R_g"]["S0"]["hit_max"] == 3 and e["E7_4c"]["sentence"] and "Một" not in (d / "e.json").read_text()
        caps = json.loads(paths["S0"].read_text())
        inst = g3read.uit_instances(Path(gold))
        want = controls.c36_rows([json.loads(paths["S2"].read_text())],
                                 {i: controls.truncate(caps[i], 2) for i in caps}, {i: inst[i] for i in caps},
                                 [i for i, _f, _h in items])
        assert e["count_matched"]["S0-trunc"] == json.loads(json.dumps(want))
        other = d / "j2.json"
        other.write_text(json.dumps({**j, "inputs": {**j["inputs"], "s0_sha256": "0" * 64}}))
        _raises(lambda: t1.main(argv[:6] + [str(other)] + argv[7:-1] + [str(d / "e2.json")]), "not chosen on these")
        _raises(lambda: t1.main(["eb1", "--items", uit, "--instance-gold", gold, "--jstar", str(d / "j.json"),
                                 "--preds", f"S0={paths['S0']}", "--out", str(d / "e3.json")]), "needs S0, S1 and S2")


def test_t1rows_eb2_on_g3v_tables():
    t1 = _launcher("t1rows")
    from o31 import g3read
    uit = REPO / "data/lb/sets/uitviic_test.tsv"
    gold = str(REPO / g3read.UIT_GOLD[0])
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        items, paths = _uit_decodes(d, {"S0": lambda k: "Con chó nằm. Cái ghế ở đây. Bầu trời.",
                                        "S2": lambda k: "Con chó nằm."})
        s0 = vcoco.read_decode(paths["S0"], items)
        work, units = vcoco.pa_work(s0, items)
        g = d / "g3v"
        rec = {"n_images": len(units), "n_propositions": sum(len(u["classes"]) for u in units),
               "preds_sha256": hashlib.sha256(paths["S0"].read_bytes()).hexdigest(),
               "items_sha256": hashlib.sha256(uit.read_bytes()).hexdigest()}
        g.mkdir()
        vcoco.write_pa(g, rec, units)
        for f in vcoco.FAMILIES:
            (g / f).mkdir()
            rows = [{"image": fn, "q": k, "p_yes": 0.95 if "chó" in q else (0.05 if f == "vintern" else 0.2)}
                    for fn, qs in work for k, q in qs]
            (g / f / "probes.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
            (g / f / "probes.jsonl.sha256").write_text(hashlib.sha256((g / f / "probes.jsonl").read_bytes()).hexdigest()
                                                       + "  probes.jsonl\n")
        kp, ksha, k = _g3_stores(d)
        argv = ["eb2", "--items", str(uit), "--instance-gold", gold, "--s0", str(paths["S0"]), "--s2", str(paths["S2"]),
                "--g3v", str(g), "--k0", str(kp), "--k0-sha", ksha, "--out", str(d / "f.json")]
        with contextlib.redirect_stdout(io.StringIO()):
            assert t1.main(argv) == 0
        f = json.loads((d / "f.json").read_text())
        assert f["op_star"] == k["decision"]["op_star"]["op"]
        assert f["rows"]["S0-filter"]["classes_per_caption"] == 1.0 and f["rows"]["S0"]["classes_per_caption"] == 2.0
        assert f["unprobed_classes"] == [] and f["count_matched_S2_vs_S0-filter"]["dCMP"]["point"] == 0.0
        twin = d / "S0b.preds.json"  # the same captions in other bytes: the same units, another decode file
        twin.write_text(json.dumps(json.loads(paths["S0"].read_text(encoding="utf-8")), ensure_ascii=False, indent=1),
                        encoding="utf-8")
        (d / "S0b.preds.json.sha256").write_text(hashlib.sha256(twin.read_bytes()).hexdigest() + "  x\n")
        a2 = list(argv)
        a2[a2.index("--s0") + 1], a2[-1] = str(twin), str(d / "f3.json")
        _raises(lambda: t1.main(a2), "did not probe this S0 decode")
        (g / "internvl3" / "probes.jsonl").write_text("{}\n")
        argv[-1] = str(d / "f2.json")
        if "internvl3" in f["op_star"][2]:
            _raises(lambda: t1.main(argv), "differs from its sha")
        (g / "vintern" / "STOP.json").write_text("{}")
        _raises(lambda: t1.main(argv), "E-B2 NOT RUN")


def _eb3_fixture(d):
    """k0.json with real stores for S1, OP*, OP_mid, OP_25 and OP_75, its ops5.json (IDENTIFIED) and an a8.json."""
    d = Path(d)
    kp, _s, k = _g3_stores(d)
    pre = points.extra_points(k)
    assert pre["result"] == "IDENTIFIED", pre["result"]
    for lab in ("OP_25", "OP_75"):
        i = pre["five"][lab]["grid_index"]
        e = k["points"][i]
        f = d / "st" / e["store"] / "sft.jsonl"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps({"image_id": "1", "prompt": "invented", "response": f"invented {lab}"}) + "\n")
        e["sft_sha256"] = hashlib.sha256(f.read_bytes()).hexdigest()
    k["inputs"] = {"n_records": 3, "n_excluded": 1, "exclude_sha256": "e" * 64}
    kp.write_text(json.dumps(k))
    ksha = hashlib.sha256(kp.read_bytes()).hexdigest()
    o5 = _launcher("ops5")
    with contextlib.redirect_stdout(io.StringIO()):
        assert o5.main(["--k0", str(kp), "--out", str(d / "o5")]) == 0
    op5 = d / "o5" / "ops5.json"
    a8 = d / "st" / "A8" / "sft.jsonl"
    a8.parent.mkdir(parents=True)
    a8.write_text(json.dumps({"image_id": "1", "prompt": "invented", "response": "invented a8"}) + "\n")
    a8j = d / "a8.json"
    a8j.write_text(json.dumps({"store": "A8", "sft_sha256": hashlib.sha256(a8.read_bytes()).hexdigest(),
                               "inputs": dict(k["inputs"])}))
    return kp, ksha, k, op5, a8j


def test_eb3_guards_training_and_decodes():
    eb3 = _launcher("eb3")
    orig, seen = train.launch, []
    saved = decode.load_student, decode.make_generate
    try:
        train.launch = _fake_launch(seen)
        decode.load_student = lambda snap, adapter: (None, None, {"base_revision": "r", "adapter_sha256": "x",
                                                                   "base_dtype": "bfloat16"})
        decode.make_generate = lambda m, pr, prompt: (lambda ims: [([5, 3], "invented caption", False) for _ in ims])
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            kp, ksha, k, op5, a8j = _eb3_fixture(d)
            k1, k1s = _k1_file(d, False)
            o5sha = hashlib.sha256(op5.read_bytes()).hexdigest()
            base = ["--k0", str(kp), "--k0-sha", ksha, "--store-dir", str(d / "st"), "--k1", str(k1), "--k1-sha", k1s]
            sft = ["sft", "--root", str(d / "eb3"), "--ops5", str(op5), "--ops5-sha", o5sha] + base
            for lab in ("OP_25", "OP_75"):
                assert eb3.main(sft + ["--label", lab, "--out", str(d / f"ad_{lab}")]) == 0
                rec = json.loads((d / "eb3" / f"train_{lab}.json").read_text())
                want = json.loads(op5.read_text())["five"][lab]["sft_sha256"]
                assert rec["store_sha256"] == want and rec["n_steps"] == rec["global_step"] == 6 and rec["seed"] == 42
                assert seen[-1]["data"] == str(d / "st" / json.loads(op5.read_text())["five"][lab]["store"])
                assert seen[-1]["rows_s1"] == 24 and seen[-1]["arm"] == "S2"
            assert json.loads((d / "eb3" / "launch.json").read_text())["cap_h"] == 12.0
            _raises(lambda: eb3.main(sft + ["--label", "OP_25", "--out", str(d / "x")]), "exists")
            bad = ["sft", "--root", str(d / "e2"), "--ops5", str(op5), "--ops5-sha", "0" * 64] + base
            _raises(lambda: eb3.main(bad + ["--label", "OP_25", "--out", str(d / "y")]), "decision log recorded")
            bad = ["sft", "--root", str(d / "e2"), "--ops5", str(op5), "--ops5-sha", o5sha] + base
            bad[bad.index("--k0-sha") + 1] = "f" * 64
            _raises(lambda: eb3.main(bad + ["--label", "OP_25", "--out", str(d / "y")]), "sha of the P1 record")
            o5x = d / "o5x" / "ops5.json"
            o5x.parent.mkdir()
            o5x.write_text(json.dumps({**json.loads(op5.read_text()), "k0_sha256": "c" * 64}))
            (d / "o5x" / "ops5.json.sha256").write_text(hashlib.sha256(o5x.read_bytes()).hexdigest() + "  ops5.json\n")
            bx = ["sft", "--root", str(d / "e4"), "--ops5", str(o5x), "--ops5-sha",
                  hashlib.sha256(o5x.read_bytes()).hexdigest()] + base
            _raises(lambda: eb3.main(bx + ["--label", "OP_25", "--out", str(d / "y")]), "not computed from P1's")
            train.launch = _fake_launch(seen, step_delta=-1)
            assert eb3.main(sft[:2] + [str(d / "e5")] + sft[3:] + ["--label", "OP_25", "--out", str(d / "short")]) == 3
            assert json.loads((d / "e5" / "train_OP_25.json").read_text())["global_step_equals_n_steps"] is False
            train.launch = _fake_launch(seen)
            st = d / "st" / json.loads(op5.read_text())["five"]["OP_75"]["store"] / "sft.jsonl"
            st.write_text(st.read_text() + "\n{}\n")
            (d / "eb3" / "train_OP_75.json").chmod(0o644)
            (d / "eb3" / "train_OP_75.json").unlink()
            _raises(lambda: eb3.main(sft + ["--label", "OP_75", "--out", str(d / "z")]), "ops5.json names")
            assert eb3.main(["sft-a8", "--root", str(d / "a8"), "--a8", str(a8j), "--a8-sha",
                             hashlib.sha256(a8j.read_bytes()).hexdigest()] + base + ["--out", str(d / "ad_a8")]) == 0
            assert json.loads((d / "a8" / "launch.json").read_text())["cap_h"] == 7.0
            a8s = {**json.loads(a8j.read_text()), "sft_sha256": "0" * 64}
            (d / "a8s.json").write_text(json.dumps(a8s))
            _raises(lambda: eb3.main(["sft-a8", "--root", str(d / "a8y"), "--a8", str(d / "a8s.json"), "--a8-sha",
                                      hashlib.sha256((d / "a8s.json").read_bytes()).hexdigest()] + base
                                     + ["--out", str(d / "q2")]), "A8 store is not")
            a8bad = json.loads(a8j.read_text())
            a8bad["inputs"]["n_excluded"] = 0
            (d / "a8b.json").write_text(json.dumps(a8bad))
            _raises(lambda: eb3.main(["sft-a8", "--root", str(d / "a8x"), "--a8", str(d / "a8b.json"), "--a8-sha",
                                      hashlib.sha256((d / "a8b.json").read_bytes()).hexdigest()] + base
                                     + ["--out", str(d / "q")]), "CC-530 R4")
            tsv = _g3_decode_fixture(d, 3)
            eb3.TIER1 = eb3.TIER1 | {hashlib.sha256(tsv.read_bytes()).hexdigest()}
            dec = ["decode", "--label", "OP_25", "--root", str(d / "dec"), "--k1", str(k1), "--k1-sha", k1s,
                   "--train-record", str(d / "eb3" / "train_OP_25.json"), "--snapshot", str(d), "--adapter",
                   str(d / "ad_OP_25"), "--items", str(tsv), "--images", str(d / "img"), "--batch", "1",
                   "--out", str(d / "op25")]
            _raises(lambda: eb3.main(dec), "needs ops5.json")
            _raises(lambda: eb3.main(dec + ["--ops5", str(o5x), "--ops5-sha", hashlib.sha256(o5x.read_bytes()).hexdigest()]),
                    "the recorded one that the training used")
            dec = dec + ["--ops5", str(op5), "--ops5-sha", o5sha]
            with contextlib.redirect_stdout(io.StringIO()):
                assert eb3.main(dec) == 0
            r = json.loads((d / "op25.run.json").read_text())
            assert r["label"] == "OP_25" and r["n"] == 3 and json.loads((d / "dec" / "launch.json").read_text())["cap_h"] == 2.0
            (d / "ad_a8" / "adapter_model.safetensors").write_bytes(b"another invented adapter")
            dec2 = list(dec)
            dec2[dec2.index("--adapter") + 1] = str(d / "ad_a8")
            dec2[dec2.index("--out") + 1] = str(d / "op25b")
            _raises(lambda: eb3.main(dec2), "not the one trained")
            dec3 = list(dec)
            dec3[2] = "OP_75"
            dec3[dec3.index("--out") + 1] = str(d / "op75")
            _raises(lambda: eb3.main(dec3), "no complete training record")
            (d / "fired").mkdir()
            k1f, k1fs = _k1_file(d / "fired", True)
            dec4 = list(dec)
            dec4[dec4.index("--k1") + 1], dec4[dec4.index("--k1-sha") + 1] = str(k1f), k1fs
            _raises(lambda: eb3.main(dec4), "no added GPU job")
            ni = json.loads(op5.read_text())
            ni["result"] = "NOT_IDENTIFIED"
            op5b = d / "o5b" / "ops5.json"
            op5b.parent.mkdir()
            op5b.write_text(json.dumps(ni))
            (d / "o5b" / "ops5.json.sha256").write_text(hashlib.sha256(op5b.read_bytes()).hexdigest() + "  ops5.json\n")
            nb = ["sft", "--root", str(d / "e3"), "--ops5", str(op5b), "--ops5-sha",
                  hashlib.sha256(op5b.read_bytes()).hexdigest()] + base
            _raises(lambda: eb3.main(nb + ["--label", "OP_25", "--out", str(d / "w")]), "not IDENTIFIED")
    finally:
        train.launch = orig
        decode.load_student, decode.make_generate = saved


def test_vcd_settings_noise_and_step():
    from o31 import vcd
    assert vcd.SETTINGS == {"alpha": 1.0, "beta": 0.1, "t_step": 500, "seed": 42, "batch": 1, "max_new_tokens": 160}
    from PIL import Image
    im = Image.new("RGB", (9, 7), (120, 30, 200))
    x = np.asarray(im, dtype=np.float32) / 255.0
    abar = float(np.cumprod(1.0 - np.linspace(1e-4, 0.02, 1000, dtype=np.float64))[499])
    eps = np.random.default_rng(42).standard_normal(x.shape)
    hand = (np.clip((abar ** 0.5) * x + ((1.0 - abar) ** 0.5) * eps, 0.0, 1.0) * 255.0).astype("uint8")
    assert np.asarray(vcd.noisy(im)).tobytes() == hand.tobytes() == np.asarray(vcd.noisy(im)).tobytes()
    import torch
    la = torch.tensor([[2.0, 1.9, -5.0, -1.0]])
    lb = torch.tensor([[2.5, 0.0, -9.0, -6.0]])
    assert vcd.next_token(la, lb, 1.0, 0.1) == 1  # 2la - lb = [1.5, 3.8, -1, 4]; token 3 has p < 0.1 max p: masked
    assert vcd.next_token(la, lb, 0.0, 0.0) == int(la.argmax())
    assert vcd.next_token(la, torch.tensor([[0.0, 9.0, 0.0, 0.0]]), 1.0, 0.1) == 0  # mask from the original stream
    real = vcd.PORT_SHA
    try:
        vcd.PORT_SHA = "0" * 64
        _raises(vcd.port_noise, "differs from its pin")
    finally:
        vcd.PORT_SHA = real


def test_vcd_alpha0_is_greedy_on_the_tiny_model():
    from o31 import vcd
    proc, net = _tiny()
    ims = _imgs(5)
    g0 = decode.make_generate(net, proc, decode.PROMPTS["vi"], max_new_tokens=8)
    gv = vcd.make_vcd_generate(net, proc, decode.PROMPTS["vi"], alpha=0.0, beta=0.0, max_new_tokens=8)
    assert [g0([im])[0][0] for im in ims] == [gv([im])[0][0] for im in ims]
    assert [g0([im])[0][2] for im in ims] == [gv([im])[0][2] for im in ims]
    g1 = vcd.make_vcd_generate(net, proc, decode.PROMPTS["vi"], max_new_tokens=8)
    out1 = [g1([im])[0] for im in ims]
    assert [o[0] for o in out1] != [g0([im])[0][0] for im in ims]
    ended = [o for o in out1 if not o[2]]
    assert ended and all(o[0][-1] in (1, 3) for o in ended)  # the stop token is kept, as decode.until_eos
    _raises(lambda: gv(ims[:2]), "batch 1")



def test_vcd_c30_c55_c45_and_launcher():
    from o31 import vcd
    """C30: noise form recorded; C55: decode.py's image budget asserted (a 1,024-token processor refuses); C45: only
    M8's arms change alpha, M8 needs its keep record and UIT-ViIC 231; the registered row keeps alpha 1."""
    from datetime import datetime, timezone
    cv = _launcher("cvcd")
    assert vcd.alpha_of("C-VCD") == 1.0 and vcd.alpha_of("C-VCD@a0.5") == 0.5 and vcd.alpha_of("C-VCD@a2") == 2.0
    _raises(lambda: vcd.alpha_of("C-VCD@a3"), "not C-VCD or one of M8's arms")
    assert "1b7bf812" in vcd.NOISE_FORM and "option B" in vcd.NOISE_FORM

    class IP:
        min_pixels, max_pixels = 256 * 784, 512 * 784

    class Proc:
        image_processor = IP()
    assert vcd.visual_budget(Proc()) == 512
    IP.max_pixels = 1024 * 784
    _raises(lambda: vcd.visual_budget(Proc()), "512 visual tokens")
    IP.max_pixels = 512 * 784
    saved = decode.load_student, vcd.make_vcd_generate
    seen = []
    try:
        decode.load_student = lambda snap, adapter: (None, Proc(), {"base_revision": "r", "adapter_sha256": None,
                                                                     "base_dtype": "bfloat16"})
        vcd.make_vcd_generate = lambda m, p, prompt, alpha=1.0: seen.append((prompt, alpha)) or (
            lambda ims: [([5, 3], "invented caption", False)])
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            tsv = _g3_decode_fixture(d, 3)
            k1, k1s = _k1_file(d, False)
            argv = ["--arm", "C-VCD", "--root", str(d / "j"), "--k1", str(k1), "--k1-sha", k1s, "--snapshot", str(d),
                    "--items", str(tsv), "--images", str(d / "img"), "--out", str(d / "v")]
            _raises(lambda: cv.main(argv), "pinned KTVIC test 558 or UIT-ViIC test 231")
            cv.TIER1 = cv.TIER1 | {hashlib.sha256(tsv.read_bytes()).hexdigest()}
            with contextlib.redirect_stdout(io.StringIO()):
                assert cv.main(argv) == 0
            r = json.loads((d / "v.run.json").read_text())
            assert r["settings"]["alpha"] == 1.0 and r["settings"]["beta"] == 0.1 and r["visual_tokens"] == 512
            assert r["noise_form"] == vcd.NOISE_FORM and r["job"] == "C-VCD-t1" and seen[-1] == (decode.PROMPTS["vi"], 1.0)
            assert json.loads((d / "j" / "launch.json").read_text())["cap_h"] == 2.0
            m8 = ["--arm", "C-VCD@a2"] + argv[2:]
            m8[m8.index("--root") + 1], m8[-1] = str(d / "m8"), str(d / "m8v")
            _raises(lambda: cv.main(m8), "UIT-ViIC test 231 only")
            cv.UIT = hashlib.sha256(tsv.read_bytes()).hexdigest()
            _raises(lambda: cv.main(m8), "G3's launch.json")
            lj = d / "g3launch.json"
            t0 = datetime(2026, 11, 30, 6, 0, 0, tzinfo=timezone.utc).timestamp()
            lj.write_text(json.dumps({"t0": t0, "job": "G3", "cap_h": 20.0}))
            drop = d / "rec.json"
            drop.write_text(json.dumps({"decisions": {"M8": "drop"}, "recorded_utc": "2026-11-29T01:00:00Z",
                                        "given_by": {"M8": {"by": "agent", "ref": "LOG-1"}}}))
            _raises(lambda: cv.main(m8 + ["--g3-launch", str(lj), "--modules", str(drop)]), "M8 is dropped")
            with contextlib.redirect_stdout(io.StringIO()):
                assert cv.main(m8 + ["--g3-launch", str(lj)]) == 0  # the default keeps M8
            r = json.loads((d / "m8v.run.json").read_text())
            assert r["settings"]["alpha"] == 2.0 and r["settings"]["beta"] == 0.1 and r["job"] == "M8"
            assert seen[-1] == (decode.PROMPTS["vi"], 2.0)
            assert json.loads((d / "m8" / "launch.json").read_text())["cap_h"] == 2.0
    finally:
        decode.load_student, vcd.make_vcd_generate = saved


def test_family_t_holm_and_membership():
    from o31 import familyt
    m = {"T-1": {"label": "COMPUTED", "p": 0.01}, "T-2": {"label": "COMPUTED", "p": 0.04},
         "T-3": {"label": "NOT_IDENTIFIED", "p": 0.001}, "T-4": familyt.t4_member({"label": "NOT_IDENTIFIED", "p": 1.0})}
    got = familyt.family_T(m)
    assert {k: got[k]["p_holm"] for k in got} == {"T-1": 0.04, "T-2": 0.12, "T-3": 1.0, "T-4": 1.0}
    assert [got[k]["verdict"] for k in familyt.MEMBERS] == ["PASS", "FAIL", "NOT_IDENTIFIED", "NOT_IDENTIFIED"]
    edge = {**m, "T-1": {"label": "COMPUTED", "p": 0.0115}}  # Holm-adjusted 0.046: PASS
    assert familyt.family_T(edge)["T-1"]["verdict"] == "PASS"
    edge["T-1"] = {"label": "COMPUTED", "p": 0.0125}  # adjusted exactly 0.05: FAIL (PASS iff < 0.05)
    assert familyt.family_T(edge)["T-1"]["p_holm"] == 0.05 and familyt.family_T(edge)["T-1"]["verdict"] == "FAIL"
    m["T-3"] = {"label": "NOT RUN", "p": None}
    assert familyt.family_T(m)["T-2"]["p_holm"] == 0.12 and familyt.family_T(m)["T-3"]["verdict"] == "NOT RUN"
    _raises(lambda: familyt.family_T({k: m[k] for k in ("T-1", "T-2", "T-4")}), "exactly the members")
    _raises(lambda: familyt.t4_member({"label": None, "p": 1.0}), "T-4 label")
    assert familyt.t4_member({"label": "COMPUTED", "p": 0.2}) == {"label": "COMPUTED", "p": 0.2}


def _t_cols(n=80, seed=5):
    rng = np.random.default_rng(seed)
    g = rng.integers(1, 6, n).astype(float)
    c = {"g": g}
    for s, q in (("S2", 0.6), ("tr", 0.4), ("two", 0.5)):
        c[f"tp_{s}"] = rng.binomial(g.astype(int), q).astype(float)
        c[f"fp_{s}"] = rng.integers(0, 3, n).astype(float)
    c["cmp_k"] = rng.integers(0, 4, n).astype(float)
    c["cmp_x"] = np.minimum(c["cmp_k"], rng.integers(0, 4, n))
    c["cmp_y"] = np.minimum(c["cmp_k"], rng.integers(0, 3, n))
    return c


def test_family_t_statistics_and_dominance():
    from o31 import familyt
    c = _t_cols()
    point, reps = familyt.boot(c, familyt.t_stats, b=400, seed=3)
    assert abs(point["T1.d"] - (100 * c["cmp_x"].sum() / c["cmp_k"].sum() - 100 * c["cmp_y"].sum() / c["cmp_k"].sum())) < 1e-9
    assert abs(point["T2.dh"] - (c["fp_S2"].sum() - c["fp_tr"].sum()) / 80) < 1e-12
    p = familyt.t_pvalues(reps)
    pr, ph = metrics.p_null(reps["T3.dR"], 0.0, "le"), metrics.p_null(reps["T3.dh"], 0.0, "ge")
    assert p["T-3"] == max(pr, ph) and pr != ph
    assert p["T-1"] == metrics.p_null(reps["T1.d"], 0.0, "le")
    assert p["T-2"] == max(metrics.p_null(reps["T2.dR"], 0.0, "le"), metrics.p_null(reps["T2.dh"], 0.0, "ge"))
    idx = next(metrics.index_chunks(80, 400, 3))[0]
    assert abs(reps["T2.dR"][0] - (100 * c["tp_S2"][idx].sum() / c["g"][idx].sum() - 100 * c["tp_tr"][idx].sum() / c["g"][idx].sum())) < 1e-9


def test_family_t_leaves_the_secondary_family_alone():
    from o31 import familyt
    reps = _sec_reps(frac=0.02)
    point = {"H3.d": 5.0, "H4.dRT": 20.0, "H4.dFA": 0.0, "en.dR21": 5.0, "en.D": -0.1}
    before = metrics.secondary(point, reps)
    rep = familyt.report(point, reps, {k: {"label": "COMPUTED", "p": 0.001} for k in familyt.MEMBERS})
    assert rep["secondary"] == before == metrics.secondary(point, reps)
    assert {k: v["p_holm"] for k, v in rep["T"].items()} == {k: 0.004 for k in familyt.MEMBERS}


def test_mme_cd10_parser_and_scores():
    from o31 import mme
    assert [mme.parse(x) for x in ("Yes", "no.", "Nope", "yesterday", "No, it is not", "Không", "  YES!", "**yes**",
                                   "Yes, it is", "nothing", "1 yes")] == \
        ["yes", "no", None, None, "no", None, "yes", "yes", "yes", None, "yes"]
    rows = [{"image": "i1", "subtask": "color", "answer": "Yes", "output": "Yes."},
            {"image": "i1", "subtask": "color", "answer": "No", "output": "No"},
            {"image": "i2", "subtask": "color", "answer": "Yes", "output": "Yes"},
            {"image": "i2", "subtask": "color", "answer": "No", "output": "Maybe"},
            {"image": "i3", "subtask": "OCR", "answer": "No", "output": "yes"},
            {"image": "i3", "subtask": "OCR", "answer": "Yes", "output": "yes"},
            {"image": "i4", "subtask": "code_reasoning", "answer": "No", "output": "no"},
            {"image": "i4", "subtask": "code_reasoning", "answer": "Yes", "output": "yes"}]
    img = mme.image_rows(rows)
    s = mme.scores_of({k: v.sum() for k, v in mme.columns(img).items()})
    assert s["color"] == 100 * (3 / 4 + 1 / 2) and s["OCR"] == 100 * (1 / 2 + 0) and s["code_reasoning"] == 200
    assert s["perception"] == s["color"] + s["OCR"] and s["cognition"] == 200
    _raises(lambda: mme.image_rows(rows[:3]), "exactly two questions")
    _raises(lambda: mme.image_rows([{**rows[0], "subtask": "poetry"}]), "unknown MME subtask")
    worse = mme.image_rows([{**r, "output": "no"} for r in rows])
    d = mme.paired(img, worse, b=200, seed=1)
    sw = mme.scores_of({k: v.sum() for k, v in mme.columns(worse).items()})
    assert abs(d["perception"]["point"] - (s["perception"] - sw["perception"])) < 1e-9
    _raises(lambda: mme.paired(img, worse[::-1]), "same images")


def _mme_pin(d, utc="2026-11-29T01:00:00Z", allow=True, items=None):
    items = items or d / "items.jsonl"
    pin = {"repository": "invented/mme", "revision": "0" * 40, "terms": "invented terms text", "terms_allow": allow,
           "files": {"items.jsonl": hashlib.sha256(Path(items).read_bytes()).hexdigest()}, "recorded_utc": utc}
    (d / "pin.json").write_text(json.dumps(pin))
    return d / "pin.json"


def test_mme_overlap_pin_and_runner():
    from datetime import datetime, timezone
    from o31 import mme
    b = _unit(0, 1, 0)
    fm = _feats(["m0.jpg", "m1.jpg"], ["shared", "own"], [1, 2 ** 40], [3, 2 ** 41], [b, b])
    fk = _feats(["k0"], ["shared"], [2 ** 60], [2 ** 61], [_unit(1, 0, 0)])
    ov = mme.overlap_pass(fm, fk)
    assert ov["removed"] == ["m0.jpg"] and ov["kept"] == ["m1.jpg"]
    _raises(lambda: mme.require_cleared(["m0.jpg"], ov), "not cleared")
    mr = _launcher("mme_run")
    saved = decode.load_student, decode.make_generate
    seen = []
    try:
        decode.load_student = lambda snap, adapter: (None, None, {"base_revision": "r", "adapter_sha256": None,
                                                                   "base_dtype": "bfloat16"})
        decode.make_generate = lambda m, p, q, max_new_tokens=160: seen.append((q, max_new_tokens)) or (
            lambda ims: [([5], "Yes, it is.", False)])
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            from PIL import Image
            Image.new("RGB", (8, 8), (9, 9, 9)).save(d / "m1.jpg")
            h = hashlib.sha256((d / "m1.jpg").read_bytes()).hexdigest()
            (d / "items.jsonl").write_text("".join(json.dumps({"id": f"q{k}", "image": "m1.jpg", "sha256": h,
                                                               "subtask": "color", "question": f"Invented {k}?",
                                                               "answer": "Yes"}) + "\n" for k in range(2)))
            (d / "ov.json").write_text(json.dumps(ov))
            k1, k1s = _k1_file(d, False)
            lj = d / "g3launch.json"
            lj.write_text(json.dumps({"t0": datetime(2026, 11, 30, 6, tzinfo=timezone.utc).timestamp(), "job": "G3"}))
            pin = _mme_pin(d)
            argv = ["--system", "S0", "--root", str(d / "j"), "--k1", str(k1), "--k1-sha", k1s, "--g3-launch", str(lj),
                    "--pin", str(pin), "--items", str(d / "items.jsonl"), "--overlap", str(d / "ov.json"),
                    "--snapshot", str(d), "--images", str(d), "--out", str(d / "mme_s0")]
            assert mr.main(argv) == 0
            r = json.loads((d / "mme_s0.run.json").read_text())
            assert r["n_items"] == 2 and r["pin"]["before_g3_t0"] is True and r["max_new_tokens"] == 10
            assert seen == [("Invented 0?", 10), ("Invented 1?", 10)]
            assert json.loads((d / "j" / "launch.json").read_text())["cap_h"] == 2.0
            _raises(lambda: mr.main(argv), "run.json exists")
            for p, needle in ((_mme_pin(d, allow=False), "terms do not allow"),):
                _raises(lambda: mr.main(argv[:-1] + [str(d / "x")]), needle)
            (d / "pin.json").write_text(json.dumps({"repository": "r"}))
            _raises(lambda: mr.main(argv[:-1] + [str(d / "x")]), "no complete MME pin record")
            _mme_pin(d, utc="2099-01-01T00:00:00Z")
            _raises(lambda: mr.main(argv[:-1] + [str(d / "x")]), "not earlier than the first MME output")
            fresh = list(argv)
            fresh[fresh.index("--root") + 1], fresh[-1] = str(d / "j2"), str(d / "x2")
            _raises(lambda: mr.main(fresh), "not earlier than the first MME output")
            assert not (d / "j2" / "launch.json").exists()  # a refused launch starts no cap clock
            _mme_pin(d)
            (d / "items2.jsonl").write_text((d / "items.jsonl").read_text() + "\n")
            a2 = list(argv)
            a2[a2.index("--items") + 1], a2[-1] = str(d / "items2.jsonl"), str(d / "y")
            _raises(lambda: mr.main(a2), "not one of the pin record's files")
            drop = d / "rec.json"
            drop.write_text(json.dumps({"decisions": {"M3": "drop"}, "recorded_utc": "2026-11-29T01:00:00Z",
                                        "given_by": {"M3": {"by": "agent", "ref": "LOG-1"}}}))
            _raises(lambda: mr.main(argv[:-1] + [str(d / "z"), "--modules", str(drop)]), "M3 is dropped")
            (d / "ad").mkdir()
            (d / "ad" / "adapter_model.safetensors").write_bytes(b"invented adapter")
            (d / "tr.json").write_text(json.dumps({"arm": "S2", "rc": 0, "global_step_equals_n_steps": True,
                                                   "adapter_sha256": "0" * 64}))
            s2 = ["--system", "S2"] + argv[2:-1] + [str(d / "mme_s2"), "--adapter", str(d / "ad"), "--train-record",
                                                    str(d / "tr.json")]
            _raises(lambda: mr.main(s2), "not the one G3 trained for S2")
            (d / "tr.json").write_text(json.dumps({"arm": "S1", "rc": 0, "global_step_equals_n_steps": True,
                                                   "adapter_sha256": hashlib.sha256(b"invented adapter").hexdigest()}))
            _raises(lambda: mr.main(s2), "not the one G3 trained for S2")
            (d / "tr.json").write_text(json.dumps({"arm": "S2", "rc": 0, "global_step_equals_n_steps": True,
                                                   "adapter_sha256": hashlib.sha256(b"invented adapter").hexdigest()}))
            assert mr.main(s2) == 0
            (d / "ov.json").write_text(json.dumps({**ov, "kept": []}))
            _raises(lambda: mr.main(argv[:-1] + [str(d / "w")]), "not cleared")
    finally:
        decode.load_student, decode.make_generate = saved


def test_count_claims_rules():
    from o31 import counts
    for n, w in enumerate(counts.NUMERALS, start=2):
        assert counts.claims(f"{w.capitalize()} con chó tím ngủ.") == [{"cls": "dog", "n": n}], w
    assert counts.claims("Một con mèo bạc và 12 quả bóng.") == [{"cls": "sports ball", "n": 12}]  # "một" excluded
    assert counts.claims("2 chó và 99 mèo lơ lửng.") == [{"cls": "dog", "n": 2}, {"cls": "cat", "n": 99}]
    assert counts.claims("02 con mèo, 100 con chó, 1 cái ghế.") == []
    assert counts.claims("Bốn người đứng; hai cái chiếc xe đạp.") == [{"cls": "person", "n": 4}]  # two classifiers: no
    assert counts.claims("Hai con chó, hai chó vàng và 3 cái ghế bay.") == [
        {"cls": "dog", "n": 2}, {"cls": "dog", "n": 2}, {"cls": "chair", "n": 3}]  # every mention span
    assert counts.claims("Ba toà tivi và ba tòa tivi.") == [{"cls": "tv", "n": 3}, {"cls": "tv", "n": 3}]
    inst = {"a": [{"cls": "dog", "iscrowd": 0}, {"cls": "dog", "iscrowd": 0}, {"cls": "chair", "iscrowd": 0}],
            "b": [{"cls": "cat", "iscrowd": 1}, {"cls": "cat", "iscrowd": 0}]}
    got = counts.score({"a": "Hai con chó và ba cái ghế bay.", "b": "Hai con mèo bạc.", "c": "Ba con chó."}, inst)
    assert got == {"claims": 4, "scorable": 3, "unscorable": 1, "wrong": 2, "error_rate": 2 / 3,
                   "wrong_per_caption": 2 / 3, "n_captions": 3}
    two = {"d": [{"cls": "dog", "iscrowd": 0}, {"cls": "dog", "iscrowd": 0}, {"cls": "cat", "iscrowd": 0}]}
    assert counts.score({"d": "Hai con chó tím."}, two)["wrong"] == 0  # the class's own instances only


def _hd(img, anns):
    return {"image": f"COCO_val2014_{img:012d}.jpg", "annotations": [{"label": lab, "text": t} for lab, t in anns]}


def test_rewarded_error_rate():
    from o31 import rewarded
    recs = [_hd(101, [("ACCURATE", "Purple dog juggling."), ("INACCURATE", "A dog beside a zebra kite."),
                      ("INACCURATE", "Dog wearing velvet."), ("ANALYSIS", "Dog maybe dreaming."),
                      ("INACCURATE", "Velvet humming quietly.")]),
            _hd(102, [("INACCURATE", "Lonely cat humming.")]), _hd(103, [("INACCURATE", "Cat orbiting.")])]
    got = rewarded_error = rewarded.rewarded_error(recs, {101, 102}, {101: {"dog"}, 102: {"cat"}, 103: {"cat"}})
    r = got["rows"]
    assert r["all"] == {"clean": 3, "inaccurate": 2, "rate": 2 / 3}  # zebra absent: not clean; ANALYSIS and 103 out
    assert r["attribute"]["clean"] == 1 and r["relation"] == {"clean": 1, "inaccurate": 1, "rate": 1.0}
    assert got["n_segments_op"] == 5 and got["excluded_labels"] == {"ANALYSIS": 1} and rewarded_error is got




def test_count_claims_cd11_one_numeral_one_claim():
    """CD-11: a numeral attaches to the first matched span after it (directly, or after one classifier), and to no other;
    "hai," and "02" are not numerals."""
    from o31 import counts
    assert counts.claims("hai người đàn ông đứng.") == [{"cls": "person", "n": 2}]
    assert counts.claims("Hai, con chó.") == [] and counts.claims("02 con chó.") == []
    orig = counts.spans
    try:  # two spans that both follow one numeral: only the first takes it
        s1 = " hai người đàn ông "
        counts.spans = lambda c: (s1, [(s1.index("người"), "person"), (s1.index("đàn"), "person")])
        assert counts.claims("x") == [{"cls": "person", "n": 2}]
        s2 = " hai con chó và ba con mèo "
        counts.spans = lambda c: (s2, [(s2.index("chó"), "dog"), (s2.index("mèo"), "cat")])
        assert counts.claims("x") == [{"cls": "dog", "n": 2}, {"cls": "cat", "n": 3}]
    finally:
        counts.spans = orig


def test_o1_h_ref_rules():
    from o31 import curve
    assert curve.J == tuple(range(1, 13)) + ("full",)
    R = np.array([10.0, 20.0, 30.0] + [30.0] * 10)
    h = np.array([0.1, 0.2, 0.3] + [0.3] * 10)
    ref, seg, lo, hi = curve.h_ref(R, h, np.asarray(25.0))
    assert abs(float(ref) - 0.25) < 1e-12 and int(seg) == 1  # linear: exact
    R2 = np.array([10.0, 20.0, 20.0] + [20.0] * 10)
    h2 = np.array([0.1, 0.5, 0.3] + [0.3] * 10)
    ref, seg, _l, _h = curve.h_ref(R2, h2, np.asarray(20.0))
    assert abs(float(ref) - 0.3) < 1e-12  # flat segment (R_u = R_v) gives min(h_u, h_v) = 0.3, below 0.5 of segment 0
    R4 = np.array([20.0, 20.0] + [30.0] * 11)
    h4 = np.array([0.3, 0.5] + [0.9] * 11)
    ref, seg, _l, _h = curve.h_ref(R4, h4, np.asarray(20.0))
    assert abs(float(ref) - 0.3) < 1e-12 and int(seg) == 0  # only the flat first segment gives h_u = 0.3
    R3 = np.array([10.0, 30.0, 10.0, 30.0] + [30.0] * 9)
    h3 = np.array([0.0, 1.0, 0.0, 0.2] + [0.2] * 9)
    ref, seg, _l, _h = curve.h_ref(R3, h3, np.asarray(20.0))
    assert abs(float(ref) - 0.1) < 1e-12 and int(seg) == 2  # the smaller of two bracketing values; first attaining
    for rx, side in ((5.0, 2), (35.0, 3)):
        ref, seg, below, above = curve.h_ref(R, h, np.asarray(rx))
        assert np.isnan(ref) and int(seg) == -1 and (bool(below), bool(above))[side - 2]


def _o1_curve(tp_rows, fp_rows, g):
    return {"tp": np.asarray(tp_rows, float), "fp": np.asarray(fp_rows, float), "g": np.asarray(g, float), "n_over_12": 0}


def test_o1_rows_interval_and_out_of_range():
    from o31 import curve
    n = 40
    rng = np.random.default_rng(3)
    g = rng.integers(2, 5, n).astype(float)
    tp = np.stack([np.minimum(g, k * np.ones(n)) for k in range(1, 14)], axis=1) * 0.5
    fp = np.stack([k * 0.1 * np.ones(n) for k in range(1, 14)], axis=1)
    c = _o1_curve(tp, fp, g)
    stu = {"tp": tp[:, 1] * 1.0 + 0.1, "fp": np.zeros(n)}
    r = curve.o1_row(c, stu, b=300, seed=2)
    assert r["label"] == "in range" and r["delta_h"] < 0 and r["ci95"][0] <= r["delta_h"] <= r["ci95"][1]
    assert len(r["curve"]) == 13 and r["curve"][-1]["j"] == "full"
    R = 100 * tp.sum(0) / g.sum()
    ref, seg, _a, _b = curve.h_ref(R, fp.sum(0) / n, np.asarray(100 * stu["tp"].sum() / g.sum()))
    assert abs(r["h_ref"] - float(ref)) < 1e-12 and r["segment"] == [curve.J[int(seg)], curve.J[int(seg) + 1]]
    lo = curve.o1_row(c, {"tp": np.zeros(n), "fp": np.zeros(n)}, b=50)
    assert lo["label"] == "out of range, below" and "delta_h" not in lo
    hi = curve.o1_row(c, {"tp": g.copy(), "fp": np.zeros(n)}, b=50)
    assert hi["label"] == "out of range, above"
    # a replicate that loses the bracket is undefined: a curve bracketing R_X on the full sample only
    g2 = np.array([1.0, 1.0])
    tp2 = np.array([[0.0] * 12 + [1.0], [1.0] * 13])
    c2 = _o1_curve(tp2, np.zeros((2, 13)), g2)
    r2 = curve.o1_row(c2, {"tp": np.array([1.0, 0.0]), "fp": np.array([0.0, 0.0])}, b=200, seed=1)
    assert r2["label"] == "in range" and 0 < r2["undefined"] < 200


def test_o1_columns_full_and_systems():
    from o31 import curve
    ids = ["a", "b"]
    s0 = {"a": "Con chó. Cái ghế. Con mèo.", "b": "Con chó."}
    gold = {"a": {"dog", "cat"}, "b": {"dog"}}
    c = curve.columns(s0, gold, ids)
    assert c["tp"][0].tolist() == [1, 1] + [2] * 11 and c["fp"][0].tolist() == [0, 1] + [1] * 11
    assert c["n_over_12"] == 0 and (c["tp"][:, 11] == c["tp"][:, 12]).all()  # 'full' equals j = 12
    stu = curve.student_cols([{"a": "Con chó.", "b": "Con mèo."}, {"a": "Con chó và con mèo.", "b": "Con chó."},
                              {"a": "Bầu trời.", "b": "Con chó."}], gold, ids)
    assert stu["tp"].tolist() == [1.0, 2 / 3] and stu["fp"].tolist() == [0.0, 1 / 3]  # the seed mean
    curve.allowed("S2", None)
    _raises(lambda: curve.allowed("S-len", None), "not an O1 student")
    _raises(lambda: curve.allowed("OP_25", None), "need ops5.json")
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "ops5.json"
        p.write_text(json.dumps({"result": "NOT_IDENTIFIED"}))
        Path(str(p) + ".sha256").write_text(hashlib.sha256(p.read_bytes()).hexdigest() + "  ops5.json\n")
        _raises(lambda: curve.allowed("OP_75", p), "does not say IDENTIFIED")
        p.write_text(json.dumps({"result": "IDENTIFIED"}))
        _raises(lambda: curve.allowed("OP_75", p), "does not say IDENTIFIED")  # the sidecar no longer matches
        Path(str(p) + ".sha256").write_text(hashlib.sha256(p.read_bytes()).hexdigest() + "  ops5.json\n")
        curve.allowed("OP_75", p)


def test_t1rows_o1_launcher():
    t1 = _launcher("t1rows")
    from o31 import g3read
    uit = str(REPO / "data/lb/sets/uitviic_test.tsv")
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        items, paths = _uit_decodes(d, {"S0": lambda k: "Một người. Một quả bóng. Một cái ghế. Một con chó.",
                                        "S2": lambda k: "Một người và quả bóng.", "A-1": lambda k: "Bầu trời."})
        argv = ["o1", "--items", uit, "--instance-gold", str(REPO / g3read.UIT_GOLD[0]), "--s0", str(paths["S0"]),
                "--student", f"S2={paths['S2']}", f"A-1={paths['A-1']}", "--out", str(d / "o1.json")]
        with contextlib.redirect_stdout(io.StringIO()):
            assert t1.main(argv) == 0
        r = json.loads((d / "o1.json").read_text())
        assert set(r["rows"]) == {"S2", "A-1"} and len(r["rows"]["S2"]["curve"]) == 13
        cur = r["rows"]["S2"]["curve"]
        assert cur[0]["classes_per_caption"] == 1.0 and cur[-1]["classes_per_caption"] == 4.0  # person; 4 classes
        with contextlib.redirect_stdout(io.StringIO()):
            assert t1.main(argv[:-2] + ["--not-run", "S1=K3 stop before the decode", "--out", str(d / "o3.json")]) == 0
        assert json.loads((d / "o3.json").read_text())["rows"]["S1"] == {"label": "NOT RUN", "cause": "K3 stop before the decode"}
        _raises(lambda: t1.main(argv[:-2] + ["--not-run", "S2=x", "--out", str(d / "o4.json")]), "NOT RUN row needs")
        _raises(lambda: t1.main(argv[:-2] + ["--not-run", "S1=", "--out", str(d / "o4.json")]), "NOT RUN row needs")
        assert "Một" not in (d / "o1.json").read_text()
        _raises(lambda: t1.main(argv[:-3] + [f"OP_25={paths['S2']}", "--out", str(d / "o2.json")]), "need ops5.json")


def test_en_ordered_extractor():
    from o31 import enorder
    repo()
    import score_coco_probe as sc
    caps = ["Hot dog beside dog, two cats atop dining table, purple fog.", "Zebras juggle airplane bits then bicycle wheels.",
            "Cellphone hums, laptop sighs, people queue below traffic light glow.", "Nothing here."]
    for c in caps:
        assert set(enorder.en_ordered(c)) == sc.en_classes(c, sc.load_synonyms())
    assert enorder.en_ordered(caps[0]) == ["hot dog", "dog", "cat", "dining table"]
    assert enorder.en_ordered(caps[1]) == ["zebra", "airplane", "bicycle"]
    assert enorder.en_ordered(caps[2]) == ["cell phone", "laptop", "person", "traffic light"]
    assert enorder.en_ordered("Lonely hot dog wearing velvet.") == ["hot dog"]  # the phrase is consumed: no "dog"


def _src_folder(d, files):
    from o31 import sources
    d = Path(d)
    d.mkdir(parents=True, exist_ok=True)
    for name, text in files.items():
        (d / name).write_text(text, encoding="utf-8")
    (d / sources.MANIFEST).write_text("".join(f"{hashlib.sha256((d / n).read_bytes()).hexdigest()}  {n}\n" for n in files))
    return d


def test_sources_saved_values_and_governing_rule():
    from o31 import sources
    with tempfile.TemporaryDirectory() as d:
        f = _src_folder(d, {"args.py": "a = 1\nparser.add_argument('--alpha', default=0.6)\n", "paper.txt": "alpha 0.5\n"})
        w = sources.value_at(f, "args.py", 2, "default=0.6")
        assert w["line"] == 2 and w["file_sha256"] == hashlib.sha256((f / "args.py").read_bytes()).hexdigest()
        _raises(lambda: sources.value_at(f, "args.py", 1, "default=0.6"), "does not contain")
        _raises(lambda: sources.value_at(f, "other.py", 1, "x"), "not a saved file")
        rv, pv = [{"value": 0.6, "default": True, "where": w}], [{"value": 0.5, "where": {}}]
        assert sources.governing("alpha", rv, pv)["value"] == 0.6 and sources.governing("alpha", rv, pv)["source"] == "repository"
        assert sources.governing("alpha", [], pv) == {"setting": "alpha", "status": "SET", "value": 0.5, "source": "paper",
                                                       "where": [{}]}
        assert sources.governing("alpha", [], [])["status"] == "NOT RUN"
        two = [{"value": 20, "where": {}}, {"value": 10, "where": {}}]
        assert sources.governing("top_k", two, pv)["status"] == "NOT RUN"  # several values, none marked: NOT RUN
        assert sources.governing("top_k", [two[0], {**two[1], "default": True}], [])["value"] == 10
        (f / "args.py").write_text("changed\n")
        _raises(lambda: sources.check_manifest(f), "differs from its saved sha256")


def _ps3_inputs():
    from o31 import sentinel_overlap
    a, b = _unit(1, 0, 0), _unit(0, 1, 0)
    ev = {s: _feats([f"{s}{k}" for k in range(3)], [f"{s}h{k}" for k in range(3)], [1, 2 ** 40, 2 ** 50],
                    [3, 2 ** 41, 2 ** 51], [b, b, b]) for s in sentinel_overlap.EVAL_SETS}
    ev["ktvic_test"]["sha"][1] = "shared"  # byte twin of a training image
    ev["sentinel"] = _feats(["t0", "t1"], ["shared", "zz"], [2 ** 60, 2 ** 61], [2 ** 62, 2 ** 63], [a, a])
    meta = [{"image_id": 1, "coco_id": 9001}, {"image_id": 2, "coco_id": None}]
    ids = {"uit_test": {"uit_test0": 9001, "uit_test1": 5}, "karpathy_test": {"karpathy_test2": 7}}
    return meta, ids, ev


def test_ps3_overlap_pass_and_refusals():
    from o31 import sentinel_overlap
    meta, ids, ev = _ps3_inputs()
    r = sentinel_overlap.ps3(meta, ids, ev)
    assert r["uit_test"] == {"status": "DONE", "missing": [], "hits_coco_id": ["uit_test0"], "hits_w25": [],
                             "removed": ["uit_test0"]}
    assert r["ktvic_test"]["hits_w25"] == ["ktvic_test1"] and r["ktvic_test"]["status"] == "DONE"
    assert r["karpathy_test"]["removed"] == []
    part = sentinel_overlap.ps3(None, ids, {k: v for k, v in ev.items() if k != "karpathy_test"})
    assert part["uit_test"]["status"] == "NOT RUN" and part["uit_test"]["missing"] == ["(i) coco_id"]
    assert part["karpathy_test"]["missing"] == ["(i) coco_id", "(ii) exact sha and W25"]
    assert part["ktvic_test"]["status"] == "DONE"
    _raises(lambda: sentinel_overlap.require(part, "uit_test", ["uit_test1"]), "NOT RUN")
    _raises(lambda: sentinel_overlap.require(r, "uit_test", ["uit_test0", "uit_test1"]), "PS-3 hits")
    assert sentinel_overlap.require(r, "uit_test", ["uit_test1"])["n_removed"] == 1


def test_csen_pins_ps2_and_plan():
    from o31 import sentinel_overlap
    import argparse
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        ad = d / "adapter"
        ad.mkdir()
        (ad / "adapter_config.json").write_text(json.dumps({"base_model_name_or_path": "Qwen/Qwen2.5-VL-7B-Instruct"}))
        (ad / "adapter_model.safetensors").write_bytes(b"invented weights")
        pins = {"repo": sentinel_overlap.SEN_REPO, "revision": "a" * 40,
                "files": {n: hashlib.sha256((ad / n).read_bytes()).hexdigest() for n in sentinel_overlap.ADAPTER_FILES}}
        (d / "pins.json").write_text(json.dumps(pins))
        assert sentinel_overlap.check_pins(ad, pins)["revision"] == "a" * 40
        _raises(lambda: sentinel_overlap.check_pins(ad, {**pins, "revision": "main"}), "40-hex")
        _raises(lambda: sentinel_overlap.check_pins(ad, {**pins, "files": {"adapter_config.json": "0"}}), "must list")
        (ad / "adapter_model.safetensors").write_bytes(b"other weights")
        _raises(lambda: sentinel_overlap.check_pins(ad, pins), "differs from its pin")
        (ad / "adapter_model.safetensors").write_bytes(b"invented weights")
        src = _src_folder(d / "src", {"card.md": "pairs come from image_data.jsonl\n"})
        ps2 = {"adapter": sentinel_overlap.SEN_REPO, "evidence": "authors' statement", "file": "card.md",
               "sha256": hashlib.sha256((src / "card.md").read_bytes()).hexdigest()}
        (d / "ps2.json").write_text(json.dumps(ps2))
        _raises(lambda: sentinel_overlap.check_ps2({**ps2, "evidence": "a guess"}, src), "evidence kind")
        _raises(lambda: sentinel_overlap.check_ps2({**ps2, "sha256": "0"}, src), "not a saved file")
        meta, ids, ev = _ps3_inputs()
        (d / "ps3.json").write_text(json.dumps(sentinel_overlap.ps3(meta, ids, ev)))
        (d / "items.tsv").write_text("uit_test1\tx.png\th1\n")
        import importlib.util
        spec = importlib.util.spec_from_file_location("csen_under_test", HERE / "csen.py")
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        ns = argparse.Namespace(adapter=ad, pins=d / "pins.json", ps2=d / "ps2.json", ps2_sources=src, ps3=d / "ps3.json",
                                set="uit_test", items=d / "items.tsv", batch=1, parity_record=None, lang="en")
        p = m.plan(ns)
        assert p["prompt"] == decode.PROMPTS["en"] and p["req"]["n_items"] == 1
        (d / "items.tsv").write_text("uit_test0\tx.png\th0\nuit_test1\tx.png\th1\n")
        _raises(lambda: m.plan(ns), "PS-3 hits")
        (d / "items.tsv").write_text("uit_test1\tx.png\th1\n")
        _raises(lambda: m.plan(argparse.Namespace(**{**vars(ns), "batch": 8})), "Q13 parity")
        (ad / "adapter_config.json").write_text(json.dumps({"base_model_name_or_path": "other"}))
        pins["files"]["adapter_config.json"] = hashlib.sha256((ad / "adapter_config.json").read_bytes()).hexdigest()
        _raises(lambda: sentinel_overlap.check_pins(ad, pins), "base is not")


# ------------------------------------------------------------------ PKG4 (ERRATUM_O31_5 E-C): C18-C21, C16/C17 stubs


def test_csen_tier1_jobs_and_c34_train_ids():
    from o31 import sentinel_overlap as so
    cs = _launcher("csen")
    assert cs.job_of("uit_test", "vi") == "C-SEN-vi-t1" == cs.job_of("ktvic_test", "vi")
    assert cs.job_of("uit_test", "en") == "EN-t1"
    _raises(lambda: cs.job_of("karpathy_test", "en"), "T2 period")
    _raises(lambda: cs.job_of("ktvic_test", "en"), "T2 period")
    assert so.PAIRS_FILE[1].startswith("5aec9639") and so.IMAGE_DATA[1].startswith("ec4d4d70")
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        pairs = [{"question": "q", "images": ["vg/1.jpg"]}, {"question": "q", "images": ["vg/2.jpg", "vg/1.jpg"]}]
        (d / "p.json").write_text(json.dumps(pairs))
        (d / "i.jsonl").write_text("".join(json.dumps({"image_id": k, "image_path": f"vg/{k}.jpg", "question": "q"}) + "\n"
                                           for k in (1, 2, 3)))
        _raises(lambda: so.sentinel_train_ids(d / "p.json", d / "i.jsonl"), "pinned LFS sha256")
        orig = so.PAIRS_FILE, so.IMAGE_DATA
        try:
            so.PAIRS_FILE = ("p", hashlib.sha256((d / "p.json").read_bytes()).hexdigest())
            so.IMAGE_DATA = ("i", hashlib.sha256((d / "i.jsonl").read_bytes()).hexdigest())
            r = so.sentinel_train_ids(d / "p.json", d / "i.jsonl")
            assert r["field"] == "images" and r["ids"] == [1, 2] and r["n_pairs"] == 2  # ids from the pairs only
            other = [{"question": "q", "img": "vg/3.jpg", "note": "x"}]
            (d / "p.json").write_text(json.dumps(other))
            so.PAIRS_FILE = ("p", hashlib.sha256((d / "p.json").read_bytes()).hexdigest())
            assert so.sentinel_train_ids(d / "p.json", d / "i.jsonl")["field"] == "img"
            (d / "p.json").write_text(json.dumps([{"images": ["vg/9.jpg"]}]))
            so.PAIRS_FILE = ("p", hashlib.sha256((d / "p.json").read_bytes()).hexdigest())
            _raises(lambda: so.sentinel_train_ids(d / "p.json", d / "i.jsonl"), "not identified")
            (d / "p.json").write_text(json.dumps([{"a": "vg/1.jpg", "b": "vg/2.jpg"}]))
            so.PAIRS_FILE = ("p", hashlib.sha256((d / "p.json").read_bytes()).hexdigest())
            _raises(lambda: so.sentinel_train_ids(d / "p.json", d / "i.jsonl"), "no single image field")
        finally:
            so.PAIRS_FILE, so.IMAGE_DATA = orig


def test_g3read_stats_default_is_the_registered_matrix():
    """R10: the default matrix is B 10,000 at seed 20261127, on a set large enough that seeds differ."""
    from o31 import g3read
    rng = np.random.default_rng(11)
    n = 60
    g = rng.integers(1, 5, n)
    c = {f"g_{s}": g for s in ("S0", "S1", "S2")}
    for s, p in (("S0", 0.7), ("S1", 0.5), ("S2", 0.6)):
        c[f"tp_{s}"] = rng.binomial(g, p)
        c[f"fp_{s}"] = rng.integers(0, 3, n)
    c.update(cmp_x=rng.integers(0, 2, n), cmp_y=rng.integers(0, 2, n), cmp_k=np.ones(n, int))
    d = g3read.stats(c)
    assert d == g3read.stats(c, b=10_000, seed=20261127) and d != g3read.stats(c, b=10_000, seed=0)


def test_csen_main_gate_clock_and_record():
    """CS1/CS2: csen.main runs a tier-1 job only after the G-5 gate, under its own clock, and writes its record once."""
    from o31 import sentinel_overlap
    cs = _launcher("csen")
    saved = decode.load_student, decode.make_generate
    try:
        decode.load_student = lambda snap, adapter: (None, None, {"base_revision": "r", "adapter_sha256": "x",
                                                                   "base_dtype": "bfloat16"})
        decode.make_generate = lambda m, p, prompt: (lambda ims: [([5, 3], "invented caption", False) for _ in ims])
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            ad = d / "adapter"
            ad.mkdir()
            (ad / "adapter_config.json").write_text(json.dumps({"base_model_name_or_path": sentinel_overlap.BASE}))
            (ad / "adapter_model.safetensors").write_bytes(b"invented weights")
            (d / "pins.json").write_text(json.dumps({"repo": sentinel_overlap.SEN_REPO, "revision": "a" * 40, "files": {
                n: hashlib.sha256((ad / n).read_bytes()).hexdigest() for n in sentinel_overlap.ADAPTER_FILES}}))
            src = _src_folder(d / "src", {"card.md": "pairs come from image_data.jsonl\n"})
            (d / "ps2.json").write_text(json.dumps({"adapter": sentinel_overlap.SEN_REPO, "evidence": "authors' statement",
                                                    "file": "card.md",
                                                    "sha256": hashlib.sha256((src / "card.md").read_bytes()).hexdigest()}))
            tsv = _g3_decode_fixture(d, 3)
            ids = [ln.split("\t")[0] for ln in tsv.read_text().splitlines() if ln.strip()]
            (d / "ps3.json").write_text(json.dumps({"uit_test": {"status": "DONE", "removed": []}}))
            k1, k1s = _k1_file(d, False)
            argv = ["--set", "uit_test", "--lang", "vi", "--root", str(d / "j"), "--k1", str(k1), "--k1-sha", k1s,
                    "--adapter", str(ad), "--pins", str(d / "pins.json"), "--ps2", str(d / "ps2.json"), "--ps2-sources",
                    str(src), "--ps3", str(d / "ps3.json"), "--snapshot", str(d), "--items", str(tsv), "--images",
                    str(d / "img"), "--batch", "1", "--out", str(d / "sen")]
            _raises(lambda: cs.main(argv), "pinned uit_test list")
            cs.LISTS = {**cs.LISTS, "uit_test": hashlib.sha256(tsv.read_bytes()).hexdigest()}
            with contextlib.redirect_stdout(io.StringIO()):
                assert cs.main(argv) == 0
            r = json.loads((d / "sen.run.json").read_text())
            assert r["job"] == "C-SEN-vi-t1" and r["n"] == len(ids) and r["system"] == "C-SEN"
            assert json.loads((d / "j" / "launch.json").read_text())["cap_h"] == 1.0
            _raises(lambda: cs.main(argv), "run.json exists")
            (d / "f").mkdir()
            k1f, k1fs = _k1_file(d / "f", True)
            a2 = list(argv)
            a2[a2.index("--k1") + 1], a2[a2.index("--k1-sha") + 1], a2[-1] = str(k1f), k1fs, str(d / "sen2")
            _raises(lambda: cs.main(a2), "no added GPU job")
            a3 = list(argv)
            a3[a3.index("--set") + 1], a3[-1] = "karpathy_test", str(d / "sen3")
            _raises(lambda: cs.main(a3), "T2 period")
    finally:
        decode.load_student, decode.make_generate = saved


def test_power_rho_interval_and_p_h1_by_hand():
    """PO6, PO7, PO10: rho's replicates with a non-positive gap are left out of the interval and of SE_231;
    P(H1) = Phi((rho - 0.50) / SE_4224)."""
    from statistics import NormalDist
    from o31 import power
    reps = {"vi.gap01": np.array([1.0, 1.0, -1.0, 1.0, 0.0]), "vi.rho": np.array([0.4, 0.6, 5.0, 0.5, -3.0])}
    ra = power.rho_interval(reps)
    assert ra["undefined"] == 2 and sorted(ra["defined"].tolist()) == [0.4, 0.5, 0.6] and ra["B"] == 5
    assert ra["ci95"][1] <= 0.6
    h = power.pr1_h1({"vi.gap01": 3.0, "vi.rho": 0.55}, ra)
    se = 0.1 * (231 / 4224) ** 0.5
    assert abs(h["SE_231"] - 0.1) < 1e-12 and abs(h["SE_4224"] - se) < 1e-12
    assert abs(h["P_H1"] - NormalDist().cdf((0.55 - 0.50) / se)) < 1e-12


def test_ent1_english_s0_s2_on_uit():
    en = _launcher("ent1")
    saved = decode.load_student, decode.make_generate
    seen = []
    try:
        decode.load_student = lambda snap, adapter: (None, None, {"base_revision": "r", "adapter_sha256": None,
                                                                   "base_dtype": "bfloat16"})
        decode.make_generate = lambda m, p, prompt: seen.append(prompt) or (
            lambda ims: [([5, 3], "invented caption", False) for _ in ims])
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            tsv = _g3_decode_fixture(d, 3)
            k1, k1s = _k1_file(d, False)
            argv = ["--system", "S0", "--root", str(d / "j"), "--k1", str(k1), "--k1-sha", k1s, "--snapshot", str(d),
                    "--items", str(tsv), "--images", str(d / "img"), "--batch", "1", "--out", str(d / "en_s0")]
            _raises(lambda: en.main(argv), "UIT-ViIC test 231")
            en.UIT = hashlib.sha256(tsv.read_bytes()).hexdigest()
            with contextlib.redirect_stdout(io.StringIO()):
                assert en.main(argv) == 0
            r = json.loads((d / "en_s0.run.json").read_text())
            assert r["lang"] == "en" and r["job"] == "EN-t1" and seen[-1] == decode.PROMPTS["en"] != decode.PROMPTS["vi"]
            assert json.loads((d / "j" / "launch.json").read_text())["cap_h"] == 1.0
            (d / "ad").mkdir()
            (d / "ad" / "adapter_model.safetensors").write_bytes(b"invented adapter")
            good = {"arm": "S2", "rc": 0, "global_step_equals_n_steps": True,
                    "adapter_sha256": hashlib.sha256(b"invented adapter").hexdigest()}
            s2 = ["--system", "S2"] + argv[2:-1] + [str(d / "en_s2"), "--adapter", str(d / "ad"), "--train-record",
                                                    str(d / "tr.json")]
            for bad in ({**good, "arm": "S1"}, {**good, "adapter_sha256": "0" * 64}, {**good, "rc": 1}):
                (d / "tr.json").write_text(json.dumps(bad))
                _raises(lambda: en.main(s2), "not the one G3 trained for S2")
            (d / "tr.json").write_text(json.dumps(good))
            with contextlib.redirect_stdout(io.StringIO()):
                assert en.main(s2) == 0
            _raises(lambda: en.main(argv), "run.json exists")
            _raises(lambda: en.main(argv[:-1] + [str(d / "x"), "--adapter", str(d / "ad")]), "without an adapter")
            (d / "f").mkdir()
            k1f, k1fs = _k1_file(d / "f", True)
            a2 = list(argv)
            a2[a2.index("--k1") + 1], a2[a2.index("--k1-sha") + 1], a2[-1] = str(k1f), k1fs, str(d / "y")
            _raises(lambda: en.main(a2), "no added GPU job")
    finally:
        decode.load_student, decode.make_generate = saved


def test_report_rows_r_b_joint_draws_by_hand():
    """RR3: replicate b uses draw row b for S1 and S2 alike; a hand loop over replicates gives the same intervals."""
    from o31 import report_rows as rr
    rng = np.random.default_rng(8)
    n, b = 30, 60
    g = rng.integers(1, 4, n)
    s0 = {"tp_S0": rng.binomial(g, 0.7), "g_S0": g, "fp_S0": rng.poisson(1, n)}
    per = {j: {"tp_S1": rng.binomial(g, 0.3 + 0.1 * j), "g_S1": g, "fp_S1": rng.poisson(0.2 + 0.3 * j, n),
               "tp_S2": rng.binomial(g, 0.5 + 0.1 * j), "g_S2": g, "fp_S2": rng.poisson(0.9 - 0.3 * j, n),
               "cmp_x": rng.integers(0, 3, n), "cmp_y": rng.integers(0, 3, n), "cmp_k": np.full(n, 3)} for j in range(3)}
    dr = rng.integers(0, 3, (b, 3))
    got = rr.r_b(s0, per, b=b, seed=6, draws=dr)
    rows = [r for ch in metrics.index_chunks(n, b, 6) for r in ch]
    reps = {"vi.D": [], "H3.d": []}
    for k, idx in enumerate(rows):
        S = {c: np.asarray([np.asarray(v, float)[idx].sum()]) for c, v in s0.items()}
        for c in per[0]:
            m = np.mean([np.asarray(per[j][c], float) for j in dr[k]], axis=0)
            S[c] = np.asarray([m[idx].sum()])
        S["n"] = np.asarray([float(n)])
        st = metrics.statistics_of(S)
        for c in reps:
            reps[c].append(float(np.asarray(st[c])[0]))
    assert got["D"] == metrics.ci(np.asarray(reps["vi.D"])) and got["H3.d"] == metrics.ci(np.asarray(reps["H3.d"]))


def test_report_rows_r_d_ties_at_the_fifth_named():
    """RR6: every class tied at the fifth lowest precision is named, through lexicon_validity itself."""
    from o31 import report_rows as rr
    cap = "Một con chó, con mèo, một người, cái ghế, chiếc xe đạp, chiếc xe máy và con ngựa."
    want = {"dog": 1, "cat": 2, "person": 3, "chair": 4, "bicycle": 5, "motorcycle": 5, "horse": 5}
    assert set(extract.ordered_classes(cap)) == set(want)
    refs = {str(k): [cap] for k in range(10)}
    present = {str(k): {c for c, m in want.items() if k < m} for k in range(10)}
    r = rr.lexicon_validity(refs, present)
    assert {c: r["per_class"][c]["precision"] for c in want} == {c: m / 10 for c, m in want.items()}
    assert sorted(r["lowest5_with_ties"]) == sorted(want)


def test_controls_cmr_g_k_only_where_k_positive():
    """CT7: g_k is |G_i| only on images with k_i > 0, so CMR leaves out the k = 0 images."""
    from o31 import controls
    ids = ["1", "2"]
    gold = {"1": {"dog", "cat"}, "2": {"person", "chair", "car"}}
    x = {"1": ["dog"], "2": []}
    y = {"1": ["cat", "dog"], "2": ["chair"]}
    c = controls.cmp_columns([x], y, gold, ids)
    assert c["k"].tolist() == [1.0, 0.0] and c["g_k"].tolist() == [2.0, 0.0] and c["n_k0"] == 1


def test_cues_bare_khong_and_agreement_fault():
    """CU1: the bare syllable "không" is not a negation cue (the list starts at "không có"). CU6: spans that
    disagree with extract.mentions are a FAULT."""
    from o31 import cues
    got = cues.caption_cues("Không con chó nào ở đây.")
    assert [m["cued"] for m in got] == [False] and {m["cls"] for m in got} == {"dog"}
    orig = extract.mentions
    try:
        extract.mentions = lambda s: [{"cls": "dog", "start": 99}]
        _raises(lambda: cues.mention_spans("Con chó."), "disagree with extract.mentions")
    finally:
        extract.mentions = orig


def test_cc538_w2_k1_undefined_rho_cases():
    """ERRATUM_O31_KG KG-2 (CC-538 W2): gap <= 0 on a set meets the rho clause there; rho = 0.30 exactly does not."""
    from o31 import g3read
    k = g3read.k1
    r = k(_k1_stats(0, float("nan"), -1), _k1_stats(5, 0.29, -1))
    assert r["status"] == "FIRED" and r["rho_undefined"] == ["ktvic"] and r["rho_clause"] and not r["D_clause"]
    r = k(_k1_stats(5, 0.30, -1), _k1_stats(-2, 3.0, -1))
    assert r["status"] == "NOT FIRED" and r["fired"] is False and r["rho_undefined"] == ["uit"]
    r = k(_k1_stats(-1, 2.0, -1), _k1_stats(0, float("nan"), -1))
    assert r["status"] == "FIRED" and r["rho_undefined"] == ["ktvic", "uit"]
    r = k(_k1_stats(5, 0.30, -1), _k1_stats(5, 0.1, -1))
    assert r["status"] == "NOT FIRED" and r["rho_undefined"] == [] and not r["rho_clause"]


def _timer_spy(mod):
    """Replace mod.threading.Timer by a recorder that never fires; returns (restore, intervals)."""
    real, got = mod.threading.Timer, []

    class Spy:
        def __init__(self, interval, fn):
            got.append(interval)
            self.daemon = False

        def start(self):
            pass

        def cancel(self):
            pass
    mod.threading.Timer = Spy
    return (lambda: setattr(mod.threading, "Timer", real)), got


def test_cc535_j01_cap_timer_is_the_time_left():
    """CC-535 J01 (and jobs.py's JB8): the in-step timer fires at t0 + cap, not later."""
    from o31 import jobs
    g3 = _launcher("g3")
    restore, got = _timer_spy(g3)
    try:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "G3"
            _g3_clock(root, 19.0)  # 1 h left
            assert g3.guarded(root, "x", lambda: 7) == 7
            assert len(got) == 1 and 3590 < got[0] <= 3600, got
            jr = Path(d) / "M7"
            jr.mkdir()
            (jr / "launch.json").write_text(json.dumps({"t0": time.time() - 1.5 * 3600, "job": "M7",
                                                        "cap_h": jobs.JOBS["M7"][0]}))
            assert jobs.guarded(jr, "M7", "x", lambda: 7) == 7
            left = jobs.JOBS["M7"][0] * 3600 - 1.5 * 3600
            assert len(got) == 2 and left - 10 < got[1] <= left, got
    finally:
        restore()


def test_cc535_j15_smoke8_largest_image_by_area():
    """CC-535 J15: the widest smoke image is not the largest; smoke8 takes the largest by width x height."""
    g3 = _launcher("g3")
    saved = probe.explored, decode.load_student, decode.make_generate
    seen = []
    try:
        probe.explored = lambda *a, **k: None
        decode.load_student = lambda snap, adapter: (None, None, {"base_revision": "r", "adapter_sha256": None,
                                                                   "base_dtype": "bfloat16"})
        decode.make_generate = lambda m, p, prompt: (lambda ims: seen.append(ims) or [([5, 3], "cap", False)] * len(ims))
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            from PIL import Image
            Image.new("RGB", (60, 5), (1, 2, 3)).save(d / "wide.png")  # area 300, the widest
            Image.new("RGB", (30, 30), (4, 5, 6)).save(d / "square.png")  # area 900, the largest
            with contextlib.redirect_stdout(io.StringIO()):
                assert g3.main(["smoke8", "--snapshot", str(d), "--images", str(d), "--names", "wide.png", "square.png",
                                "--out", str(d / "o")]) == 0
            im = seen[-1][0]
            assert abs(im.width / im.height - 1.0) < 0.01, (im.width, im.height)
    finally:
        probe.explored, decode.load_student, decode.make_generate = saved


def test_cc532_same_image_reference_is_b1_row0():
    """CC-532 N1: same_image_b5_equal compares the five copies with image 0's batch-1 ids, not with each other and not
    with batch-5 row 0; both cases exit 0 (recorded only)."""
    g, orig = globals(), _fake_student_gen

    def fake(case):
        base = orig("ok")

        def gen(images):
            out = base(images)
            if len(images) == 5 and all(im is images[0] for im in images):  # the batch of five copies
                return [([11, 66, 9], c, h) for _i, c, h in out] if case == "copies" else out
            if len(images) == 5 and case == "row0":
                out[0] = ([10, 55, 9],) + out[0][1:]
            return out
        return gen
    try:
        g["_fake_student_gen"] = fake
        rc, rec, _line = _smoke_student("copies")
        assert rc == 0 and rec["same_image_b5_equal"] is False and rec["token_equal_b5"], rec
        rc, rec, _line = _smoke_student("row0")
        assert rc == 0 and rec["same_image_b5_equal"] is True and rec["token_equal_b5"] is False, rec
        assert rec["b5_first_diff"] == [1, None, None, None, None] and rec["b5_n_diff"] == 1, rec
    finally:
        g["_fake_student_gen"] = orig


def test_cc535_g3_record_gaps():
    """CC-535 (judge mutants J02, J03, J05, J08, J09, J12, J16, J17, J24) and ERRATUM_O31_8 E8-2: each arm's own
    training record; the end stamp; a failed trainer's rc; the clock's cap; equal-length id lists that differ; the
    pinned lists; process A's settings; smoke8's custody."""
    g3, b1 = _launcher("g3"), _launcher("b1cmp")
    rows = (REPO / "data/lb/sets/ktvic_test.tsv").read_bytes().splitlines(keepends=True)
    assert len(rows) == 558 and hashlib.sha256(b"".join(rows[:50])).hexdigest() == g3.PARITY50
    assert (b1.MAX_NEW, b1.MAX_VISION) == (decode.SETTINGS["max_new_tokens"], decode.SETTINGS["max_pixels"] // decode.P)
    saved = decode.load_student, decode.make_generate
    try:
        decode.load_student = decode.make_generate = None  # nothing below may load or run a model
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            root = d / "G3"
            _g3_clock(root)
            for arm, blob in (("S1", b"invented adapter one"), ("S2", b"invented adapter two")):
                (d / arm).mkdir()
                (d / arm / "adapter_model.safetensors").write_bytes(blob)
                (root / f"train_{arm}.json").write_text(json.dumps({"rc": 0, "global_step_equals_n_steps": True,
                                                                    "adapter_sha256": hashlib.sha256(blob).hexdigest()}))
            g3.trained_adapter(root, "S2", d / "S2")
            _raises(lambda: g3.trained_adapter(root, "S2", d / "S1"), "not the one G3 trained for S2")
            q13 = root / "Q13" / "parity.json"
            q13.parent.mkdir()
            q13.write_text(json.dumps({"batch": 1, "mismatches": {"S0": "image set"}}))
            tsv = _g3_decode_fixture(d / "k", 3)
            g3.TIER1 = g3.TIER1 | {hashlib.sha256(tsv.read_bytes()).hexdigest()}
            argv = ["decode", "--root", str(root), "--", "--system", "A-1", "--adapter", str(d / "S2"), "--snapshot",
                    str(d), "--items", str(tsv), "--images", str(d / "k/img"), "--parity-record", str(q13), "--lang",
                    "vi", "--batch", "1", "--out", str(d / "A1_ktvic")]
            _raises(lambda: g3.main(argv), "no complete G3 training record for A-1")
            t231 = d / "t231.tsv"
            t231.write_text("".join(f"{k}\tf{k}.png\t{k:064d}\n" for k in range(231)))
            _raises(lambda: g3.main(argv[:5] + ["S0"] + argv[8:11] + [str(t231)] + argv[12:]),
                    "pinned KTVIC test 558 or UIT-ViIC test 231")
            assert g3.main(["end", "--root", str(root)]) == 0
            end = json.loads((root / "end.json").read_text())
            assert end["stopped"] is False and end["t0"] == json.loads((root / "launch.json").read_text())["t0"]
            assert 0 <= end["wall_h"] < 0.1
            _raises(lambda: g3.main(["end", "--root", str(root)]), "end.json exists")
            r2 = d / "G3b"
            _g3_clock(r2)
            (r2 / "STOP.json").write_text("{}")
            assert g3.main(["end", "--root", str(r2)]) == 0
            assert json.loads((r2 / "end.json").read_text())["stopped"] is True
            (r2 / "launch.json").write_text(json.dumps({"t0": time.time(), "job": "G3", "cap_h": 21.0}))
            _raises(lambda: g3.clock_t0(r2), "not G3's clock")
            o = d / "b1"
            o.mkdir()
            for t, ids in (("a", [5, 6, 7]), ("b", [5, 9, 7])):
                (o / f"{t}.ids.json").write_text(json.dumps({"ids": {"x0.png": ids}, "nonempty": {"x0.png": True}}))
            with contextlib.redirect_stdout(io.StringIO()):
                assert b1.compare(o) == 2
            per = json.loads((o / "b1cmp.json").read_text())["per_image"]["x0.png"]
            assert per["ids_equal"] is False and per["first_diff"] == 1
            names = [f"x{k}.png" for k in range(5)]
            for k, n in enumerate(names):
                _png(d / n, k)
            _raises(lambda: g3.main(["smoke8", "--snapshot", str(d), "--images", str(d), "--names", *names, "--out",
                                     str(d / "s8")]), "smoke images")
    finally:
        decode.load_student, decode.make_generate = saved
    orig = train.launch
    try:
        def failing(cfg):
            _fake_launch([])(cfg)
            return 1
        train.launch = failing
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            kp, ksha, _k = _g3_stores(d)
            _g3_clock(d / "G3")
            with contextlib.redirect_stdout(io.StringIO()):
                assert g3.main(["train", "--root", str(d / "G3"), "--k0", str(kp), "--k0-sha", ksha, "--store-dir",
                                str(d / "st"), "--arm", "S1", "--out", str(d / "o")]) == 1
            assert json.loads((d / "G3" / "train_S1.json").read_text())["rc"] == 1
    finally:
        train.launch = orig


def test_cc543_a1_not_run_and_k3_arm_guard():
    """CC-543: A-1 NOT RUN after a K4 stop of G3 (ERRATUM_O31_8 E8-3), K1's rows unchanged; a K3-stopped arm is not
    decoded again by ent1.py or mme_run.py (PREREG §9 K3)."""
    from o31 import g3read, jobs
    env = {**os.environ, "O31_SRC": os.environ.get("O31_SRC", str(HERE / "src"))}
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        items, paths = _g3read_uit_fixture(d)
        base = [sys.executable, "-I", "-B", str(HERE / "g3score.py"), "score", "--set", "uit", "--items",
                str(REPO / "data/lb/sets/uitviic_test.tsv"), "--refs", str(d / "refs.json"), "--instance-gold",
                str(REPO / g3read.UIT_GOLD[0])]

        def run(systems, out, *extra):
            return subprocess.run(base + ["--preds", *[f"{s}={paths[s]}" for s in systems], "--out", str(d / out),
                                          *extra], capture_output=True, text=True, env=env)
        three = ("S0", "S1", "S2")
        r = run(three, "a")
        assert r.returncode != 0 and "give G3's STOP.json" in r.stderr, r.stderr[-500:]
        (d / "g3").mkdir()
        stop = d / "g3" / "STOP.json"
        stop.write_text(json.dumps({"rc": 2, "reason": "x"}))
        r = run(three, "b", "--g3-stop", str(stop))
        assert r.returncode != 0 and "rc 4" in r.stderr, r.stderr[-500:]
        stop.write_text(json.dumps({"rc": 4, "reason": "CAP_STOP during decode A-1: G3 cap 20.0 h from launch.json t0"}))
        other = d / "STOPX.json"
        other.write_text(stop.read_text())
        r = run(three, "c", "--g3-stop", str(other))
        assert r.returncode != 0 and "give G3's STOP.json" in r.stderr, r.stderr[-500:]
        r = run(g3read.SYSTEMS, "e", "--g3-stop", str(stop))
        assert r.returncode != 0 and "only when A-1's decode is missing" in r.stderr, r.stderr[-500:]
        r = run(three, "f", "--g3-stop", str(stop))
        assert r.returncode == 0, r.stderr[-800:]
        r = run(g3read.SYSTEMS, "g")
        assert r.returncode == 0, r.stderr[-800:]
        part = json.loads((d / "f" / "g3read_uit.json").read_text())
        full = json.loads((d / "g" / "g3read_uit.json").read_text())
        assert part["not_run"]["A-1"].startswith("NOT RUN") and part["not_run"]["reason"].startswith("CAP_STOP")
        assert part["not_run"]["g3_stop_sha256"] == hashlib.sha256(stop.read_bytes()).hexdigest()
        assert full["not_run"] is None and set(full["rows"]) == set(g3read.SYSTEMS) and set(part["rows"]) == set(three)
        assert json.dumps(part["stats"]) == json.dumps(full["stats"])
        assert json.dumps(part["rows"]) == json.dumps({s: full["rows"][s] for s in three})
        assert set(part["K3"]["per_system"]) == set(three) and set(part["inputs"]["preds_sha256"]) == set(three)
        assert set(part["instance_gold_rows"]["cues"]) == set(three) and part["refs_per_image"] == [1, 1]
        _raises(lambda: g3read.read_preds({"S0": paths["S0"], "S1": paths["S1"]}, items), "needs the decodes")
        ku = d / "ku.json"
        ku.write_text(json.dumps({**part, "K3": {"stopped": []}}))
        kk = d / "kk.json"
        kk.write_text(json.dumps({"set": "ktvic", "stats": part["stats"], "K3": {"stopped": []}, "not_run": None}))
        r = subprocess.run([sys.executable, "-I", "-B", str(HERE / "g3score.py"), "k1", "--ktvic", str(kk), "--uit",
                            str(ku), "--out", str(d / "k1.json")], capture_output=True, text=True, env=env)
        assert r.returncode == 0, r.stderr[-500:]
        kr = json.loads((d / "k1.json").read_text())
        assert kr["not_run"] == {"ktvic": None, "uit": part["not_run"]}
        p, s = _k1_file(d / "g3", False)
        assert jobs.require_k1_not_fired(p, s, "S2")["fired"] is False
        p2 = d / "k1s.json"
        p2.write_text(json.dumps({"rule": "K1", "fired": False, "status": "NOT FIRED", "K3_stopped": ["S2"]}))
        s2 = hashlib.sha256(p2.read_bytes()).hexdigest()
        assert jobs.require_k1_not_fired(p2, s2)["fired"] is False and jobs.require_k1_not_fired(p2, s2, "S1")
        _raises(lambda: jobs.require_k1_not_fired(p2, s2, "S2"), "K3 stopped S2")
        p3 = d / "k1n.json"
        p3.write_text(json.dumps({"rule": "K1", "fired": False, "status": "NOT FIRED"}))
        _raises(lambda: jobs.require_k1_not_fired(p3, hashlib.sha256(p3.read_bytes()).hexdigest(), "S2"), "no K3 list")
        en = _launcher("ent1")
        _raises(lambda: en.main(["--system", "S2", "--root", str(d / "j"), "--k1", str(p2), "--k1-sha", s2,
                                 "--snapshot", str(d), "--items", str(d), "--images", str(d), "--out", str(d / "o"),
                                 "--batch", "1"]), "K3 stopped S2")
        mr = _launcher("mme_run")
        _raises(lambda: mr.main(["--system", "S2", "--root", str(d / "j"), "--k1", str(p2), "--k1-sha", s2,
                                 "--g3-launch", str(d), "--pin", str(d), "--items", str(d), "--overlap", str(d),
                                 "--snapshot", str(d), "--images", str(d), "--out", str(d / "o")]), "K3 stopped S2")
        assert not (d / "j").exists()


def test_cc543_ktvic_union_and_job_record_gaps():
    """CC-543, survivors of the judge's mutants: the KTVIC gold is the union over all references (KG-1); a clock with
    another cap, a k1.json of another rule, end.json's stopped flag and the timer's exit code 4 are checked."""
    from o31 import g3read, jobs
    assert g3read.ktvic_gold(["một con chó", "một cái bàn"], "plain") == {"chó", "bàn"}
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        root = d / "job"
        root.mkdir()
        (root / "launch.json").write_text(json.dumps({"t0": time.time(), "job": "S0-two-t1", "cap_h": 2.0}))
        _raises(lambda: jobs.clock(root, "S0-two-t1"), "not the clock of S0-two-t1")
        p = d / "k1x.json"
        p.write_text(json.dumps({"rule": "K3", "fired": False, "status": "NOT FIRED", "K3_stopped": []}))
        _raises(lambda: jobs.require_k1_not_fired(p, hashlib.sha256(p.read_bytes()).hexdigest()), "no added GPU job")
        r2 = d / "job2"
        jobs.clock(r2, "M8")
        (r2 / "STOP.json").write_text("{}")
        assert jobs.end(r2, "M8")["stopped"] is True
        r3 = d / "job3"
        jobs.clock(r3, "M9")
        fns, codes = [], []

        class Spy:
            def __init__(self, interval, fn):
                fns.append(fn)
                self.daemon = False

            def start(self):
                pass

            def cancel(self):
                pass
        real_timer, real_exit = jobs.threading.Timer, jobs.os._exit
        try:
            jobs.threading.Timer, jobs.os._exit = Spy, codes.append
            assert jobs.guarded(r3, "M9", "x", lambda: 3) == 3
            fns[0]()
        finally:
            jobs.threading.Timer, jobs.os._exit = real_timer, real_exit
        assert codes == [4] and "CAP_STOP during x" in json.loads((r3 / "STOP.json").read_text())["reason"]


def test_zz_import_closure_pinned():
    """W2: runs last; every repo file loaded by the suite (incl. run_k0 through the real builder and person_uncap)
    is in REUSED, so repo() sha-checks it."""
    assert {"build_dpo_data", "person_uncap", "w25", "rescap.pipeline.select"} <= set(sys.modules)
    root = REPO.resolve()
    loaded = {str(Path(m.__file__).resolve().relative_to(root)) for m in list(sys.modules.values())
              if getattr(m, "__file__", None) and Path(m.__file__).resolve().is_relative_to(root)}
    assert loaded and loaded <= set(REUSED), sorted(loaded - set(REUSED))


def main() -> int:
    tests = [(k, v) for k, v in globals().items() if k.startswith("test_") and callable(v)]
    bad = 0
    for name, fn in tests:
        try:
            fn()
            print(f"ok   {name}")
        except Exception as e:  # noqa: BLE001 - report every failing test, exit non-zero
            bad += 1
            print(f"FAIL {name}: {type(e).__name__}: {e}")
            if os.environ.get("O31_FAILFAST") == "1":  # mutant runs: a kill needs one failing test
                break
    print(f"{len(tests) - bad}/{len(tests)} passed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
