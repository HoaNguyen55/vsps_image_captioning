"""Synthetic self-test of read_k0.py (CC-560 ruling 2). Fabricated k0-like inputs only; never opens a real k0.json.

Usage: python3 -I -B test_read_k0.py   (from any folder; finds read_k0.py beside this file)
Prints one line per case and per mutant; exit 0 only if every case gives its expected outcome on the unmodified
script and every mutant is killed by a wrong outcome (a crash does not count as a kill).
"""
import contextlib
import hashlib
import io
import json
import os
import stat
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "read_k0.py")
SRC = open(SCRIPT, encoding="utf-8").read()
TAU_ACC = (0.50, 0.60, 0.70, 0.80, 0.90)
TAU_REJ = (0.10, 0.20, 0.30)
GRID = [(a, r, f) for f in (("vintern",), ("vintern", "internvl3")) for a in TAU_ACC for r in TAU_REJ]
SENTINELS = ("SENTINEL_STATES", "SENTINEL_UNCAP", "987654.321")


def h(s):
    return hashlib.sha256(s.encode()).hexdigest()


def choose(points, s1):
    """Verbatim copy of gate.choose (o31 src/o31/gate.py), the oracle that writes each fixture's decision."""
    floor = s1["P"] - 2.0
    feas = [(i, p) for i, p in enumerate(points) if p["P"] >= floor]
    if not feas:
        return {"P_floor": floor, "op_star": None, "op_mid": None, "pass": False, "reason": "no feasible point"}
    i_star, star = max(feas, key=lambda ip: (ip[1]["R"], ip[1]["P"], -ip[0]))
    mid_r = (s1["R"] + star["R"]) / 2
    _, mid = min(enumerate(points), key=lambda ip: (abs(ip[1]["R"] - mid_r), -ip[1]["P"], ip[0]))
    return {"P_floor": floor, "op_star": star, "op_mid": mid, "mid_target_R": mid_r,
            "pass": star["R"] >= 47.1, "reason": "R_sup(OP*) >= 47.1" if star["R"] >= 47.1 else "R_sup(OP*) < 47.1"}


def entry(name, R, P, op=None):
    e = {"states": {"SENTINEL_STATES": 7}, "P": P, "R": R, "n": 3700, "rows": 5000, "store": name,
         "sft_sha256": h(name), "uncap": {"SENTINEL_UNCAP": 1}, "mean_budget": 7.5, "elapsed_s": 987654.321}
    return e if op is None else {"op": op, **e}


def fixture(over=None):
    """S1 P 50 -> P_floor 48. Default points are infeasible (P 45) with low R. Defaults (main): R tie at 3 and 5
    with P 49 < 49.5 -> OP* = 5 (edge: tau_rej 0.30); point 20 has the highest R but is infeasible; point 8 sits
    exactly on the floor; mid target 35: points 12 (R 34, P 46) and 14 (R 36, P 47) tie on distance -> OP_mid = 14,
    an infeasible point."""
    spec = {3: (40.0, 49.0), 5: (40.0, 49.5), 20: (60.0, 45.0), 8: (39.0, 48.0), 12: (34.0, 46.0), 14: (36.0, 47.0)}
    spec.update(over or {})
    pts = [entry(f"p{i:02d}", *spec.get(i, (10.0 + 0.5 * i, 45.0)), op=[a, r, list(f)])
           for i, (a, r, f) in enumerate(GRID)]
    s1 = entry("S1", 30.0, 50.0)
    return {"s1": s1, "points": pts, "skipped": [], "complete": True, "decision": choose(pts, s1),
            "preview_no_verdict": None,
            "inputs": {"n_records": 3752, "n_excluded": 17, "exclude_sha256": h("ex"),
                       "tables": {"vintern": [h("t1"), h("t2")], "internvl3": [h("t3")]}}}


def redecide(d):
    d["decision"] = choose(d["points"], d["s1"])
    return d


def raw_of(d):
    return json.dumps(d, indent=1).encode()


def edit(fn, base=None):
    def make():
        d = fixture(base)
        fn(d)
        return raw_of(d)
    return make


def text_edit(old, new, base=None):
    def make():
        raw = raw_of(fixture(base))
        assert raw.count(old.encode()) >= 1, old
        return raw.replace(old.encode(), new.encode(), 1)
    return make


def setp(i, k, v):
    def f(d):
        d["points"][i][k] = v
    return f


def setdec(k, v):
    def f(d):
        d["decision"][k] = v
    return f


def setin(k, v):
    def f(d):
        d["inputs"][k] = v
    return f


def forged_star_471(d):
    d["points"][5]["R"] = 47.1
    redecide(d)
    d["decision"]["pass"] = False
    d["decision"]["reason"] = "R_sup(OP*) < 47.1"


def forged_no_feasible(d):
    for p in d["points"]:
        p["P"] = 40.0
    redecide(d)
    d["decision"].update({"reason": "R_sup(OP*) < 47.1", "op_star": d["points"][0], "op_mid": d["points"][0],
                          "mid_target_R": 20.0})


def swap01(d):
    d["points"][0]["op"], d["points"][1]["op"] = d["points"][1]["op"], d["points"][0]["op"]
    redecide(d)


def drop_last(d):
    d["points"].pop()
    redecide(d)


def tamper(path_key, k, v):
    def f(d):
        d["decision"][path_key] = dict(d["decision"][path_key], **{k: v})
    return f


FLOOR_EQ = {7: (45.0, 48.0)}           # OP* = 7 with P exactly P_floor (not an edge point: 0.70, 0.20)
STAR_TIE = {3: (40.0, 49.5)}           # exact R and P tie at 3 and 5 -> earlier: 3
MID_TIE = {14: (36.0, 46.0)}           # exact distance and P tie at 12 and 14 -> earlier: 12
# FLOOR_EQ also ties OP_mid on distance (8 at 39.0, 14 at 36.0, target 37.5): higher P -> 8

# (name, raw maker, sha override or None, expected outcome)
OK = lambda star, mid, infeas, edge: ("ok", star, mid, infeas, edge)
CASES = [
    ("pass-shape main (R tie, P decides; infeasible OP_mid)", edit(lambda d: None), None, OK(5, 14, 27, True)),
    ("ok: OP* exactly on P_floor, not at edge", edit(lambda d: None, FLOOR_EQ), None, OK(7, 8, 26, False)),
    ("ok: exact OP* tie -> earlier grid point", edit(lambda d: None, STAR_TIE), None, OK(3, 14, 27, True)),
    ("ok: exact OP_mid tie -> earlier grid point", edit(lambda d: None, MID_TIE), None, OK(5, 12, 27, True)),
    ("refuse: sha256", edit(lambda d: None), "0" * 64, ("MISMATCH", "sha256")),
    ("refuse: not json", lambda: b"{", None, ("MISMATCH", "json")),
    ("refuse: NaN literal", edit(setp(0, "R", float("nan"))), None, ("MISMATCH", "non-finite number")),
    ("refuse: 1e999 overflow", text_edit('"R": 30.0', '"R": 1e999'), None, ("MISMATCH", "non-finite number")),
    ("refuse: duplicate key", text_edit('"complete": true', '"complete": true, "complete": true'), None,
     ("MISMATCH", "duplicate key")),
    ("refuse: top-level list", lambda: b"[]", None, ("MISMATCH", "top")),
    ("refuse: complete false", edit(lambda d: d.update(complete=False)), None, ("MISMATCH", "complete")),
    ("refuse: complete as string", edit(lambda d: d.update(complete="true")), None, ("MISMATCH", "complete")),
    ("refuse: complete missing", edit(lambda d: d.pop("complete")), None, ("MISMATCH", "complete")),
    ("refuse: skipped not empty", edit(lambda d: d.update(skipped=[[0.5, 0.1, ["vintern"]]])), None,
     ("MISMATCH", "skipped")),
    ("refuse: preview not null", edit(lambda d: d.update(preview_no_verdict={})), None,
     ("MISMATCH", "preview_no_verdict")),
    ("refuse: preview missing", edit(lambda d: d.pop("preview_no_verdict")), None,
     ("MISMATCH", "preview_no_verdict")),
    ("refuse: 29 points", edit(drop_last), None, ("MISMATCH", "points")),
    ("refuse: grid order swapped", edit(swap01), None, ("MISMATCH", "points[0].op")),
    ("refuse: family order", edit(setp(15, "op", [0.5, 0.1, ["internvl3", "vintern"]])), None,
     ("MISMATCH", "points[15].op")),
    ("refuse: PASS shape (R* = 47.1)", edit(lambda d: redecide(d), {5: (47.1, 49.5)}), None,
     ("MISMATCH", "decision.pass")),
    ("refuse: pass null", edit(setdec("pass", None)), None, ("MISMATCH", "decision.pass")),
    ("refuse: pass 0", edit(setdec("pass", 0)), None, ("MISMATCH", "decision.pass")),
    ("refuse: reason text", edit(setdec("reason", "other")), None, ("MISMATCH", "decision.reason")),
    ("refuse: no feasible point shape", edit(lambda d: [p.update(P=40.0) for p in d["points"]] and redecide(d)),
     None, ("MISMATCH", "decision.reason")),
    ("refuse: no feasible point, forged reason", edit(forged_no_feasible), None, ("MISMATCH", "decision.op_star")),
    ("refuse: P_floor off by 1e-9", edit(lambda d: d["decision"].update(P_floor=48.0 + 1e-9)), None,
     ("MISMATCH", "decision.P_floor")),
    ("refuse: op_star is another point", edit(lambda d: setdec("op_star", d["points"][3])(d)), None,
     ("MISMATCH", "decision.op_star.op")),
    ("refuse: op_star sha", edit(tamper("op_star", "sft_sha256", h("x"))), None,
     ("MISMATCH", "decision.op_star.sft_sha256")),
    ("refuse: op_star R", edit(tamper("op_star", "R", 40.5)), None, ("MISMATCH", "decision.op_star.R")),
    ("refuse: op_star mean_budget missing", edit(lambda d: d["decision"]["op_star"].pop("mean_budget")), None,
     ("MISMATCH", "decision.op_star.mean_budget")),
    ("refuse: mid target", edit(setdec("mid_target_R", 35.5)), None, ("MISMATCH", "decision.mid_target_R")),
    ("refuse: op_mid is another point", edit(lambda d: setdec("op_mid", d["points"][12])(d)), None,
     ("MISMATCH", "decision.op_mid.op")),
    ("refuse: op_mid sha", edit(tamper("op_mid", "sft_sha256", h("y"))), None,
     ("MISMATCH", "decision.op_mid.sft_sha256")),
    ("refuse: forged R* = 47.1 with FAIL fields", edit(forged_star_471), None, ("MISMATCH", "R_sup(OP*) < 47.1")),
    ("refuse: bool as number", edit(setp(0, "R", True)), None, ("MISMATCH", "points[0].R")),
    ("refuse: table sha not hex", edit(setin("tables", {"vintern": ["Z" * 64]})), None,
     ("MISMATCH", "inputs.tables")),
    ("refuse: table entry is a path", edit(setin("tables", {"vintern": ["/x/probes.jsonl"]})), None,
     ("MISMATCH", "inputs.tables")),
    ("refuse: n_records", edit(setin("n_records", 3751)), None, ("MISMATCH", "inputs.n_records")),
    ("refuse: n_excluded", edit(setin("n_excluded", 16)), None, ("MISMATCH", "inputs.n_excluded")),
    ("refuse: exclude sha null", edit(setin("exclude_sha256", None)), None, ("MISMATCH", "inputs.exclude_sha256")),
    ("refuse: s1 rows missing", edit(lambda d: d["s1"].pop("rows")), None, ("MISMATCH", "s1.rows")),
]

# (id, check it targets, old text in read_k0.py, new text)
MUTANTS = [
    ("M01", "sha256 check", 'need(hashlib.sha256(raw).hexdigest() == want_sha, "sha256")', 'need(True, "sha256")'),
    ("M02", "NaN literal refused", "parse_constant=_no_constant,", ""),
    ("M03", "overflow refused", 'need(math.isfinite(v), "non-finite number")', "pass"),
    ("M04", "duplicate key refused", 'need(len({k for k, _ in pairs}) == len(pairs), "duplicate key")', "pass"),
    ("M05", "complete is true", 'need(obj(d, "complete", "complete") is True, "complete")', "pass"),
    ("M06", "skipped empty", 'need(isinstance(sk, list) and len(sk) == 0, "skipped")', "pass"),
    ("M07", "preview null", 'need(obj(d, "preview_no_verdict", "preview_no_verdict") is None, "preview_no_verdict")',
     "pass"),
    ("M08", "30 points", "len(pts_raw) == len(GRID)", "len(pts_raw) <= len(GRID)"),
    ("M09", "op in grid order", 'need(op == GRID[i], f"points[{i}].op")', "pass"),
    ("M10", "grid order definition", "for f in FAMILY_SETS for a in TAU_ACC for r in TAU_REJ",
     "for f in FAMILY_SETS for r in TAU_REJ for a in TAU_ACC"),
    ("M11", "pass is False (not falsy)", 'need(obj(dec, "pass", "decision.pass") is False',
     'need(not obj(dec, "pass", "decision.pass")'),
    ("M12", "pass check present", 'need(obj(dec, "pass", "decision.pass") is False, "decision.pass")', "pass"),
    ("M13", "reason check", 'need(obj(dec, "reason", "decision.reason") == FAIL_REASON, "decision.reason")', "pass"),
    ("M14", "P_floor constant", "FLOOR_DROP = 2.0", "FLOOR_DROP = 2.5"),
    ("M15", "feasible is P >= P_floor", 'feas = [p for p in pts if p["P"] >= floor]',
     'feas = [p for p in pts if p["P"] > floor]'),
    ("M16", "OP* among feasible only", "star = max(feas,", "star = max(pts,"),
    ("M17", "OP* tie: higher P", 'key=lambda p: (p["R"], p["P"], -p["index"])', 'key=lambda p: (p["R"], -p["index"])'),
    ("M18", "OP* tie: earlier point", 'key=lambda p: (p["R"], p["P"], -p["index"])',
     'key=lambda p: (p["R"], p["P"], p["index"])'),
    ("M19", "OP* op equals decision", '== star["op"], "decision.op_star.op")',
     '== star["op"] or True, "decision.op_star.op")'),
    ("M20", "OP* sha/R/P/n equal decision", 'same(ds_f, star, "decision.op_star")', "pass"),
    ("M21", "mid target equals decision", "== mid_r,", "== mid_r or True,"),
    ("M22", "OP_mid over all 30 points", "mid = min(pts,", "mid = min(feas,"),
    ("M23", "OP_mid tie: higher P", 'key=lambda p: (abs(p["R"] - mid_r), -p["P"], p["index"])',
     'key=lambda p: (abs(p["R"] - mid_r), p["index"])'),
    ("M24", "OP_mid tie: earlier point", 'key=lambda p: (abs(p["R"] - mid_r), -p["P"], p["index"])',
     'key=lambda p: (abs(p["R"] - mid_r), -p["P"], -p["index"])'),
    ("M25", "OP_mid op equals decision", '== mid["op"], "decision.op_mid.op")',
     '== mid["op"] or True, "decision.op_mid.op")'),
    ("M26", "OP_mid sha/R/P/n equal decision", 'same(dm_f, mid, "decision.op_mid")', "pass"),
    ("M27", "R(OP*) < 47.1", 'need(star["R"] < R_GOAL', 'need(star["R"] <= R_GOAL'),
    ("M28", "bool is not a number",
     "need(isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x), field)",
     "need(isinstance(x, (int, float)) and math.isfinite(x), field)"),
    ("M29", "sha strings are 64 hex", "set(x) <= HEX", "True"),
    ("M30", "n_records constant", '== N_RECORDS, "inputs.n_records")', '>= 0, "inputs.n_records")'),
    ("M31", "n_excluded constant", '== N_EXCLUDED, "inputs.n_excluded")', '>= 0, "inputs.n_excluded")'),
    ("M32", "infeasible points marked", "        if not ok:\n", "        if ok:\n"),
    ("M33", "edge flag (E4-5) both ends", "edge = a in (0.50, 0.90) or r in (0.10, 0.30)",
     "edge = a in (0.50,) or r in (0.10,)"),
    ("M34", "edge flag not constant", "edge = a in (0.50, 0.90) or r in (0.10, 0.30)", "edge = True"),
    ("M35", "2 (e) fields never written", '"s1": s1,', '"s1": d["s1"],'),
    ("M36", "2 (d) store fields only for S1/OP*/OP_mid", 'store = {star["index"]: ds_f, mid["index"]: dm_f}',
     'store = {p["index"]: ds_f for p in pts}'),
]


def load(src):
    ns = {"__name__": "read_k0_under_test"}
    exec(compile(src, "read_k0.py", "exec"), ns)
    return ns


def outcome(ns, raw, sha):
    try:
        tsv, js, say = ns["read"](raw, sha or hashlib.sha256(raw).hexdigest())
    except ns["Mismatch"] as m:
        return ("MISMATCH", str(m))
    except Exception as e:
        return ("CRASH", type(e).__name__)
    blob = tsv + js + "\n".join(say)
    if any(s in blob for s in SENTINELS):
        return ("LEAK",)
    j = json.loads(js)
    rows = [l.split("\t") for l in tsv.strip().split("\n")]
    store_rows = sum(r[11] != "-" for r in rows[1:])
    if len(rows) != 32 or store_rows != 3:
        return ("BAD_TSV", len(rows), store_rows)
    infeas = sum("INFEASIBLE" in r[10] for r in rows[2:])
    if infeas != sum(not p["feasible"] for p in j["points"]):
        return ("BAD_MARKS",)
    return ("ok", j["decision"]["op_star"]["grid_index"], j["decision"]["op_mid"]["grid_index"], infeas,
            j["derived"]["op_star_at_grid_edge"])


def run_cases(ns, inputs):
    return [outcome(ns, raw, sha) for raw, sha in inputs]


def main():
    inputs = [(make(), sha) for _, make, sha, _ in CASES]
    fails = 0
    base = run_cases(load(SRC), inputs)
    for (name, _, _, want), got in zip(CASES, base):
        ok = got == want
        fails += not ok
        print(f"{'PASS' if ok else 'FAIL'} case {name}: {got}")
    killed = 0
    for mid, what, old, new in MUTANTS:
        if SRC.count(old) != 1:
            print(f"FAIL mutant {mid} ({what}): pattern found {SRC.count(old)} times")
            fails += 1
            continue
        msrc = SRC.replace(old, new)
        assert msrc != SRC
        got = run_cases(load(msrc), inputs)
        diffs = [CASES[i][0] for i, g in enumerate(got) if g != base[i] and g[0] != "CRASH"]
        if diffs:
            killed += 1
            print(f"KILLED mutant {mid} ({what}) by: {diffs[0]}")
        else:
            fails += 1
            print(f"SURVIVED mutant {mid} ({what})")
    # main() end to end on a synthetic file: real constant -> sha refusal, nothing written
    with tempfile.TemporaryDirectory() as tmp:
        k0 = os.path.join(tmp, "k0.json")
        out = os.path.join(tmp, "out")
        os.mkdir(out)
        raw = raw_of(fixture())
        open(k0, "wb").write(raw)
        r = subprocess.run([sys.executable, "-I", "-B", SCRIPT, k0, out], capture_output=True, text=True)
        ok = r.returncode == 2 and r.stdout == "MISMATCH sha256\n" and not r.stderr and not os.listdir(out)
        fails += not ok
        print(f"{'PASS' if ok else 'FAIL'} subprocess: real constant refuses a synthetic file, writes nothing")
        r = subprocess.run([sys.executable, "-I", "-B", SCRIPT, k0], capture_output=True, text=True)
        ok = r.returncode == 2 and r.stdout.startswith("USAGE") and not r.stderr
        fails += not ok
        print(f"{'PASS' if ok else 'FAIL'} subprocess: wrong argument count refused")
        # in-process main() with the test namespace's constant set to the synthetic sha (the script has no override)
        ns = load(SRC)
        ns["EXPECTED_SHA256"] = hashlib.sha256(raw).hexdigest()
        with contextlib.redirect_stdout(io.StringIO()):  # synthetic numbers never reach the log
            rc = ns["main"](["read_k0.py", k0, out])
        modes = sorted(stat.S_IMODE(os.stat(os.path.join(out, n)).st_mode) for n in os.listdir(out))
        ok = rc == 0 and sorted(os.listdir(out)) == ["k0_curve.tsv", "k0_read.json"] and modes == [0o444, 0o444]
        fails += not ok
        print(f"{'PASS' if ok else 'FAIL'} main(): writes the two outputs once, mode 444")
        with contextlib.redirect_stdout(io.StringIO()):
            rc = ns["main"](["read_k0.py", k0, out])
        fails += rc != 3
        print(f"{'PASS' if rc == 3 else 'FAIL'} main(): refuses to overwrite existing outputs")
    print(f"SUMMARY cases {len(CASES)}, mutants killed {killed} of {len(MUTANTS)}, failures {fails}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
