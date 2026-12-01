"""TONE GO/NO-GO decision (REG_GONOGO.md section 4). Reads only the run's output folder (run/meta.json, run/state.json,
run/shard_*.json with their sha sidecars) and writes decision.json there. One entry guard: anything undefined, NaN,
infinite, empty, missing or duplicated maps to a named terminal state; no positive reading is ever produced from it.

Estimand per size h in {8, 10, 12}: A_k(h) = share of correct six-way decisions under condition k;
R(h) = A_1(h) - A_0(h) (regrouped minus natural), C(h) = A_2(h) - A_0(h) (control minus natural). 99% percentile
interval from a family bootstrap (72 families resampled with replacement, all images of a family together, the same
index matrix for every size and condition: paired), B = 10,000, numpy.random.default_rng(20261206).

Rule (fixed before the run):
  per size: CONTROL_FAIL if |C(h)| > 0.02 (point estimate); else GO_SIZE if the interval of R(h) lies outside
            [-0.05, +0.05] (lower > 0.05 or upper < -0.05); NULL_SIZE if it lies inside [-0.05, +0.05]; else UNSURE_SIZE.
  overall:  NOT_ASSESSABLE if every size is CONTROL_FAIL; else GO if any size is GO_SIZE; CLOSE if all three sizes
            are NULL_SIZE; otherwise EXTEND.
python -I -B decide.py <out/run>          python -I -B decide.py --selftest"""
import collections
import glob
import hashlib
import json
import math
import os
import sys

SIZES, CONDS = (8, 10, 12), (0, 1, 2)
CTRL_TOL, MARGIN = 0.02, 0.05
CHANCE, BAND = 1.0 / 6.0, 0.05      # a size whose natural accuracy is within BAND of chance or of 1 never reads NULL
B, SEED, Q = 10_000, 20261206, (0.005, 0.995)
N_FAMILIES, N_PER_FAMILY = 72, 54            # 3 sizes x 3 fonts x 6 tones
LICENCE = {
    "GO": "Writing a v6 registration around do(grouping) is licensed. No claim about the model is licensed: this is "
          "a development measurement on synthetic rendered stimuli (no dataset, no test set).",
    "CLOSE": "The line closes. One descriptive sentence may be reported: on these synthetic stimuli, regrouping "
             "Qwen2.5-VL-7B's merger input by one patch row changes its net six-way tone accuracy by less than 0.05 "
             "(99% interval) at x-heights 8, 10 and 12 px. Nothing about real text, other sizes or other models.",
    "NOT_ASSESSABLE": "Nothing is licensed: at every size either the control (one whole token row) moved the decision "
                      "by more than 0.02, or the natural accuracy lay within 0.05 of chance (1/6) or of 1, so no "
                      "size could show an effect in both directions.",
    "EXTEND": "A registration of the same measurement on InternVL3-8B may be written, with the same rule. No claim.",
}


class Refused(Exception):
    pass


def _no_constant(c):
    raise Refused("non-finite constant " + c)


def _read(path):
    try:
        txt = open(path, encoding="utf-8").read()
        sha = open(path + ".sha256").read().strip()
    except OSError:
        raise Refused("missing file " + os.path.basename(path))
    if hashlib.sha256(txt.encode("utf-8")).hexdigest() != sha:
        raise Refused("sha sidecar mismatch " + os.path.basename(path))
    try:
        return json.loads(txt, parse_constant=_no_constant)
    except ValueError as e:
        raise Refused("unreadable JSON " + os.path.basename(path) + ": " + str(e)[:80])


def entry_guard(meta, state, recs):
    """Returns the terminal state name, or None when the input is complete and well formed."""
    if not isinstance(state, dict) or state.get("state") != "DONE":
        return "INCOMPLETE_RUN (state " + str(state.get("state") if isinstance(state, dict) else None) + ")"
    if not isinstance(meta, dict):
        return "INPUT_REFUSED (meta is not an object)"
    exp = meta.get("expected_ids")
    dry = bool(meta.get("dry"))
    if not isinstance(exp, list) or not exp or len(set(exp)) != len(exp) or \
            (len(exp) != N_FAMILIES * N_PER_FAMILY and not dry):
        return "INPUT_REFUSED (expected id list)"
    seen = collections.Counter()
    for r in recs:
        if not isinstance(r, dict):
            return "INPUT_REFUSED (record type)"
        sc = r.get("scores")
        if not (isinstance(sc, list) and len(sc) == 6 and all(isinstance(x, (int, float)) and not isinstance(x, bool)
                                                              and math.isfinite(x) for x in sc)):
            return "INPUT_REFUSED (scores)"
        if r.get("cond") not in CONDS or r.get("h") not in SIZES or not isinstance(r.get("family"), str) or \
                r.get("tone") not in range(6):
            return "INPUT_REFUSED (fields)"
        if not isinstance(r.get("id"), str) or \
                r["id"].split("|")[1:5] != [r["family"], str(r["tone"]), str(r.get("font")), str(r["h"])]:
            return "INPUT_REFUSED (record fields disagree with its id)"
        pred = max(range(6), key=lambda i: sc[i])
        if r.get("pred") != pred or r.get("correct") is not (pred == r["tone"]):
            return "INPUT_REFUSED (pred or correct inconsistent with scores)"
        seen[(r.get("id"), r["cond"])] += 1
    if any(v != 1 for v in seen.values()):
        return "INPUT_REFUSED (duplicate record)"
    want = {(i, k) for i in exp for k in CONDS}
    if set(seen) != want:
        return f"INCOMPLETE_RUN ({len(want - set(seen))} records missing, {len(set(seen) - want)} unexpected)"
    fams = {r["family"] for r in recs}
    if len(fams) != N_FAMILIES and not dry:
        return "INPUT_REFUSED (family count)"
    return None


def estimate(recs):
    import numpy as np
    fams = sorted({r["family"] for r in recs})
    fi = {b: i for i, b in enumerate(fams)}
    S = np.zeros((len(fams), len(SIZES), len(CONDS)))          # correct counts per family x size x cond
    N = np.zeros((len(fams), len(SIZES), len(CONDS)))
    for r in recs:
        f, s, k = fi[r["family"]], SIZES.index(r["h"]), r["cond"]
        S[f, s, k] += r["correct"]
        N[f, s, k] += 1
    rng = np.random.default_rng(SEED)
    idx = rng.integers(0, len(fams), size=(B, len(fams)))
    W = np.zeros((B, len(fams)))
    np.add.at(W, (np.repeat(np.arange(B), len(fams)), idx.ravel()), 1.0)    # counts of each family per replicate
    A = S.sum(0) / N.sum(0)                                                  # (size, cond)
    Ab = np.einsum("bf,fsk->bsk", W, S) / np.einsum("bf,fsk->bsk", W, N)
    pred = {(r["id"], r["cond"]): r["pred"] for r in recs}
    size_of = {r["id"]: r["h"] for r in recs}
    flips = {h: {k: [pred[(i, k)] != pred[(i, 0)] for i in size_of if size_of[i] == h] for k in (1, 2)} for h in SIZES}
    out = {}
    for si, h in enumerate(SIZES):
        R, C = A[si, 1] - A[si, 0], A[si, 2] - A[si, 0]
        Rb = Ab[:, si, 1] - Ab[:, si, 0]
        Cb = Ab[:, si, 2] - Ab[:, si, 0]
        if not (np.isfinite(Rb).all() and np.isfinite(Cb).all()):
            raise Refused("undefined bootstrap replicate")
        out[h] = {"A_natural": float(A[si, 0]), "A_regrouped": float(A[si, 1]), "A_control": float(A[si, 2]),
                  "R": float(R), "R_ci": [float(np.quantile(Rb, Q[0])), float(np.quantile(Rb, Q[1]))],
                  "C": float(C), "C_ci": [float(np.quantile(Cb, Q[0])), float(np.quantile(Cb, Q[1]))],
                  "flip_rate_regrouped": float(np.mean(flips[h][1])), "flip_rate_control": float(np.mean(flips[h][2])),
                  "n_images_per_condition": int(N[:, si, 0].sum())}
    return out


def size_state(e):
    if abs(e["C"]) > CTRL_TOL:
        return "CONTROL_FAIL"
    lo, hi = e["R_ci"]
    if lo > MARGIN or hi < -MARGIN:
        return "GO_SIZE"
    if not (CHANCE + BAND < e["A_natural"] < 1.0 - BAND):
        return "FLOOR_OR_CEILING"
    if lo >= -MARGIN and hi <= MARGIN:
        return "NULL_SIZE"
    return "UNSURE_SIZE"


def overall(states):
    if all(s in ("CONTROL_FAIL", "FLOOR_OR_CEILING") for s in states.values()):
        return "NOT_ASSESSABLE"
    if any(s == "GO_SIZE" for s in states.values()):
        return "GO"
    if all(s == "NULL_SIZE" for s in states.values()) and len(states) == len(SIZES):
        return "CLOSE"
    return "EXTEND"


def decide_dir(rdir):
    res = {"terminal_state": None, "outcome": None, "licence": None, "per_size": None,
           "decide_sha256": hashlib.sha256(open(os.path.abspath(__file__), "rb").read()).hexdigest()}
    try:
        meta = _read(os.path.join(rdir, "meta.json"))
        state = _read(os.path.join(rdir, "state.json"))
        res["invocations"] = _read(os.path.join(rdir, "invocations.json"))
        recs = []
        for p in sorted(glob.glob(os.path.join(rdir, "shard_*.json"))):
            part = _read(p)
            if not isinstance(part, list):
                raise Refused("shard is not a list")
            recs += part
        term = entry_guard(meta, state, recs)
        if term is None and meta.get("dry"):
            term = "DRY_RUN (laptop dry run: no licence)"
            est = estimate(recs)
        elif term is None:
            est = estimate(recs)
        else:
            est = None
        if est is not None:
            st = {h: size_state(e) for h, e in est.items()}
            res["per_size"] = {str(h): dict(e, state=st[h]) for h, e in est.items()}
            res["outcome"] = overall(st)
        if term is not None:
            res["terminal_state"] = term
        else:
            res["terminal_state"] = "DECIDED"
            res["licence"] = LICENCE[res["outcome"]]
    except Refused as e:
        res["terminal_state"] = "INPUT_REFUSED (" + str(e) + ")"
        res["outcome"] = None
    if res["terminal_state"] != "DECIDED":
        res["licence"] = "Nothing is licensed."
        if not (res["terminal_state"] or "").startswith("DRY_RUN"):
            res["outcome"] = None
    return res


def _selftest():
    import random
    import tempfile
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from gonogo import write_json

    def world(r1, r2, base=0.6, seed=1):
        """Synthetic records: natural accuracy base; regrouped flips correct to wrong with prob r1 (negative R) or wrong
        to right; control likewise with r2. Signed r: positive raises accuracy."""
        rnd = random.Random(seed)
        recs, ids = [], []
        for f in range(N_FAMILIES):
            for h in SIZES:
                for fn in range(3):
                    for t in range(6):
                        iid = f"VI|F{f}|{t}|{fn}|{h}"
                        ids.append(iid)
                        c0 = rnd.random() < base
                        for k, r in ((0, 0.0), (1, r1[h] if isinstance(r1, dict) else r1), (2, r2)):
                            c = c0
                            if r > 0 and not c0 and rnd.random() < r / (1 - base):
                                c = True
                            if r < 0 and c0 and rnd.random() < -r / base:
                                c = False
                            sc = [0.0] * 6
                            pred = t if c else (t + 1) % 6
                            sc[pred] = 1.0
                            recs.append({"id": iid, "family": f"F{f}", "tone": t, "font": str(fn), "h": h, "cond": k,
                                         "scores": sc, "pred": pred, "correct": c})
        return ids, recs

    def write(d, ids, recs, state="DONE", dry=False):
        write_json(os.path.join(d, "meta.json"), {"expected_ids": ids, "dry": dry})
        write_json(os.path.join(d, "state.json"), {"state": state})
        write_json(os.path.join(d, "invocations.json"), [{"started": 0.0, "prior_state": None, "shards_present": 0}])
        for i in range(0, len(recs), 2000):
            write_json(os.path.join(d, f"shard_{i // 2000:02d}.json"), recs[i:i + 2000])

    cases = [("GO", (-0.20, 0.0), "GO"), ("CLOSE", (0.0, 0.0), "CLOSE"), ("EXTEND", (-0.04, 0.0), "EXTEND"),
             ("control fails", (-0.20, -0.10), "NOT_ASSESSABLE")]
    got = {}
    for name, (r1, r2), want in cases:
        with tempfile.TemporaryDirectory() as d:
            ids, recs = world(r1, r2)
            write(d, ids, recs)
            o = decide_dir(d)
            got[name] = o
            assert o["terminal_state"] == "DECIDED" and o["outcome"] == want, (name, o)
    assert all(v["state"] == "CONTROL_FAIL" for v in got["control fails"]["per_size"].values())
    for base, name in ((1.0 / 6.0, "floor"), (0.99, "ceiling")):
        with tempfile.TemporaryDirectory() as d:
            ids, recs = world(0.0, 0.0, base=base)
            write(d, ids, recs)
            o = decide_dir(d)
            assert o["outcome"] == "NOT_ASSESSABLE" and all(
                v["state"] == "FLOOR_OR_CEILING" for v in o["per_size"].values()), (name, o)
    # terminal states from defective input
    bad = {}
    with tempfile.TemporaryDirectory() as d:
        ids, recs = world(0.0, 0.0)
        write(d, ids, recs, state="S_CRASH")
        bad["crash"] = decide_dir(d)["terminal_state"]
    with tempfile.TemporaryDirectory() as d:
        write(d, ids, recs[:-1])
        bad["missing record"] = decide_dir(d)["terminal_state"]
    with tempfile.TemporaryDirectory() as d:
        write(d, ids, recs + recs[:1])
        bad["duplicate"] = decide_dir(d)["terminal_state"]
    with tempfile.TemporaryDirectory() as d:
        write(d, ids, recs)
        p = os.path.join(d, "shard_00.json")
        txt = open(p).read().replace('"scores": [1.0', '"scores": [NaN', 1)
        open(p, "w").write(txt)
        open(p + ".sha256", "w").write(hashlib.sha256(txt.encode()).hexdigest() + "\n")
        bad["NaN"] = decide_dir(d)["terminal_state"]
    with tempfile.TemporaryDirectory() as d:
        write(d, ids, recs)
        open(os.path.join(d, "shard_01.json"), "a").write(" ")
        bad["edited shard"] = decide_dir(d)["terminal_state"]
    with tempfile.TemporaryDirectory() as d:
        bad["empty folder"] = decide_dir(d)["terminal_state"]
    with tempfile.TemporaryDirectory() as d:
        write(d, ids, recs)
        write_json(os.path.join(d, "meta.json"), [ids])
        bad["meta not an object"] = decide_dir(d)["terminal_state"]
    with tempfile.TemporaryDirectory() as d:
        r3 = [dict(r) for r in recs]
        r3[0]["h"] = 12 if r3[0]["h"] != 12 else 8
        write(d, ids, r3)
        bad["size relabelled"] = decide_dir(d)["terminal_state"]
    with tempfile.TemporaryDirectory() as d:
        r2 = [dict(r) for r in recs]
        r2[0]["correct"] = not r2[0]["correct"]
        write(d, ids, r2)
        bad["inconsistent correct"] = decide_dir(d)["terminal_state"]
    with tempfile.TemporaryDirectory() as d:
        write(d, ids, recs, dry=True)
        o = decide_dir(d)
        bad["dry"] = o["terminal_state"]
        assert o["licence"] == "Nothing is licensed."
    for k, v in bad.items():
        assert v != "DECIDED" and v is not None, (k, v)
    # mutants of the rule that the truth table must kill
    killed = []
    global size_state, overall, CTRL_TOL
    real_ss, real_ov = size_state, overall
    mutants = {
        "one-sided GO": lambda e: "CONTROL_FAIL" if abs(e["C"]) > CTRL_TOL else (
            "GO_SIZE" if e["R_ci"][0] > MARGIN else
            "NULL_SIZE" if e["R_ci"][0] >= -MARGIN and e["R_ci"][1] <= MARGIN else "UNSURE_SIZE"),
        "control not checked": lambda e: real_ss(dict(e, C=0.0)),
        "point estimate instead of interval": lambda e: "CONTROL_FAIL" if abs(e["C"]) > CTRL_TOL else (
            "GO_SIZE" if abs(e["R"]) > MARGIN else "NULL_SIZE"),
    }
    for name, m in mutants.items():
        size_state = m
        try:
            for case, (r1, r2), want in cases:
                with tempfile.TemporaryDirectory() as d:
                    ids, recs = world(r1, r2)
                    write(d, ids, recs)
                    if decide_dir(d)["outcome"] != want:
                        killed.append(name)
                        break
        finally:
            size_state = real_ss
    overall = lambda st: "CLOSE" if sum(s == "NULL_SIZE" for s in st.values()) >= 2 else real_ov(st)
    try:
        with tempfile.TemporaryDirectory() as d:
            ids, recs = world({8: -0.04, 10: 0.0, 12: 0.0}, 0.0)
            write(d, ids, recs)
            if decide_dir(d)["outcome"] != "EXTEND":
                killed.append("CLOSE on two of three sizes")
    finally:
        overall = real_ov
    want_killed = set(mutants) | {"CLOSE on two of three sizes"}
    assert set(killed) == want_killed, want_killed - set(killed)
    print("decide selftest PASS:", {k: (v["outcome"], {h: s["state"] for h, s in v["per_size"].items()})
                                     for k, v in got.items()}, "| terminal states:", bad,
          f"| mutants killed {len(killed)}/{len(want_killed)}")


if __name__ == "__main__":
    if sys.argv[1] == "--selftest":
        _selftest()
    else:
        d = sys.argv[1]
        res = decide_dir(d)
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from gonogo import write_json
        write_json(os.path.join(d, "decision.json"), res)
        print(json.dumps(res, indent=1, ensure_ascii=False))
