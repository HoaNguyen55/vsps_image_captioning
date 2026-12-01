"""CC-589: own recomputation of the registered decision from the shard records. Imports nothing of decide.py/gonogo.py;
does not open decision.json. Exact integer counts (no float accumulation), per-replicate take(), own quantile.
usage: python3 -I -B recompute.py <result>/out/run <package> [--demo]"""
import hashlib, json, math, sys
from fractions import Fraction
from pathlib import Path
import numpy as np


def load(p):
    b = p.read_bytes()
    assert hashlib.sha256(b).hexdigest() == Path(str(p) + ".sha256").read_text().strip(), p.name
    def no(c): raise ValueError(c)
    return json.loads(b.decode("utf-8"), parse_constant=no)


def q_linear(v, q):                      # order statistics with linear interpolation, written out
    s = np.sort(v); t = q * (len(s) - 1); lo = int(math.floor(t)); hi = min(lo + 1, len(s) - 1)
    return float(s[lo] + (s[hi] - s[lo]) * (t - lo))


def boot(cnt, n):                         # cnt[family, size, cond] integer correct counts, n images per cell
    F = cnt.shape[0]
    idx = np.random.default_rng(20261206).integers(0, F, size=(10_000, F))
    return np.stack([cnt[i].sum(0) for i in idx]) / (n * F)


def state(A0, C, lo, hi):
    if abs(C) > Fraction(1, 50): return "CONTROL_FAIL"
    if lo > 0.05 or hi < -0.05: return "GO_SIZE"
    if A0 <= Fraction(1, 6) + Fraction(1, 20) or A0 >= Fraction(95, 100): return "FLOOR_OR_CEILING"
    return "NULL_SIZE" if lo >= -0.05 and hi <= 0.05 else "UNSURE_SIZE"


def overall(st):
    if all(s in ("CONTROL_FAIL", "FLOOR_OR_CEILING") for s in st): return "NOT_ASSESSABLE"
    if "GO_SIZE" in st: return "GO"
    return "CLOSE" if st == ["NULL_SIZE"] * 3 else "EXTEND"


def demo():
    f = Fraction
    assert state(f(1, 2), f(21, 1000), .1, .2) == "CONTROL_FAIL" and state(f(1, 2), f(1, 50), .1, .2) == "GO_SIZE"
    assert state(f(1, 2), f(0), -.2, -.051) == "GO_SIZE" and state(f(19, 20), f(0), 0, 0) == "FLOOR_OR_CEILING"
    assert state(f(1, 2), f(0), -.05, .05) == "NULL_SIZE" and state(f(1, 2), f(0), -.06, .05) == "UNSURE_SIZE"
    assert overall(["CONTROL_FAIL"] * 3) == "NOT_ASSESSABLE" and overall(["CONTROL_FAIL", "GO_SIZE", "NULL_SIZE"]) == "GO"
    assert overall(["NULL_SIZE"] * 3) == "CLOSE" and overall(["NULL_SIZE", "NULL_SIZE", "CONTROL_FAIL"]) == "EXTEND"
    v = np.random.default_rng(0).random(10_000)
    assert abs(q_linear(v, .005) - np.quantile(v, .005)) < 1e-15
    print("demo ok")


def main(run, pkg):
    run, pkg = Path(run), Path(pkg)
    rows = [l.split("\t") for l in (pkg / "stimuli/manifest_gonogo.tsv").read_text("utf-8").splitlines()[1:]]
    col = {c: i for i, c in enumerate(rows[0])}
    man = {r[col["id"]]: (r[col["family"]], int(r[col["tone"]]), r[col["font"]], int(r[col["h"]])) for r in rows[1:]}
    meta = load(run / "meta.json"); st = load(run / "state.json")
    assert len(man) == 3888 and meta["expected_ids"] == sorted(man) and st["state"] == "DONE" and not meta["dry"]
    rec, ties, shard_fam = {}, 0, []
    files = sorted(run.glob("shard_*.json"))
    assert [p.name for p in files] == [f"shard_{i:02d}.json" for i in range(72)]
    for p in files:
        part = load(p); assert len(part) == 162
        fam = {r["family"] for r in part}; assert len(fam) == 1; shard_fam += fam
        for r in part:
            key = (r["id"], r["cond"]); assert key not in rec and r["cond"] in (0, 1, 2)
            assert (r["family"], r["tone"], r["font"], r["h"]) == man[r["id"]]
            s = r["scores"]; assert len(s) == 6 and all(type(x) is float and math.isfinite(x) for x in s)
            best = max(s); ties += s.count(best) > 1
            assert r["pred"] == s.index(best) and r["correct"] is (s.index(best) == r["tone"])
            assert max(s) < 1e-4, "log-probability above 0"
            rec[key] = s.index(best)
    assert len(rec) == 3888 * 3 and len(set(shard_fam)) == 72
    import random
    order = sorted(set(shard_fam)); random.Random(20261205).shuffle(order); assert order == shard_fam
    fams = sorted(set(shard_fam)); fi = {f: i for i, f in enumerate(fams)}
    cnt = np.zeros((72, 3, 3), dtype=np.int64); n = np.zeros((72, 3), dtype=np.int64)
    for (i, k), p in rec.items():
        f, t, _, h = man[i]; cnt[fi[f], (8, 10, 12).index(h), k] += int(p == t); n[fi[f], (8, 10, 12).index(h)] += k == 0
    assert (n == 18).all()
    b = boot(cnt, 18); out = {}
    for s, h in enumerate((8, 10, 12)):
        c = [int(x) for x in cnt[:, s].sum(0)]
        A = [Fraction(x, 1296) for x in c]; R, C = A[1] - A[0], A[2] - A[0]
        rb, cb = b[:, s, 1] - b[:, s, 0], b[:, s, 2] - b[:, s, 0]
        rci, cci = [q_linear(rb, .005), q_linear(rb, .995)], [q_linear(cb, .005), q_linear(cb, .995)]
        ids = [i for i in man if man[i][3] == h]
        fl = [sum(rec[i, k] != rec[i, 0] for i in ids) for k in (1, 2)]
        out[str(h)] = {"correct_counts_k0_k1_k2": c, "A_natural": float(A[0]), "A_regrouped": float(A[1]),
                       "A_control": float(A[2]), "R": float(R), "R_ci": rci, "C": float(C), "C_ci": cci,
                       "flips_k1_k2": fl, "flip_rate_regrouped": fl[0] / 1296, "flip_rate_control": fl[1] / 1296,
                       "n_images_per_condition": len(ids), "state": state(A[0], C, *rci)}
    res = {"per_size": out, "outcome": overall([out[str(h)]["state"] for h in (8, 10, 12)]),
           "records": len(rec), "top_score_ties": ties}
    print(json.dumps(res, indent=1))


demo() if "--demo" in sys.argv else main(sys.argv[1], sys.argv[2])
