"""Mutation check of the TH T1-only package: each mutant edits a COPY of this folder; the copy's test_th.py must
report a wrong outcome (a FAIL line, i.e. an AssertionError). A mutant that only crashes the suite (CRASH lines and
no FAIL) is NOT counted as killed. K* = the mutants of CC-560 ruling 3 (c); R* = one per rule this package
implements. Equivalent mutants (not run) are listed in MUTANTS.txt with reasons.

    $PY -I -B th_mutants.py      exit 0 iff every mutant is killed and every site occurs exactly once
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent

MUTANTS = [
    # CC-560 ruling 3 (c)
    ("K01 strata edge 0.50 -> 0.55", "th.py", '"freq" if 2 * cum <= tot', '"freq" if 20 * cum <= 11 * tot'),
    ("K02 strata edge 0.80 -> 0.75", "th.py", '"mid" if 5 * cum <= 4 * tot', '"mid" if 4 * cum <= 3 * tot'),
    ("K03 straddle class to the higher-frequency stratum", "th.py",
     'out[c] = "freq" if 2 * cum <= tot else "mid" if 5 * cum <= 4 * tot else "rare"',
     'prev = cum - n_c[c]\n        out[c] = "freq" if 2 * prev < tot else "mid" if 5 * prev < 4 * tot else "rare"'),
    ("K04 pool taken before person_uncap", "th_driver.py", "    return unc, ok\n", "    return recs, ok\n"),
    ("K05 records not resampled", "th.py", "s = {k: v[idx].sum(axis=1) for k, v in c.items()}",
     "s = {k: v[np.arange(idx.shape[1])[None, :].repeat(idx.shape[0], 0)].sum(axis=1) for k, v in c.items()}"),
    ("K06 TH written as family T", "th.py", '"name": "TH"', '"name": "T"'),
    ("K07 output written into the k0 record folder", "th_driver.py", "out_dir = Path(a.out)",
     'out_dir = Path(a.k0).parent / "th"'),
    ("K08 output named as a registered record (k1.json)", "th_driver.py", 'OUT_NAME = "th_t1.json"', 'OUT_NAME = "k1.json"'),
    ("K09 floor 200 -> 199", "th.py", "FLOOR_RARE = 200 ", "FLOOR_RARE = 199 "),
    ("K10 floor 200 -> 201", "th.py", "FLOOR_RARE = 200 ", "FLOOR_RARE = 201 "),
    # own rules
    ("R01 k0 sha not checked", "th_driver.py", "if sha_file(a.k0) != a.k0_sha:", "if False:"),
    ("R02 rebuilt store sha not compared", "th_driver.py", 'ok = rc["store"].store_sha(rows) == want and', "ok = True and"),
    ("R03 sft.jsonl file sha not compared", "th_driver.py", " and path.is_file() and sha_file(path) == want", ""),
    ("R04 OP* null read as the floor cause", "th_driver.py", "        cause = th.NA_OPSTAR\n", "        cause = th.NA_FLOOR\n"),
    ("R05 OP* rule dropped in the status rule", "th.py", "    if not op_star_ok:\n        return NA_OPSTAR",
     "    if False:\n        return NA_OPSTAR"),
    ("R06 undefined limit 10 % -> 20 %", "th.py", "UNDEF_MAX = 0.10 ", "UNDEF_MAX = 0.20 "),
    ("R07 undefined limit inclusive", "th.py", "n_undefined > UNDEF_MAX * b", "n_undefined >= UNDEF_MAX * b"),
    ("R08 driver ignores undefined replicates", "th_driver.py",
     'cause = th.t1_status(True, True, floor, True, iv["n_undefined"])', "cause = th.t1_status(True, True, floor, True, None)"),
    ("R09 tie by class name, not lexicon order", "th.py", "key=lambda c: (-n_c[c], pos[c])", "key=lambda c: (-n_c[c], c)"),
    ("R10 V = not_rejected stage", "th.py", 'V.append(mentions(st["supported"], objects_in))',
     'V.append(mentions(st["not_rejected"], objects_in))'),
    ("R11 psi = mean of per-record ratios", "th.py", "return float(np.sum(num)) / d if d else",
     "return float(np.mean(np.asarray(num) / np.maximum(np.asarray(den), 1))) if d else"),
    ("R12 Holm over T1 alone", "th.py", '"holm_adjusted": holm(p),', '"holm_adjusted": {**holm({"T1": p["T1"]}), "T2": 1.0, "T3": 1.0},'),
    ("R13 NOT ASSESSABLE T1 enters with p = 0", "th.py", '"T1": 1.0 if p_t1 is None', '"T1": 0.0 if p_t1 is None'),
    ("R14 seed changed", "th.py", "B, SEED = 10_000, 20261130", "B, SEED = 10_000, 20261127"),
    ("R15 B changed", "th.py", "B, SEED = 10_000, 20261130", "B, SEED = 9_999, 20261130"),
    ("R16 SUPPORTED at lower bound = 0", "th.py", "if lo > MARGIN:", "if lo >= MARGIN:"),
    ("R17 REFUTED at upper bound = 0", "th.py", "if hi < MARGIN:", "if hi <= MARGIN:"),
    ("R18 read not refused", "th_driver.py", 'if argv[:1] in (["theta"], ["read"]):', 'if argv[:1] in (["theta"],):'),
    ("R19 output overwritable", "th_driver.py", "os.O_WRONLY | os.O_CREAT | os.O_EXCL", "os.O_WRONLY | os.O_CREAT | os.O_TRUNC"),
    ("R20 output mode 0644", "th_driver.py", "os.chmod(p, 0o444)", "os.chmod(p, 0o644)"),
    ("R21 table shas not checked", "th_driver.py",
     'if {f: [sha_file(p) for p in ps] for f, ps in spec.items()} != inp["tables"]:', "if False:"),
    ("R22 record counts not checked", "th_driver.py",
     'if (inp["n_records"], inp["n_excluded"]) != (len(recs), n_ex):', "if False:"),
    ("R23 exclude sha not checked", "th_driver.py",
     'if inp["exclude_sha256"] != (sha_file(a.exclude) if a.exclude else None):', "if False:"),
    ("R24 S2 built on the recorded statuses", "th_driver.py", 'arm_records(rc, recs, star["op"], tables)', "recs"),
    ("R25 S2 built with B = 9", "th_driver.py", 'tables), True, star["sft_sha256"]', 'tables), False, star["sft_sha256"]'),
    ("R26 run_k0 FAULTs not refused", "th_driver.py", 'if n["miss"] or n["no_q_not_rejected"]:', "if False:"),
    ("R27 delta psi rare - freq", "th.py",
     'reps[a].append(metrics._ratio(s["num_freq"], s["den_freq"]) - metrics._ratio(s["num_rare"], s["den_rare"]))',
     'reps[a].append(metrics._ratio(s["num_rare"], s["den_rare"]) - metrics._ratio(s["num_freq"], s["den_freq"]))'),
    ("R28 NaN written as NaN", "th_driver.py", "return x if math.isfinite(x) else None", "return x"),
    ("R29 numpy scalar not converted", "th_driver.py", "    if isinstance(x, np.generic):\n        return plain(x.item())\n", ""),
    ("R30 store name not checked", "th_driver.py", 'if not name or "/" in name or "\\\\" in name or name in (".", ".."):',
     "if not name:"),
    ("R31 existing --out accepted", "th_driver.py", "    if out_dir.exists():\n", "    if False:\n"),
    ("R32 tree SHA256SUMS pin dropped", "th_driver.py", 'if sha_file(tree / "SHA256SUMS") not in TREE_SUMS_SHAS:', "if False:"),
    ("R33 tree file shas not checked", "th_driver.py", "if not (tree / f).is_file() or sha_file(tree / f) != h:", "if False:"),
    ("R34 independent draws per arm", "th.py", "for a, c in arms.items():\n            s = {k: v[idx]",
     "for j, (a, c) in enumerate(arms.items()):\n            idx = (idx + j) % idx.shape[1]\n            s = {k: v[idx]"),
    ("R35 S1 row carries a p-value", "th_driver.py", '                if arm != "S2":\n                    iv.pop("p_one_sided")\n', ""),
    ("R37 reading taken from the S1 interval", "th_driver.py",
     'th.t1_reading(res["arms"]["S2"]["interval"]["lo"], res["arms"]["S2"]["interval"]["hi"])',
     'th.t1_reading(res["arms"]["S1"]["interval"]["lo"], res["arms"]["S1"]["interval"]["hi"])'),
    ("R38 lower and upper bound swapped", "th_driver.py",
     'th.t1_reading(res["arms"]["S2"]["interval"]["lo"], res["arms"]["S2"]["interval"]["hi"])',
     'th.t1_reading(res["arms"]["S2"]["interval"]["hi"], res["arms"]["S2"]["interval"]["lo"])'),
    # ruling CC-561
    ("R39 gold intersection dropped from the stage columns", "th.py", "for c in p & g:", "for c in p:"),
    ("R40 T1 floor read at S1", "th_driver.py", 'floor = None if s2 is None else int(s2["den_rare"].sum())',
     'floor = None if s2 is None else int(cols.get("S1", s2)["den_rare"].sum())'),
    ("R41 records digest over names only", "th_driver.py", 'f"{hashlib.sha256(b).hexdigest()}  {p.name}', 'f"{p.name}'),
    ("R42 code closure not recorded", "th_driver.py", 'res["inputs"]["code_closure"] = code_closure()', 'res["inputs"]["code_closure"] = {}'),
    ("R36 S2 not the primary arm", "th_driver.py", '"role": "primary" if arm == "S2" else "descriptive"', '"role": "primary"'),
]


def run(m):
    name, f, old, new = m
    with tempfile.TemporaryDirectory(prefix="th_mut_") as tmp:
        dst = Path(tmp) / "o31_th"
        shutil.copytree(HERE, dst, ignore=shutil.ignore_patterns("__pycache__", "*.txt", "*.md", "SHA256SUMS"))
        path = dst / f
        text = path.read_text(encoding="utf-8")
        if text.count(old) != 1:
            return name, "SITE", f"pattern found {text.count(old)} times"
        path.chmod(0o644)
        path.write_text(text.replace(old, new), encoding="utf-8")
        r = subprocess.run([sys.executable, "-I", "-B", str(dst / "test_th.py")], capture_output=True, text=True,
                           env={**os.environ, "TH_FAILFAST": "1"})
        fails = [ln.split(":")[0][6:] for ln in r.stdout.splitlines() if ln.startswith("FAIL ")]
        crashes = [ln.split(":")[0][6:] for ln in r.stdout.splitlines() if ln.startswith("CRASH ")]
        if fails:
            return name, "killed", f"{fails[:2]}"
        return name, "SURVIVED" if not crashes else "CRASH-ONLY", f"{crashes[:2]} rc={r.returncode}"


def main() -> int:
    with ThreadPoolExecutor(max_workers=int(os.environ.get("TH_MUT_JOBS", "3"))) as ex:
        res = list(ex.map(run, MUTANTS))
    for name, st, info in res:
        print(f"{st:10s} {name}  {info}")
    bad = [n for n, st, _ in res if st != "killed"]
    print(f"{len(res) - len(bad)}/{len(res)} killed; not killed {bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
