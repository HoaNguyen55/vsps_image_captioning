"""K0 result reader under ruling CC-560 (ruling 2; W1). Standard library only.

Usage: python3 -I -B read_k0.py K0_JSON OUT_DIR

Reads exactly one input file (K0_JSON, P1's k0.json). Before anything is written it checks the sha256 and
every fail-closed condition of ruling 2 (c); on any failure it prints "MISMATCH <field>" and exits 2 with no
file written. It reads only the fields of ruling 2 (d): never states, uncap or elapsed_s of any entry. On
success it writes OUT_DIR/k0_curve.tsv and OUT_DIR/k0_read.json once, mode 444, and prints the 2 (d) headline.
The expected sha256 is a constant with no override.
"""
import hashlib
import json
import math
import os
import sys

EXPECTED_SHA256 = "22517b190da56c6674678ea1c80e2776e2099e2d75d444fc215a3ab61edc506f"
R_GOAL = 47.1
FLOOR_DROP = 2.0
FAIL_REASON = "R_sup(OP*) < 47.1"
N_RECORDS, N_EXCLUDED = 3752, 17  # B64 record (OPS-1128fz)
TAU_ACC = (0.50, 0.60, 0.70, 0.80, 0.90)
TAU_REJ = (0.10, 0.20, 0.30)
FAMILY_SETS = (("vintern",), ("vintern", "internvl3"))
GRID = [(a, r, f) for f in FAMILY_SETS for a in TAU_ACC for r in TAU_REJ]  # verify.grid() order
OUT_NAMES = ("k0_curve.tsv", "k0_read.json")
HEX = set("0123456789abcdef")


class Mismatch(Exception):
    pass


def need(cond, field):
    if not cond:
        raise Mismatch(field)


def _finite_float(s):
    v = float(s)
    need(math.isfinite(v), "non-finite number")
    return v


def _no_constant(s):
    raise Mismatch("non-finite number")


def _no_dup(pairs):
    need(len({k for k, _ in pairs}) == len(pairs), "duplicate key")
    return dict(pairs)


def num(x, field):
    need(isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x), field)
    return x


def count(x, field):
    need(isinstance(x, int) and not isinstance(x, bool) and x >= 0, field)
    return x


def sha(x, field):
    need(isinstance(x, str) and len(x) == 64 and set(x) <= HEX, field)
    return x


def obj(d, key, field):
    need(isinstance(d, dict) and key in d, field)
    return d[key]


def op_of(x, field):
    need(isinstance(x, list) and len(x) == 3, field)
    a, r, f = x
    need(isinstance(f, list) and all(isinstance(s, str) for s in f), field)
    return (num(a, field), num(r, field), tuple(f))


def point_fields(p, field, with_store):
    """The 2 (d) fields of one entry; with_store adds rows and mean_budget (S1, OP*, OP_mid only)."""
    out = {k: num(obj(p, k, f"{field}.{k}"), f"{field}.{k}") for k in ("R", "P")}
    out["n"] = count(obj(p, "n", f"{field}.n"), f"{field}.n")
    out["sft_sha256"] = sha(obj(p, "sft_sha256", f"{field}.sft_sha256"), f"{field}.sft_sha256")
    if with_store:
        out["rows"] = count(obj(p, "rows", f"{field}.rows"), f"{field}.rows")
        out["mean_budget"] = num(obj(p, "mean_budget", f"{field}.mean_budget"), f"{field}.mean_budget")
    return out


def same(a, b, field):
    for k in ("R", "P", "n", "sft_sha256"):
        need(a[k] == b[k], f"{field}.{k}")


def read(raw, want_sha):
    """raw bytes of k0.json -> (tsv text, json text, stdout lines); raises Mismatch(field)."""
    need(hashlib.sha256(raw).hexdigest() == want_sha, "sha256")
    try:
        d = json.loads(raw.decode("utf-8"), parse_float=_finite_float, parse_constant=_no_constant,
                       object_pairs_hook=_no_dup)
    except Mismatch:
        raise
    except Exception:
        raise Mismatch("json") from None
    need(isinstance(d, dict), "top")
    need(obj(d, "complete", "complete") is True, "complete")
    sk = obj(d, "skipped", "skipped")
    need(isinstance(sk, list) and len(sk) == 0, "skipped")
    need(obj(d, "preview_no_verdict", "preview_no_verdict") is None, "preview_no_verdict")

    inp = obj(d, "inputs", "inputs")
    need(count(obj(inp, "n_records", "inputs.n_records"), "inputs.n_records") == N_RECORDS, "inputs.n_records")
    need(count(obj(inp, "n_excluded", "inputs.n_excluded"), "inputs.n_excluded") == N_EXCLUDED, "inputs.n_excluded")
    ex_sha = sha(obj(inp, "exclude_sha256", "inputs.exclude_sha256"), "inputs.exclude_sha256")
    tabs = obj(inp, "tables", "inputs.tables")
    need(isinstance(tabs, dict) and tabs, "inputs.tables")
    tables = {}
    for fam, shas in tabs.items():
        need(fam in ("vintern", "internvl3") and isinstance(shas, list) and shas, "inputs.tables")
        tables[fam] = [sha(s, "inputs.tables") for s in shas]

    s1 = point_fields(obj(d, "s1", "s1"), "s1", True)
    pts_raw = obj(d, "points", "points")
    need(isinstance(pts_raw, list) and len(pts_raw) == len(GRID), "points")
    pts = []
    for i, p in enumerate(pts_raw):
        op = op_of(obj(p, "op", f"points[{i}].op"), f"points[{i}].op")
        need(op == GRID[i], f"points[{i}].op")
        pts.append({"index": i, "op": op, **point_fields(p, f"points[{i}]", False)})

    dec = obj(d, "decision", "decision")
    need(obj(dec, "pass", "decision.pass") is False, "decision.pass")
    need(obj(dec, "reason", "decision.reason") == FAIL_REASON, "decision.reason")
    floor = s1["P"] - FLOOR_DROP
    need(num(obj(dec, "P_floor", "decision.P_floor"), "decision.P_floor") == floor, "decision.P_floor")
    feas = [p for p in pts if p["P"] >= floor]
    need(feas, "decision.op_star")
    star = max(feas, key=lambda p: (p["R"], p["P"], -p["index"]))
    ds = obj(dec, "op_star", "decision.op_star")
    need(op_of(obj(ds, "op", "decision.op_star.op"), "decision.op_star.op") == star["op"], "decision.op_star.op")
    ds_f = point_fields(ds, "decision.op_star", True)
    same(ds_f, star, "decision.op_star")
    mid_r = (s1["R"] + star["R"]) / 2
    need(num(obj(dec, "mid_target_R", "decision.mid_target_R"), "decision.mid_target_R") == mid_r,
         "decision.mid_target_R")
    mid = min(pts, key=lambda p: (abs(p["R"] - mid_r), -p["P"], p["index"]))
    dm = obj(dec, "op_mid", "decision.op_mid")
    need(op_of(obj(dm, "op", "decision.op_mid.op"), "decision.op_mid.op") == mid["op"], "decision.op_mid.op")
    dm_f = point_fields(dm, "decision.op_mid", True)
    same(dm_f, mid, "decision.op_mid")
    need(star["R"] < R_GOAL, "R_sup(OP*) < 47.1")

    shortfall = R_GOAL - star["R"]
    a, r, _ = star["op"]
    edge = a in (0.50, 0.90) or r in (0.10, 0.30)

    def fams(op):
        return "+".join(op[2])

    store = {star["index"]: ds_f, mid["index"]: dm_f}
    head = ["row", "grid_index", "tau_acc", "tau_rej", "families", "R_sup", "P_sup", "n", "sft_sha256",
            "feasible", "role", "rows", "mean_budget"]
    lines = ["\t".join(head),
             "\t".join(["S1", "-", "-", "-", "-", repr(s1["R"]), repr(s1["P"]), str(s1["n"]), s1["sft_sha256"],
                        "-", "S1 (OP_strict, P_floor reference)", str(s1["rows"]), repr(s1["mean_budget"])])]
    for p in pts:
        roles = [n for n, q in (("OP*", star), ("OP_mid", mid)) if q["index"] == p["index"]]
        ok = p["P"] >= floor
        if not ok:
            roles.append("INFEASIBLE (P_sup < P_floor)")
        st = store.get(p["index"])
        lines.append("\t".join([f"p{p['index']:02d}", str(p["index"]), repr(p["op"][0]), repr(p["op"][1]),
                                fams(p["op"]), repr(p["R"]), repr(p["P"]), str(p["n"]), p["sft_sha256"],
                                "yes" if ok else "no", "; ".join(roles) or "-",
                                str(st["rows"]) if st else "-", repr(st["mean_budget"]) if st else "-"]))
    tsv = "\n".join(lines) + "\n"

    def entry(p, f):
        return {"grid_index": p["index"], "tau_acc": p["op"][0], "tau_rej": p["op"][1], "families": list(p["op"][2]),
                **{k: f[k] for k in ("R", "P", "n", "rows", "mean_budget", "sft_sha256")}}

    out = {
        "reader": "read_k0.py under CC-560 ruling 2; every 2 (c) check held",
        "k0_sha256": want_sha,
        "inputs": {"n_records": N_RECORDS, "n_excluded": N_EXCLUDED, "exclude_sha256": ex_sha, "tables": tables},
        "s1": s1,
        "points": [{"grid_index": p["index"], "tau_acc": p["op"][0], "tau_rej": p["op"][1],
                    "families": list(p["op"][2]), "R": p["R"], "P": p["P"], "n": p["n"],
                    "sft_sha256": p["sft_sha256"], "feasible": p["P"] >= floor} for p in pts],
        "decision": {"P_floor": floor, "op_star": entry(star, ds_f), "op_mid": entry(mid, dm_f),
                     "mid_target_R": mid_r, "pass": False, "reason": FAIL_REASON},
        "derived": {"shortfall_47.1_minus_R_op_star": shortfall, "op_star_at_grid_edge": edge,
                    "n_feasible": len(feas)},
    }
    js = json.dumps(out, indent=1, allow_nan=False) + "\n"
    say = [
        "K0 READ: every fail-closed check of CC-560 ruling 2 (c) held",
        f"K0: FAIL by the registered rule R_sup(OP*) >= 47.1 (decision.pass False; reason {FAIL_REASON})",
        f"P_floor {floor!r} (S1 P_sup {s1['P']!r} - 2.0); feasible points {len(feas)} of {len(pts)}",
        f"OP* grid index {star['index']} op [{a!r}, {r!r}, {fams(star['op'])}] R_sup {star['R']!r} "
        f"P_sup {star['P']!r}; shortfall 47.1 - R_sup(OP*) = {shortfall!r}; at grid edge: {edge}",
        f"OP_mid grid index {mid['index']} R_sup {mid['R']!r} P_sup {mid['P']!r}; mid target {mid_r!r}",
    ]
    return tsv, js, say


def main(argv):
    if len(argv) != 3:
        print("USAGE read_k0.py K0_JSON OUT_DIR")
        return 2
    src, out_dir = argv[1], argv[2]
    try:
        with open(src, "rb") as fh:
            raw = fh.read()
        tsv, js, say = read(raw, EXPECTED_SHA256)
    except Mismatch as m:
        print(f"MISMATCH {m}")
        return 2
    except Exception:
        print("MISMATCH input")
        return 2
    if not os.path.isdir(out_dir) or any(os.path.lexists(os.path.join(out_dir, n)) for n in OUT_NAMES):
        print("REFUSED output folder missing or outputs already exist")
        return 3
    for name, text in zip(OUT_NAMES, (tsv, js)):
        data = text.encode("utf-8")
        try:
            fd = os.open(os.path.join(out_dir, name), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o444)
            with os.fdopen(fd, "wb") as fh:
                fh.write(data)
        except OSError:
            print(f"ERROR writing {name}")
            return 4
        say.append(f"wrote {name} sha256 {hashlib.sha256(data).hexdigest()}")
    print("\n".join(say))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
