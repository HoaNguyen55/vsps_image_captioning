"""TH T1-only self-tests (TH-6 tests 1, 3, 8, 9, 12 as narrowed by CC-560 ruling 3 (c), plus one test per rule the
driver implements). Synthetic records only; the run code is imported through th_driver.load_o31() (sha-checked)
and driven through its real call path (gate.merge_tables, verify.apply_states, store.uncap, store.rebuild,
store.store_sha, a8.arm_store, the tree's k0.py launcher). Run: run_th_tests.sh.

A failing check raises AssertionError; any other exception is a crash and is reported as CRASH (th_mutants.py
counts a mutant as killed only by an AssertionError).
"""
from __future__ import annotations

import atexit
import contextlib
import hashlib
import io
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402

import th  # noqa: E402
import th_driver as drv  # noqa: E402

RC = drv.load_o31()
from o31 import a8, verify  # noqa: E402  (loaded by load_o31 from the sha-checked tree)

TREE = Path(os.environ["O31_TREE"]).resolve()
VIN = "5CD-AI/Vintern-1B-v3_5"
OP = [0.7, 0.2, ["vintern"]]
S2_NAME = "p05_vintern_0.70_0.20"
LEX = RC["lexicon"]


# ------------------------------------------------------------------ synthetic records
def _prop(pid, eid, head, st, q=True):
    p = {"id": pid, "type": "entity", "subject": {"entity_id": eid}, "predicate": {"lemma_vi": "có"},
         "text_vi": f"một {head}", "verification": {"status": st}}
    if q:
        p["evidence"] = {"probes": [{"model": VIN, "question_vi": f"Trong ảnh có {head} không?"}]}
    return p


def _gendered():
    """UNCERTAIN gendered person proposition with unanimous evidence: person_uncap rewrites it to 'một người'."""
    return {"id": "PW", "type": "entity", "subject": {"entity_id": "w", "text_vi": "một người phụ nữ"},
            "predicate": {"lemma_vi": "có"}, "text_vi": "một người phụ nữ", "verification": {"status": "UNCERTAIN"},
            "evidence": {"probes": [{"model": VIN, "question_vi": "Trong ảnh có người phụ nữ không?",
                                     "polarity": "affirms", "samples": ["Có."] * 5},
                                    {"model": VIN, "question_vi": "Trong ảnh không có người phụ nữ phải không?",
                                     "polarity": "refutes", "samples": ["Không."] * 5}],
                         "visual_grounding": {"grounding_score": 0.95}, "external_knowledge": {"inference_type": "none"}}}


def _record(i, heads, gold, s1_status, gendered=True):
    ents = [{"id": f"e{j}", "category_vi": h, "number": {"value": 1},
             "gender": {"value": "khong_xac_dinh", "evidence": "not_determinable"}} for j, h in enumerate(heads)]
    props = [_prop(f"P{j}", f"e{j}", h, s1_status[h]) for j, h in enumerate(heads)]
    if gendered:
        ents.append({"id": "w", "category_vi": "phụ nữ", "number": {"value": 1}, "gender": {"value": "nu", "evidence": "visible"}})
        props.append(_gendered())
    props.append({"id": "PR", "type": "entity", "subject": {"entity_id": "e0"}, "text_vi": "một bàn",
                  "predicate": {"lemma_vi": "có"}, "verification": {"status": "REJECTED"}})  # no Q+, REJECTED (E3)
    return {"image_id": str(i), "file_name": f"{i:04d}.jpg", "selected_ids": [], "entities": ents,
            "propositions": props, "reference_captions": [f"Một {g} ở đây." for g in gold]}


RARE40 = [c for c in LEX[LEX.index("chó"):] if c not in ("chó", "mèo", "bàn", "ghế")][:40]  # no person class
EXTRA10 = [c for c in LEX[LEX.index("chó"):] if c not in RARE40 + ["chó", "mèo", "bàn", "ghế"]][:10]  # never gold


def big_world(n=240, extras=True):
    """Gold: người, chó, mèo in every record + two of 40 further classes (12 records each). Strata by the TH-0 rule
    (ties in lexicon order): người, chó freq; mèo and the first 20 of RARE40 mid (the 20th ends exactly at 0.80);
    the last 20 rare. S2 (op 0.70/0.20, Vintern): chó, mèo SUPPORTED; a rare-list class SUPPORTED iff i % 4 == 0,
    else UNCERTAIN; the person proposition UNCERTAIN until person_uncap makes it 'một người' SUPPORTED. S1 recorded:
    chó, mèo SUPPORTED, every RARE40 class UNCERTAIN. In records with i % 10 == 0 the second class has no proposition
    (gold not in the pool); 'ghế' is proposed and SUPPORTED but never gold."""
    recs, tab, design = [], {}, []
    for i in range(n):
        r1, r2 = RARE40[i % 40], RARE40[(i + 1) % 40]
        extra = EXTRA10 if extras and i % 8 == 0 else []  # 10 more SUPPORTED entities: the scaled budget (15) differs from 9
        heads = ["chó", "mèo", r1] + ([] if i % 10 == 0 else [r2]) + ["ghế"] + extra
        s1 = {h: "UNCERTAIN" if h in RARE40 else "SUPPORTED" for h in heads}
        rec = _record(i, heads, ["người", "chó", "mèo", r1, r2], s1)
        t = tab.setdefault(rec["file_name"], {})
        for h in heads:
            t[verify.qkey(f"Trong ảnh có {h} không?")] = (0.95 if i % 4 == 0 else 0.45) if h in RARE40 else 0.95
        t[verify.qkey("Trong ảnh có người phụ nữ không?")] = 0.45
        recs.append(rec)
        design.append({"gold": {"người", "chó", "mèo", r1, r2}, "pool": set(heads) | {"người"},
                       "s2_sup": {"người", "chó", "mèo", "ghế", *extra} | ({r1, r2} & set(heads) if i % 4 == 0 else set()),
                       "s1_sup": {"người", "chó", "mèo", "ghế", *extra}})
    return recs, tab, design


def expected_strata():
    rare_order = sorted(RARE40, key=LEX.index)
    return {"người": "freq", "chó": "freq", "mèo": "mid", **{c: "mid" for c in rare_order[:20]},
            **{c: "rare" for c in rare_order[20:]}}


def write_inputs(d: Path, recs, tab, fams=("vintern",), excluded=True):
    (d / "rec").mkdir()
    for r in recs:
        (d / "rec" / f"{int(r['image_id']):04d}.json").write_text(json.dumps(r, ensure_ascii=False), encoding="utf-8")
    (d / "rec" / "_report_shard0.json").write_text("{}", encoding="utf-8")
    if excluded:
        x = _record(9999, ["chó"], ["chó"], {"chó": "SUPPORTED"})
        (d / "rec" / "9999.json").write_text(json.dumps(x, ensure_ascii=False), encoding="utf-8")
        (d / "excl.txt").write_text(x["file_name"] + "\n", encoding="utf-8")
    rows = [{"image": im, "q": q, "p_yes": v} for im, t in tab.items() for q, v in t.items()]
    for f in fams:
        (d / f"{f}.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in rows), encoding="utf-8")


def handmade_k0(d: Path, recs, tab, op_star=True, decision=True) -> str:
    """k0.json with the fields TH-1 reads; S1 and OP* stores built by a8.arm_store (run_k0's arm path, written)."""
    s1 = a8.arm_store(recs, False, "S1", d / "stores")
    rstar = [verify.apply_states(r, {"vintern": tab[r["file_name"]]}, ("vintern",), OP[0], OP[1])[0] for r in recs]
    s2 = a8.arm_store(rstar, True, S2_NAME, d / "stores")
    k0 = {"s1": {"sft_sha256": s1["sft_sha256"], "store": "S1", "R": 1.0, "P": 1.0},
          "points": [], "skipped": [], "complete": True,
          "decision": None if not decision else {"P_floor": 0.0, "pass": False, "reason": "R_sup(OP*) < 47.1",
                                                 "op_star": None if not op_star else
                                                 {"op": OP, "sft_sha256": s2["sft_sha256"], "store": S2_NAME}},
          "inputs": {"n_records": len(recs), "n_excluded": 1, "exclude_sha256": drv.sha_file(d / "excl.txt"),
                     "tables": {"vintern": [drv.sha_file(d / "vintern.jsonl")]}}}
    (d / "k0.json").write_text(json.dumps(k0, ensure_ascii=False), encoding="utf-8")
    return drv.sha_file(d / "k0.json")


def t1_args(d: Path, ksha: str, out="out", fams=("vintern",)):
    a = ["t1", "--k0", str(d / "k0.json"), "--k0-sha", ksha, "--records", str(d / "rec"), "--exclude", str(d / "excl.txt")]
    for f in fams:
        a += ["--table", f"{f}={d / f'{f}.jsonl'}"]
    return a + ["--store-dir", str(d / "stores"), "--out", str(d / out)]


def run_inproc(args) -> tuple[int, str]:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = drv.main(args)
    return code, buf.getvalue()


def run_sub(args) -> tuple[int, str, str]:
    r = subprocess.run([sys.executable, "-I", "-B", str(HERE / "th_driver.py"), *args], capture_output=True, text=True,
                       env=os.environ.copy())
    if "Traceback" in r.stderr:
        raise RuntimeError("driver crashed: " + r.stderr[-800:])
    return r.returncode, r.stdout, r.stderr


def tree_snapshot(*dirs) -> dict:
    return {str(p): drv.sha_file(p) for d in dirs for p in sorted(Path(d).rglob("*")) if p.is_file()}


_BIG: dict = {}


def big():
    """Build the big world once per process; run the driver once on it."""
    if not _BIG:
        d = Path(tempfile.mkdtemp(prefix="th_big_"))
        atexit.register(shutil.rmtree, d, True)
        recs, tab, design = big_world()
        write_inputs(d, recs, tab)
        ksha = handmade_k0(d, recs, tab)
        before = tree_snapshot(d / "rec", d / "stores", d / "k0.json")
        code, out = run_inproc(t1_args(d, ksha))
        f = d / "out" / "th_t1.json"
        res = json.loads(f.read_text(encoding="utf-8")) if f.is_file() else None
        _BIG.update(d=d, recs=recs, tab=tab, design=design, ksha=ksha, code=code, out=out, res=res, before=before)
    return _BIG


# ------------------------------------------------------------------ test 3: strata
def test_03_strata_edges_straddle_and_tie():
    lex = ["a", "b", "c", "d", "e", "f", "g"]
    # total 20: a 6 (0.30) b 4 (0.50 edge -> freq) c 4 (0.70 mid) d 2 (0.80 edge -> mid) e 2 (0.90 rare) f 2 (1.0 rare)
    n = {"f": 2, "e": 2, "d": 2, "c": 4, "b": 4, "a": 6, "g": 0}
    s = th.strata({k: np.int64(v) for k, v in n.items()}, lex)
    assert s == {"a": "freq", "b": "freq", "c": "mid", "d": "mid", "e": "rare", "f": "rare"}, s
    # straddle: cumulative interval (0.40, 0.60] spans 0.50 -> the lower-frequency stratum (mid)
    s = th.strata({"a": 4, "b": 2, "c": 4}, ["a", "b", "c"])  # order a(0.4) c(0.8) b(1.0)
    assert s == {"a": "freq", "c": "mid", "b": "rare"}, s
    s = th.strata({"a": 2, "b": 3, "c": 5}, ["a", "b", "c"])  # c 0.5 freq, b (0.5, 0.8] mid, a rare
    assert s == {"c": "freq", "b": "mid", "a": "rare"}, s
    # tie: equal n_c ordered by lexicon order, not by name or insertion order
    s = th.strata({"a": 52, "b": 48}, ["a", "b"])  # F = 0.52 is above the 0.50 edge
    assert s == {"a": "mid", "b": "rare"}, s
    s = th.strata({"a": 78, "b": 22}, ["a", "b"])  # F = 0.78 is below the 0.80 edge
    assert s == {"a": "mid", "b": "rare"}, s
    # ties exactly at both edges (CC-561): total 10, a 0.4, c 0.8 (edge -> mid), b 0.9, d 1.0; a tie across 0.50
    s = th.strata({"a": np.int64(4), "b": np.int64(1), "c": np.int64(4), "d": np.int64(1)}, ["a", "b", "c", "d"])
    assert s == {"a": "freq", "c": "mid", "b": "rare", "d": "rare"}, s
    s = th.strata({"a": 3, "b": 3, "c": 3, "d": 1}, ["a", "b", "c", "d"])
    assert s == {"a": "freq", "b": "mid", "c": "rare", "d": "rare"}, s
    s = th.strata({"z": 5, "y": 5}, ["z", "y"])
    assert s == {"z": "freq", "y": "rare"}, s
    s = th.strata({"z": 5, "y": 5}, ["y", "z"])
    assert s == {"y": "freq", "z": "rare"}, s
    # class with n_c = 0 is in no stratum; a class outside the lexicon is refused
    assert "g" not in th.strata({"a": 1, "g": 0}, lex)
    try:
        th.strata({"q": 1}, lex)
    except ValueError:
        pass
    else:
        raise AssertionError("class outside the lexicon accepted")


def test_03b_strata_on_real_lexicon_world():
    recs, _, design = big_world()
    G = th.gold(recs, RC["objects_in"])
    assert G == [x["gold"] for x in design]
    assert th.strata(th.class_counts(G), LEX) == expected_strata()


# ------------------------------------------------------------------ stage ratio, pools
def test_stage_ratio_is_ratio_of_sums():
    num, den = np.array([1, 0, 9], np.int64), np.array([1, 1, 10], np.int64)
    assert th.stage_ratio(num, den) == 10 / 12  # mean of per-record ratios would be (1 + 0 + 0.9) / 3
    assert np.isnan(th.stage_ratio(np.array([0]), np.array([0])))


def test_pools_after_uncap_and_supported_stage():
    recs, tab, design = big_world(8)
    rstar = [verify.apply_states(r, {"vintern": tab[r["file_name"]]}, ("vintern",), OP[0], OP[1])[0] for r in recs]
    unc, _ = RC["store"].uncap(rstar)
    P, V = th.pools(unc, RC["objects_in"], RC["stage_texts"])
    for i, x in enumerate(design):
        assert P[i] == x["pool"] | {"bàn"}, (i, P[i])          # the REJECTED 'bàn' is in all_props
        assert V[i] == x["s2_sup"], (i, V[i])                    # UNCERTAIN and REJECTED are not in 'supported'
    P0, _ = th.pools(rstar, RC["objects_in"], RC["stage_texts"])
    assert all("người" not in p and "phụ nữ" in p for p in P0)  # before person_uncap the class differs


# ------------------------------------------------------------------ tests 8 and the floor: status rule
def test_08_undefined_replicates_rule():
    assert th.t1_status(True, True, 200, True, 1000) is None            # exactly 10 % of B: assessable
    assert th.t1_status(True, True, 200, True, 1001) == th.NA_UNDEF
    assert th.t1_status(True, True, 200, True, 1, b=10) is None
    assert th.t1_status(True, True, 200, True, 2, b=10) == th.NA_UNDEF
    # sparse rare denominator: many replicates undefined; they count on the null side of p and stay out of the CI
    n = 30
    cols = {f"{k}_{g}": np.zeros(n, np.int64) for k in ("num", "den") for g in th.STRATA}
    cols["den_freq"][:] = 1
    cols["num_freq"][:] = 1
    cols["den_rare"][0] = 1
    rep = th.boot({"S2": cols}, b=400, seed=th.SEED)["S2"]
    iv = th.interval(rep)
    und = int(np.isnan(rep).sum())
    assert und > 40 and iv["n_undefined"] == und, (und, iv)
    assert iv["p_one_sided"] == (1 + int((rep <= 0).sum()) + und) / (1 + len(rep))
    assert th.t1_status(True, True, 200, True, iv["n_undefined"], b=400) == th.NA_UNDEF


def test_floor_200_and_order_of_causes():
    assert th.t1_status(True, True, 199, True, 0) == th.NA_FLOOR
    assert th.t1_status(True, True, 200, True, 0) is None
    assert th.t1_status(False, False, 0, False, 10 ** 6) == th.NA_OPSTAR
    assert th.t1_status(True, False, 0, False, 10 ** 6) == th.NA_REPRO
    assert th.t1_status(True, True, 300, False, 0) == th.NA_DEN


def test_truth_table_of_readings():
    assert th.t1_reading(0.01, 0.5) == th.SUPPORTED
    assert th.t1_reading(0.0, 0.5) == th.INCONCLUSIVE   # lower bound must be > 0
    assert th.t1_reading(-0.5, -0.01) == th.REFUTED
    assert th.t1_reading(-0.5, 0.0) == th.INCONCLUSIVE  # upper bound must be < 0
    assert th.t1_reading(-0.1, 0.1) == th.INCONCLUSIVE
    labels = {k: v for k, v in drv.STATUS.items()}
    assert labels["NA_FLOOR"].startswith("T1 NOT ASSESSABLE") and labels["NA_REPRO"].startswith("T1 NOT ASSESSABLE")
    assert {th.SUPPORTED, th.REFUTED, th.INCONCLUSIVE, th.NA_OPSTAR, th.NA_REPRO, th.NA_FLOOR, th.NA_DEN,
            th.NA_UNDEF} <= set(labels)


# ------------------------------------------------------------------ test 9: Holm within TH
def test_09_holm_within_th():
    f = th.family(np.float64(0.01), "SUPPORTED")
    assert f["name"] == "TH" and set(f["p"]) == set(th.FAMILY) == {"T1", "T2", "T3"}
    assert f["p"]["T2"] == f["p"]["T3"] == 1.0 and abs(f["holm_adjusted"]["T1"] - 0.03) < 1e-15
    assert f["holm_adjusted"]["T2"] == f["holm_adjusted"]["T3"] == 1.0
    assert th.family(0.4, "INCONCLUSIVE")["holm_adjusted"]["T1"] == 1.0  # 3 x 0.4 capped at 1
    na = th.family(None, "NOT ASSESSABLE: T1 floor")
    assert na["p"]["T1"] == 1.0 and set(na["holm_adjusted"].values()) == {1.0}
    assert na["reading"]["T2"] == na["reading"]["T3"] == "NOT ASSESSABLE: K0 FAIL, no G3 decode"
    assert th.holm({"a": 0.01, "b": 0.04, "c": 0.03}) == {"a": 0.03, "c": 0.06, "b": 0.06}  # cumulative max


# ------------------------------------------------------------------ bootstrap
def test_boot_resamples_records_with_shared_draws():
    recs, tab, design = big_world(40)
    G = [x["gold"] for x in design]
    strat = th.strata(th.class_counts(G), LEX)
    cols = {a: th.stage_cols([x["pool"] for x in design], [x[f"{a.lower()}_sup"] for x in design], G, strat)
            for a in ("S1", "S2")}
    reps = th.boot(cols, b=200, seed=th.SEED)
    for a in ("S1", "S2"):
        assert reps[a].shape == (200,)
    r2 = reps["S2"][~np.isnan(reps["S2"])]
    assert r2.std() > 0 and len(set(np.round(r2, 12))) > 20  # records are resampled
    again = th.boot({"S2": cols["S2"]}, b=200, seed=th.SEED)["S2"]
    assert np.array_equal(again, reps["S2"], equal_nan=True)  # S2 alone draws the same indices: one shared matrix
    assert th.B == 10_000 and th.SEED == 20261130


# ------------------------------------------------------------------ writer
def test_writer_plain_types_nan_inf_once_0444():
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "x.json"
        obj = {"a": np.int64(3), "b": np.float32(0.5), "c": float("nan"), "d": np.float64("inf"), "e": np.bool_(True),
               "f": np.arange(3), "g": (np.float64(-np.inf), 1), "h": None}
        try:
            h = drv.write_once(p, obj)
        except Exception as e:  # noqa: BLE001 - the writer must not fail on numpy types, NaN or infinities
            raise AssertionError(f"writer failed: {type(e).__name__}") from e
        got = json.loads(p.read_text(encoding="utf-8"))
        assert got == {"a": 3, "b": 0.5, "c": None, "d": None, "e": True, "f": [0, 1, 2], "g": [None, 1], "h": None}
        assert stat.S_IMODE(p.stat().st_mode) == 0o444
        assert (Path(d) / "x.json.sha256").read_text() == f"{h}  x.json\n" and drv.sha_file(p) == h
        q = Path(d) / "y.json"
        q.write_text("old\n")  # an existing, writable file is never overwritten
        try:
            drv.write_once(q, {"a": 1})
        except FileExistsError:
            pass
        except Exception as e:  # noqa: BLE001
            raise AssertionError(f"existing file: {type(e).__name__}, not FileExistsError") from e
        else:
            raise AssertionError("second write accepted")
        assert q.read_text() == "old\n" and drv.sha_file(p) == h


# ------------------------------------------------------------------ theta / read refuse
def test_theta_and_read_refuse_with_fixed_line():
    for cmd in (["theta", "--k0", "x", "--preds", "S1=p"], ["read", "--theta", "t.json"]):
        code, out, _ = run_sub(cmd)
        assert code == 2 and out == "NOT ASSESSABLE: K0 FAIL, no G3 decode\n", (code, out)


# ------------------------------------------------------------------ loader
def test_loader_refuses_a_changed_tree():
    with tempfile.TemporaryDirectory() as d:
        t = Path(d) / "o31"
        shutil.copytree(TREE, t)
        for p in t.rglob("*"):
            p.chmod(0o755 if p.is_dir() else 0o644)
        with open(t / "src" / "o31" / "store.py", "a", encoding="utf-8") as f:
            f.write("\n# changed\n")
        env = {**os.environ, "O31_TREE": str(t)}
        r = subprocess.run([sys.executable, "-I", "-B", "-c", f"import sys; sys.path.insert(0, {str(HERE)!r}); "
                            "import th_driver; th_driver.load_o31()"], capture_output=True, text=True, env=env)
        assert r.returncode != 0 and "REFUSED run-code file changed: src/o31/store.py" in r.stderr, r.stderr[-300:]
        (t / "SHA256SUMS").write_text("x\n")
        r = subprocess.run([sys.executable, "-I", "-B", "-c", f"import sys; sys.path.insert(0, {str(HERE)!r}); "
                            "import th_driver; th_driver.load_o31()"], capture_output=True, text=True, env=env)
        assert "REFUSED run-code tree SHA256SUMS" in r.stderr, r.stderr[-300:]
    import o31
    assert Path(o31.__file__).resolve() == TREE / "src" / "o31" / "__init__.py"


# ------------------------------------------------------------------ big world: end to end through the driver
def test_t1_end_to_end_supported_values():
    b = big()
    res, design = b["res"], b["design"]
    assert res is not None, "no th_t1.json in the --out folder"
    assert b["code"] == 0 and b["out"].splitlines()[0] == "T1 SUPPORTED", b["out"]
    assert res["reading"] == "SUPPORTED"
    strat = expected_strata()
    for arm, key in (("S2", "s2_sup"), ("S1", "s1_sup")):
        A = res["arms"][arm]
        assert A["reproduction"] == "PASS"
        for g in th.STRATA:
            num = sum(len(x[key] & x["pool"] & x["gold"] & {c for c, s in strat.items() if s == g}) for x in design)
            den = sum(len(x["pool"] & x["gold"] & {c for c, s in strat.items() if s == g}) for x in design)
            assert (A["sums"][g]["num"], A["sums"][g]["den"]) == (num, den), (arm, g, A["sums"][g], num, den)
        assert abs(A["delta_psi"] - (A["sums"]["freq"]["num"] / A["sums"]["freq"]["den"]
                                     - A["sums"]["rare"]["num"] / A["sums"]["rare"]["den"])) < 1e-12
    s2 = res["arms"]["S2"]
    assert s2["sums"]["freq"]["den"] == 480 and s2["psi"]["freq"] == 1.0  # người counted after person_uncap
    assert res["floor_sum_rare_S2"] == s2["sums"]["rare"]["den"] >= 200
    iv = s2["interval"]
    assert iv["lo"] > 0 and iv["lo"] < s2["delta_psi"] < iv["hi"] and iv["n_undefined"] == 0
    assert "p_one_sided" not in res["arms"]["S1"]["interval"] and res["arms"]["S1"]["role"] == "descriptive"
    assert abs(res["family_TH"]["holm_adjusted"]["T1"] - min(1.0, 3 * iv["p_one_sided"])) < 1e-15
    assert res["strata"]["rare"] == [c for c in LEX if strat.get(c) == "rare"]


def test_t1_rows_recomputed_independently():
    """The driver's S2 interval equals th.boot on columns built from the design (same seed, B, unit)."""
    b = big()
    design = b["design"]
    G = [x["gold"] for x in design]
    strat = expected_strata()
    cols = {a: th.stage_cols([x["pool"] for x in design], [x[f"{a.lower()}_sup"] for x in design], G, strat)
            for a in ("S1", "S2")}
    iv = th.interval(th.boot(cols)["S2"])
    assert iv == b["res"]["arms"]["S2"]["interval"], (iv, b["res"]["arms"]["S2"]["interval"])


def test_12_outputs_no_caption_text_and_registered_records_untouched():
    b = big()
    d = b["d"]
    assert sorted(p.name for p in (d / "out").iterdir()) == ["th_t1.json", "th_t1.json.sha256"]
    for p in (d / "out").iterdir():
        assert stat.S_IMODE(p.stat().st_mode) == 0o444
    text = (d / "out" / "th_t1.json").read_text(encoding="utf-8")
    assert (d / "out" / "th_t1.json.sha256").read_text().split()[0] == hashlib.sha256(text.encode()).hexdigest()
    assert tree_snapshot(d / "rec", d / "stores", d / "k0.json") == b["before"]  # no registered file written
    assert sorted(p.name for p in d.iterdir()) == ["excl.txt", "k0.json", "out", "rec", "stores", "vintern.jsonl"]
    texts = [t for r in b["recs"] for t in r["reference_captions"] + [p["text_vi"] for p in r["propositions"]]]
    for sd in (d / "stores").iterdir():
        for line in (sd / "sft.jsonl").read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            texts += [row["prompt"], row["response"]]
    words = lambda s: re.findall(r"\w+", s.lower())  # noqa: E731
    lexg = {tuple(c.split()[i:j]) for c in LEX for i in range(3) for j in range(i + 2, 4)}  # parts of class names
    grams = set()
    for t in texts:
        w = words(t)
        grams |= ({tuple(w[i:i + 3]) for i in range(len(w) - 2)} | {tuple(w[i:i + 2]) for i in range(len(w) - 1)}) - lexg
    w = words(text)
    hit = ({tuple(w[i:i + 3]) for i in range(len(w) - 2)} | {tuple(w[i:i + 2]) for i in range(len(w) - 1)}) & grams
    assert not hit, sorted(hit)[:5]
    assert "Trong" not in text and "ở đây" not in text and "Mô tả" not in text
    res = b["res"]
    assert set(res["family_TH"]["p"]) == {"T1", "T2", "T3"} and res["family_TH"]["name"] == "TH"
    assert "k1" not in text and '"T-1"' not in text and '"family_T"' not in text


def test_disclosure_labels():
    res = big()["res"]
    assert "CC-560 N2" in res["disclosure"] and "no fallback label" in res["disclosure"]
    assert "not a test of the paper's hypotheses" in res["label"] and res["arms"]["S1"]["role"] == "descriptive"
    for bad in ("confirmed", "held-out", "mechanism", "law", "retention on"):
        assert bad not in json.dumps(res, ensure_ascii=False).replace("not a retention", ""), bad


# ------------------------------------------------------------------ fail-closed checks on the big world inputs
def _copy_big(dst: Path):
    src = big()["d"]
    for n in ("rec", "stores"):
        shutil.copytree(src / n, dst / n)
    for n in ("excl.txt", "k0.json", "vintern.jsonl"):
        shutil.copy(src / n, dst / n)
    for p in dst.rglob("*"):
        p.chmod(0o755 if p.is_dir() else 0o644)


def test_refusals_write_nothing():
    b = big()
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        _copy_big(d)
        (d / "excl2.txt").write_text((d / "excl.txt").read_text() + "\n")  # same drop set, another file
        (d / "v2.jsonl").write_text((d / "vintern.jsonl").read_text(encoding="utf-8") + "\n", encoding="utf-8")
        cases = {
            "REFUSED k0.json sha": t1_args(d, "0" * 64),
            "REFUSED --exclude sha": [x if x != str(d / "excl.txt") else str(d / "excl2.txt") for x in t1_args(d, b["ksha"])],
            "REFUSED --table files": [x if not x.startswith("vintern=") else f"vintern={d / 'v2.jsonl'}" for x in t1_args(d, b["ksha"])],
        }
        for want, args in cases.items():
            refused(want, args)
            assert not (d / "out").exists()
        (d / "rec" / "0001.json").unlink()
        refused("REFUSED record counts", t1_args(d, b["ksha"]))
        (d / "out").mkdir()
        refused("REFUSED --out exists", t1_args(d, b["ksha"]))
        assert list((d / "out").iterdir()) == []


def refused(want: str, args):
    """The driver must stop with its fixed REFUSED line; any other end is a wrong outcome."""
    try:
        run_inproc(args)
    except SystemExit as e:
        assert want in str(e), (want, str(e))
    except Exception as e:  # noqa: BLE001
        raise AssertionError(f"{want}: ended with {type(e).__name__} instead") from e
    else:
        raise AssertionError(f"{want} not raised")


def test_fault_like_run_k0_and_store_name():
    recs, tab, _ = big_world(6)
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        tab = {k: dict(v) for k, v in tab.items()}
        tab["0002.jpg"].pop(verify.qkey("Trong ảnh có chó không?"))  # a Q+ score missing (run_k0 FAULT E2)
        write_inputs(d, recs, tab)
        handmade_k0(d, recs, {**tab, "0002.jpg": {**tab["0002.jpg"], verify.qkey("Trong ảnh có chó không?"): 0.95}})
        refused("REFUSED a FAULT that run_k0 refuses", t1_args(d, drv.sha_file(d / "k0.json")))
    for bad in ("a/b", "..", "", "a\\b"):
        try:
            drv.store_file(Path("x"), bad)
        except SystemExit as e:
            assert "REFUSED" in str(e)
        else:
            raise AssertionError(f"store name {bad!r} accepted")
    assert drv.store_file(Path("x"), "S1") == Path("x/S1/sft.jsonl")


def test_driver_reading_from_the_s2_interval():
    """th.boot replaced in-process by fixed per-arm replicates: the reading follows S2's interval only."""
    b = big()
    orig = th.boot
    worlds = (("REFUTED", np.full(th.B, -0.5), np.full(th.B, 0.5)),
              ("INCONCLUSIVE", np.linspace(-1, 1, th.B), np.full(th.B, 0.5)),
              ("SUPPORTED", np.linspace(0.1, 0.9, th.B), np.full(th.B, -0.5)))
    try:
        for want, r2, r1 in worlds:
            th.boot = lambda arms, *_a, **_k: {a: (r2 if a == "S2" else r1).copy() for a in arms}  # noqa: E731
            with tempfile.TemporaryDirectory() as d:
                d = Path(d)
                _copy_big(d)
                code, out = run_inproc(t1_args(d, b["ksha"]))
                res = json.loads((d / "out" / "th_t1.json").read_text(encoding="utf-8"))
            assert code == 0 and out.splitlines()[0] == "T1 " + want, (want, out)
            iv = res["arms"]["S2"]["interval"]
            assert (iv["lo"], iv["hi"]) == (float(np.sort(r2)[int(0.025 * th.B)]), float(np.sort(r2)[int(0.975 * th.B) - 1]))
            assert res["family_TH"]["reading"]["T1"] == want
    finally:
        th.boot = orig


def test_driver_applies_the_undefined_rule():
    """th.boot replaced in-process by replicates with k undefined (NaN) values: k = 1001 -> NOT ASSESSABLE,
    k = 1000 -> read as usual."""
    b = big()
    orig = th.boot
    try:
        for k, want in ((1001, "NA_UNDEF"), (1000, "SUPPORTED")):
            rep = np.full(th.B, 0.5)
            rep[:k] = np.nan
            th.boot = lambda arms, *_a, **_k: {a: rep.copy() for a in arms}  # noqa: E731
            with tempfile.TemporaryDirectory() as d:
                d = Path(d)
                _copy_big(d)
                code, out = run_inproc(t1_args(d, b["ksha"]))
                res = json.loads((d / "out" / "th_t1.json").read_text(encoding="utf-8"))
            assert out.splitlines()[0] == drv.STATUS[want], (k, out)
            assert res["arms"]["S2"]["interval"]["n_undefined"] == k
            assert (res["family_TH"]["p"]["T1"] == 1.0) == (want == "NA_UNDEF")
    finally:
        th.boot = orig


def test_01_reproduction_check_per_arm():
    b = big()
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        _copy_big(d)
        with open(d / "stores" / S2_NAME / "sft.jsonl", "a", encoding="utf-8") as f:
            f.write("\n")  # the file no longer has the k0 sha; the rebuild still has
        code, out = run_inproc(t1_args(d, b["ksha"], "o1"))
        res = json.loads((d / "o1" / "th_t1.json").read_text(encoding="utf-8"))
        assert code == 3 and out.splitlines()[0] == drv.STATUS["NA_REPRO"], out
        assert res["arms"]["S2"]["reproduction"] == "REFUSED" and "sums" not in res["arms"]["S2"]
        assert res["family_TH"]["p"]["T1"] == 1.0 and res["reading"].startswith("NOT ASSESSABLE")
        # S1: k0 sha differs from the rebuild (file made equal to the wrong sha too): only the S1 row is refused
        shutil.copy(big()["d"] / "stores" / S2_NAME / "sft.jsonl", d / "stores" / S2_NAME / "sft.jsonl")
        with open(d / "stores" / "S1" / "sft.jsonl", "a", encoding="utf-8") as f:
            f.write("\n")
        k0 = json.loads((d / "k0.json").read_text(encoding="utf-8"))
        k0["s1"]["sft_sha256"] = drv.sha_file(d / "stores" / "S1" / "sft.jsonl")
        (d / "k0.json").write_text(json.dumps(k0), encoding="utf-8")
        code, out = run_inproc(t1_args(d, drv.sha_file(d / "k0.json"), "o2"))
        res = json.loads((d / "o2" / "th_t1.json").read_text(encoding="utf-8"))
        assert code == 3 and out.splitlines()[:2] == ["T1 SUPPORTED", drv.STATUS["S1_REPRO"]], out
        assert res["arms"]["S1"]["reproduction"] == "REFUSED" and res["arms"]["S2"]["reproduction"] == "PASS"
        assert res["arms"]["S2"]["interval"] == b["res"]["arms"]["S2"]["interval"]


def test_op_star_null_is_not_assessable():
    recs, tab, _ = big_world(6)
    for kw in ({"op_star": False}, {"decision": False}):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            write_inputs(d, recs, tab)
            ksha = handmade_k0(d, recs, tab, **kw)
            code, out = run_inproc(t1_args(d, ksha))
            res = json.loads((d / "out" / "th_t1.json").read_text(encoding="utf-8"))
            assert code == 0 and out.splitlines()[0] == drv.STATUS["NA_OPSTAR"], out
            assert res["arms"] == {} and res["family_TH"]["p"]["T1"] == 1.0


def test_01b_real_k0_launcher_then_t1_floor():
    """The tree's own k0.py (complete 30-point run, both families) writes k0.json and stores; t1 reproduces both
    arms through the subprocess path and stops at the T1 floor (a 6-record world)."""
    recs, tab, _ = big_world(6, extras=False)
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        write_inputs(d, recs, tab, fams=("vintern", "internvl3"))
        cmd = [sys.executable, "-I", "-B", str(TREE / "k0.py"), "--records", str(d / "rec"), "--table",
               f"vintern={d / 'vintern.jsonl'}", "--table", f"internvl3={d / 'internvl3.jsonl'}", "--exclude",
               str(d / "excl.txt"), "--store-dir", str(d / "stores"), "--out", str(d / "k0.json")]
        r = subprocess.run(cmd, capture_output=True, text=True, env={**os.environ, "O31_SRC": str(TREE / "src")})
        if r.returncode:
            raise RuntimeError("k0.py failed: " + r.stderr[-500:])
        k0 = json.loads((d / "k0.json").read_text(encoding="utf-8"))
        if not (k0["complete"] and k0["decision"] and k0["decision"]["op_star"]):
            raise RuntimeError("fixture: no OP*")
        code, out, _ = run_sub(t1_args(d, drv.sha_file(d / "k0.json"), fams=("vintern", "internvl3")))
        res = json.loads((d / "out" / "th_t1.json").read_text(encoding="utf-8"))
        assert code == 0 and out.splitlines()[0] == drv.STATUS["NA_FLOOR"], out
        assert out.splitlines()[1] == "th_t1.json sha256 " + drv.sha_file(d / "out" / "th_t1.json") and len(out.splitlines()) == 2
        assert res["arms"]["S1"]["reproduction"] == res["arms"]["S2"]["reproduction"] == "PASS"
        assert res["floor_sum_rare_S2"] < 200 and "interval" not in res["arms"]["S2"]


# ------------------------------------------------------------------ ruling CC-561: the judge's cases
def _judge_world():
    """big_world plus: in records i % 5 == 0 a SUPPORTED proposition of a stratified class that is NOT gold there
    (RARE40[(i + 2) % 40]); record 3 has no propositions; record 5 has no references."""
    recs, tab, design = big_world()
    for i, (r, x) in enumerate(zip(recs, design)):
        if i % 5 == 0:
            h = RARE40[(i + 2) % 40]
            r["entities"].append({"id": "ex", "category_vi": h, "number": {"value": 1},
                                  "gender": {"value": "khong_xac_dinh", "evidence": "not_determinable"}})
            r["propositions"].append(_prop("PX", "ex", h, "SUPPORTED"))
            tab[r["file_name"]][verify.qkey(f"Trong ảnh có {h} không?")] = 0.95
            x["pool"] = x["pool"] | {h}
            x["s2_sup"] = x["s2_sup"] | {h}
            x["s1_sup"] = x["s1_sup"] | {h}
    recs[3]["propositions"] = []
    design[3].update(pool=set(), s2_sup=set(), s1_sup=set())
    recs[5]["reference_captions"] = []
    design[5]["gold"] = set()
    return recs, tab, design


def _run_world(recs, tab, sub=True, out="out"):
    d = Path(tempfile.mkdtemp(prefix="th_judge_"))
    atexit.register(shutil.rmtree, d, True)
    write_inputs(d, recs, tab)
    ksha = handmade_k0(d, recs, tab)
    if sub:
        code, so, se = run_sub(t1_args(d, ksha, out))
    else:
        (code, so), se = run_inproc(t1_args(d, ksha, out)), ""
    f = d / out / "th_t1.json"
    return d, code, so, se, (json.loads(f.read_text(encoding="utf-8")) if f.is_file() else None)


def test_judge_gold_intersection_empty_records_and_inputs():
    recs, tab, design = _judge_world()
    d, code, so, se, res = _run_world(recs, tab)
    assert code == 0 and se == "" and so.splitlines()[0].startswith("T1 "), (code, so, se[-300:])
    G = [x["gold"] for x in design]
    strat = th.strata(th.class_counts(G), LEX)
    for arm, key in (("S2", "s2_sup"), ("S1", "s1_sup")):
        for g in th.STRATA:
            Lg = {c for c, s in strat.items() if s == g}
            num = sum(len(x[key] & x["pool"] & x["gold"] & Lg) for x in design)
            den = sum(len(x["pool"] & x["gold"] & Lg) for x in design)
            assert (res["arms"][arm]["sums"][g]["num"], res["arms"][arm]["sums"][g]["den"]) == (num, den), (arm, g)
    files = sorted(p for p in (d / "rec").glob("*.json") if not p.name.startswith("_"))
    listing = "".join(f"{drv.sha_file(p)}  {p.name}\n" for p in files)
    assert res["inputs"]["records_sha256sum_sha256"] == hashlib.sha256(listing.encode()).hexdigest()
    assert res["inputs"]["run_code_sums_sha256"] == drv.sha_file(TREE / "SHA256SUMS") in drv.TREE_SUMS_SHAS
    cl = res["inputs"]["code_closure"]
    for f in ("tree/src/o31/gate.py", "tree/src/o31/store.py", "tree/src/o31/verify.py", "tree/src/o31/metrics.py",
              "repo/rescap/chair.py", "repo/scripts/person_uncap.py", "repo/scripts/recall_funnel.py"):
        assert f in cl, f
    assert cl["tree/src/o31/gate.py"] == drv.sha_file(TREE / "src" / "o31" / "gate.py")


def test_judge_empty_frequent_stratum_through_the_driver():
    """'chó' holds 600 of 1,080 gold mentions (F = 0.556): no frequent class; 18 rare classes, rare sum 216 >= 200."""
    recs, tab = [], {}
    for i in range(600):
        r1 = RARE40[i % 40]
        heads = ["chó"] + ([r1] if i % 5 else [])
        rec = _record(i, heads, ["chó"] + ([r1] if i % 5 else []), {h: "SUPPORTED" for h in heads}, gendered=False)
        tab[rec["file_name"]] = {verify.qkey(f"Trong ảnh có {h} không?"): 0.95 for h in heads}
        recs.append(rec)
    d, code, so, se, res = _run_world(recs, tab, sub=False)
    assert "freq" not in set(res["strata"]) or res["strata"]["freq"] == [], res["strata"]
    assert res["floor_sum_rare_S2"] >= 200 and code == 0, (res["floor_sum_rare_S2"], code)
    assert so.splitlines()[0] == drv.STATUS["NA_DEN"] and res["family_TH"]["p"]["T1"] == 1.0, so


def test_judge_floor_is_read_at_s2_only():
    """th.stage_cols replaced in-process: S2's (second call) rare denominators zeroed -> NA_FLOOR although S1's
    rare sum is >= 200; S1's zeroed instead -> S2 is read as usual."""
    b = big()
    orig = th.stage_cols
    try:
        for zero_at, want in ((2, "NA_FLOOR"), (1, "SUPPORTED")):
            calls = []

            def fake(*a, **k):
                c = orig(*a, **k)
                calls.append(1)
                if len(calls) == zero_at:
                    c["den_rare"][:] = 0
                    c["num_rare"][:] = 0
                return c
            th.stage_cols = fake
            with tempfile.TemporaryDirectory() as d:
                d = Path(d)
                _copy_big(d)
                code, out = run_inproc(t1_args(d, b["ksha"]))
            assert len(calls) == 2 and out.splitlines()[0] == drv.STATUS[want], (zero_at, out)
    finally:
        th.stage_cols = orig


def test_judge_refused_exit_code_and_stderr():
    b = big()
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        _copy_big(d)
        code, so, se = run_sub(t1_args(d, "0" * 64))
        assert code == 1 and so == "" and se == "REFUSED k0.json sha differs from --k0-sha\n", (code, so, se)
        assert not (d / "out").exists()


def main() -> int:
    tests = [(k, v) for k, v in globals().items() if k.startswith("test_") and callable(v)]
    bad = 0
    for name, fn in tests:
        try:
            fn()
            print(f"ok    {name}")
        except AssertionError as e:
            bad += 1
            print(f"FAIL  {name}: {str(e)[:300]}")
            if os.environ.get("TH_FAILFAST") == "1":  # mutant runs: one wrong outcome is a kill
                break
        except BaseException as e:  # noqa: BLE001 - a crash is reported separately from a wrong outcome
            bad += 1
            print(f"CRASH {name}: {type(e).__name__}: {str(e)[:300]}")
    print(f"{len(tests) - bad}/{len(tests)} passed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
