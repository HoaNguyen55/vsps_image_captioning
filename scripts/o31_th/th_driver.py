"""Family TH driver, T1-only build (ERRATUM_O31_TH TH-6 as narrowed by ruling CC-560 ruling 3 (c)). CPU only.

    O31_TREE=<committed o31 tree> VSPS_REPO=<repo snapshot> $PY -I -B th_driver.py t1 --k0 k0.json --k0-sha SHA
        --records DIR [--exclude ids.txt] --table vintern=P [--table internvl3=P ...] --store-dir DIR --out NEWDIR

Writes NEWDIR/th_t1.json and its .sha256 sidecar once (O_EXCL, mode 0444): numbers, lexicon class names and shas
only. Sub-commands `theta` and `read` refuse with the fixed line of CC-560 ruling 3 (c). Exit 0: written; 3: written
with a reproduction refusal (the matter goes to a ruling); 1: a fixed REFUSED or FAULT line on stderr, nothing
written; 2: `theta` or `read` (the fixed NOT ASSESSABLE line).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))  # -I drops the script folder from sys.path

import th  # noqa: E402

#: sha256 of SHA256SUMS of the two committed o31 trees (ruling CC-561, O22): 952c9362 = the tree P1 ran (commit
#: 2c7b123, CC-535); 4b82aae0 = the G3-read tree (CC-553). Every file this driver imports is byte-equal in both.
TREE_SUMS_SHAS = ("952c93626640d6998981a93b52bd079cb479ed15bf96c3538853de6e8b213177",
                  "4b82aae057a1f0111a1f527c1d011860c960d93f22fdbc84cbe4b0f3ac75ae3a")
OUT_NAME = "th_t1.json"

STATUS = {  # the only lines printed besides the output's sha
    "SUPPORTED": "T1 SUPPORTED",
    "REFUTED": "T1 REFUTED",
    "INCONCLUSIVE": "T1 INCONCLUSIVE",
    "NA_OPSTAR": "T1 NOT ASSESSABLE: OP* rule (k0 decision or decision.op_star is null)",
    "NA_REPRO": "T1 NOT ASSESSABLE: reproduction check refused for S2",
    "NA_FLOOR": "T1 NOT ASSESSABLE: T1 floor (rare-stratum pool-gold sum at S2 below 200)",
    "NA_DEN": "T1 NOT ASSESSABLE: undefined replicates exceed 10 % of B (zero denominator in the frequent or rare "
              "stratum at S2, so every replicate is undefined)",
    "NA_UNDEF": "T1 NOT ASSESSABLE: undefined replicates exceed 10 % of B",
    "S1_REPRO": "T1 S1 row NOT ASSESSABLE: reproduction check refused for S1",
}
LABEL = ("family TH (ERRATUM_O31_TH): registered secondary, theory-testing family on development data "
         "(KTVIC train, in-sample design data); not a test of the paper's hypotheses; controlled within TH only")
BUILD = ("T1-only build under ruling CC-560 ruling 3 (c); T2 and T3 NOT ASSESSABLE (K0 FAIL, no G3 decode) "
         "and enter family TH with p = 1")
DISCLOSURE = ("order: the K0 result curve was read before this T1 code was written (CC-560 N2); "
              "ERRATUM_O31_TH was committed before P1's k0.json existed, so T1 carries no fallback label; "
              "the S1 inputs (recorded statuses, and an S1 arm in the P0r preview) existed before ERRATUM_O31_TH, "
              "so the S1 row is descriptive only (TH-1 Disclosure)")
WHAT_IT_IS_NOT = ("psi is a stage ratio on caption-derived gold of KTVIC training records; not a retention, "
                  "not a verifier accuracy, not a measure on Vietnamese propositions")


def sha_file(p) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load_o31():
    """Import the committed run code by path after sha checks: SHA256SUMS of $O31_TREE must be TREE_SUMS_SHA and
    every file it lists must match; then o31.repo() checks every reused repo file under $VSPS_REPO."""
    tree, repo_env = os.environ.get("O31_TREE"), os.environ.get("VSPS_REPO")
    if not tree or not repo_env:
        raise SystemExit("REFUSED O31_TREE and VSPS_REPO must both be set")
    tree = Path(tree).resolve()
    if sha_file(tree / "SHA256SUMS") not in TREE_SUMS_SHAS:
        raise SystemExit("REFUSED run-code tree SHA256SUMS is not the committed tree's")
    for line in (tree / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        h, f = line.split(maxsplit=1)
        if not (tree / f).is_file() or sha_file(tree / f) != h:
            raise SystemExit(f"REFUSED run-code file changed: {f}")
    sys.path.insert(0, str(tree / "src"))
    import o31

    if Path(o31.__file__).resolve() != tree / "src" / "o31" / "__init__.py":
        raise SystemExit("REFUSED o31 imported from another place")
    o31.repo()
    from o31 import gate, metrics, store, verify  # noqa: F401  (metrics is used by th)
    import recall_funnel
    from rescap.chair import objects_in
    from rescap.vi.lexicon import NOUN_CLASSIFIER

    o31.no_forbidden()
    return {"gate": gate, "store": store, "verify": verify, "stage_texts": recall_funnel.stage_texts,
            "objects_in": objects_in, "lexicon": list(NOUN_CLASSIFIER)}


def code_closure() -> dict:
    """{"tree/<path>" or "repo/<path>": sha256} of every loaded module file under $O31_TREE or $VSPS_REPO."""
    roots = {"tree": Path(os.environ["O31_TREE"]).resolve(), "repo": Path(os.environ["VSPS_REPO"]).resolve()}
    out = {}
    for m in list(sys.modules.values()):
        f = getattr(m, "__file__", None)
        if not f:
            continue
        f = Path(f).resolve()
        for k, r in roots.items():
            if f.is_relative_to(r):
                out[f"{k}/{f.relative_to(r)}"] = sha_file(f)
    return dict(sorted(out.items()))


def plain(x):
    """Plain Python types only: numpy scalars and arrays converted, NaN and infinities written as null."""
    import numpy as np

    if isinstance(x, dict):
        return {str(k): plain(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [plain(v) for v in x]
    if isinstance(x, np.ndarray):
        return plain(x.tolist())
    if isinstance(x, np.generic):
        return plain(x.item())
    if isinstance(x, float):
        return x if math.isfinite(x) else None
    if x is None or isinstance(x, (bool, int, str)):
        return x
    raise TypeError(f"not writable: {type(x).__name__}")


def write_once(path: Path, obj) -> str:
    """O_EXCL, mode 0444, with a .sha256 sidecar; returns the sha."""
    data = (json.dumps(plain(obj), indent=1, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")
    h = hashlib.sha256(data).hexdigest()
    for p, b in ((path, data), (path.with_name(path.name + ".sha256"), f"{h}  {path.name}\n".encode())):
        fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o444)
        with os.fdopen(fd, "wb") as f:
            f.write(b)
        os.chmod(p, 0o444)
    return h


def k0_fields(k0: dict) -> dict:
    """The k0.json fields TH-1 names, and nothing else: inputs; s1.sft_sha256, s1.store; decision.op_star.op,
    .sft_sha256, .store (decision and op_star are read only for being null)."""
    d = k0["decision"]
    star = None if d is None or d["op_star"] is None else d["op_star"]
    return {"inputs": k0["inputs"], "s1": {"sft_sha256": k0["s1"]["sft_sha256"], "store": k0["s1"]["store"]},
            "op_star": None if star is None else {"op": star["op"], "sft_sha256": star["sft_sha256"],
                                                  "store": star["store"]}}


def store_file(store_dir: Path, name: str) -> Path:
    if not name or "/" in name or "\\" in name or name in (".", ".."):
        raise SystemExit("REFUSED a store name from k0.json is not a plain folder name")
    return store_dir / name / "sft.jsonl"


def load_records(records: Path, exclude: Path | None) -> tuple[list[dict], int, str]:
    """As gate.main: sorted *.json without a leading "_", minus the --exclude file names. Also returns the sha256 of
    the `sha256sum`-style listing ("<sha>  <name>\n" per file read, in this order) of the files read."""
    files = sorted(p for p in records.glob("*.json") if not p.name.startswith("_"))
    drop = set(exclude.read_text(encoding="utf-8").split()) if exclude else set()
    raw = [p.read_bytes() for p in files]
    listing = "".join(f"{hashlib.sha256(b).hexdigest()}  {p.name}\n" for p, b in zip(files, raw))
    recs = [json.loads(b.decode("utf-8")) for b in raw]
    recs = [r for r in recs if r["file_name"] not in drop]
    return recs, len(files) - len(recs), hashlib.sha256(listing.encode("utf-8")).hexdigest()


def arm_records(rc: dict, recs: list[dict], op, tables: dict) -> list[dict]:
    """R* = verify.apply_states at op (run_k0's per-point step, with its two FAULT refusals)."""
    a, r, fams = op[0], op[1], tuple(op[2])
    out = []
    for rec in recs:
        o, n = rc["verify"].apply_states(rec, {f: tables[f].get(rec["file_name"], {}) for f in fams}, fams, a, r)
        if n["miss"] or n["no_q_not_rejected"]:
            raise SystemExit("REFUSED a FAULT that run_k0 refuses (missing Q+ score or no-Q+ not REJECTED)")
        out.append(o)
    return out


def rebuild_arm(rc: dict, recs: list[dict], scaled: bool, want: str, path: Path) -> tuple[list[dict], bool]:
    """run_k0's arm path: store.uncap -> store.rebuild -> store.store_sha. Returns (records after the uncap, the
    reproduction check: rebuilt sha == k0 sha == sha of the store's sft.jsonl)."""
    unc, _ = rc["store"].uncap(recs)
    rows, _ = rc["store"].rebuild(unc, scaled=scaled)
    ok = rc["store"].store_sha(rows) == want and path.is_file() and sha_file(path) == want
    return unc, ok


def cmd_t1(a) -> int:
    out_dir = Path(a.out)
    if out_dir.exists():
        raise SystemExit("REFUSED --out exists (a new folder is required)")
    if sha_file(a.k0) != a.k0_sha:
        raise SystemExit("REFUSED k0.json sha differs from --k0-sha")
    rc = load_o31()
    k = k0_fields(json.loads(Path(a.k0).read_text(encoding="utf-8")))
    recs, n_ex, rec_digest = load_records(a.records, a.exclude)
    inp = k["inputs"]
    if (inp["n_records"], inp["n_excluded"]) != (len(recs), n_ex):
        raise SystemExit("REFUSED record counts differ from k0.json inputs")
    if inp["exclude_sha256"] != (sha_file(a.exclude) if a.exclude else None):
        raise SystemExit("REFUSED --exclude sha differs from k0.json inputs.exclude_sha256")
    spec: dict = {}
    for t in a.table:
        f, p = t.split("=", 1)
        spec.setdefault(f, []).append(p)
    if {f: [sha_file(p) for p in ps] for f, ps in spec.items()} != inp["tables"]:
        raise SystemExit("REFUSED --table files differ from k0.json inputs.tables")

    res = {"quantity": "T1", "label": LABEL, "build": BUILD, "disclosure": DISCLOSURE, "not": WHAT_IT_IS_NOT,
           "constants": {"B": th.B, "seed": th.SEED, "floor_rare": th.FLOOR_RARE, "undefined_max": th.UNDEF_MAX,
                         "margin": th.MARGIN, "edges": [0.50, 0.80], "interval": "percentile 95 %"},
           "inputs": {"k0_sha256": a.k0_sha, "n_records": len(recs), "n_excluded": n_ex,
                      "records_sha256sum_sha256": rec_digest,
                      "run_code_sums_sha256": sha_file(Path(os.environ["O31_TREE"]).resolve() / "SHA256SUMS"),
                      "exclude_sha256": inp["exclude_sha256"], "tables": inp["tables"],
                      "s1": k["s1"], "op_star": k["op_star"]},
           "arms": {}}
    cause, p_t1, code = None, None, 0
    lines = []
    if k["op_star"] is None:
        cause = th.NA_OPSTAR
    else:
        tables = {f: rc["gate"].merge_tables(ps) for f, ps in spec.items()}
        star = k["op_star"]
        built = {"S1": rebuild_arm(rc, recs, False, k["s1"]["sft_sha256"], store_file(a.store_dir, k["s1"]["store"])),
                 "S2": rebuild_arm(rc, arm_records(rc, recs, star["op"], tables), True, star["sft_sha256"],
                                   store_file(a.store_dir, star["store"]))}
        G = th.gold(recs, rc["objects_in"])
        strat = th.strata(th.class_counts(G), rc["lexicon"])
        res["strata"] = {g: [c for c in rc["lexicon"] if strat.get(c) == g] for g in th.STRATA}
        res["n_c"] = th.class_counts(G)
        cols = {}
        for arm, (unc, ok) in built.items():
            res["arms"][arm] = {"role": "primary" if arm == "S2" else "descriptive",
                                "reproduction": "PASS" if ok else "REFUSED"}
            if not ok:
                code = 3
                continue
            if [r.get("image_id") for r in unc] != [r.get("image_id") for r in recs]:
                raise SystemExit("REFUSED uncapped records are not aligned with the records")
            P, V = th.pools(unc, rc["objects_in"], rc["stage_texts"])
            cols[arm] = th.stage_cols(P, V, G, strat)
            res["arms"][arm].update(
                {"sums": {g: {"num": cols[arm][f"num_{g}"].sum(), "den": cols[arm][f"den_{g}"].sum()} for g in th.STRATA},
                 "psi": {g: th.stage_ratio(cols[arm][f"num_{g}"], cols[arm][f"den_{g}"]) for g in th.STRATA},
                 "delta_psi": th.delta_psi(cols[arm])})
        if "S1" not in cols:
            lines.append(STATUS["S1_REPRO"])
        s2 = cols.get("S2")
        floor = None if s2 is None else int(s2["den_rare"].sum())
        res["floor_sum_rare_S2"] = floor
        den_ok = None if s2 is None else bool(s2["den_freq"].sum() > 0 and s2["den_rare"].sum() > 0)
        cause = th.t1_status(True, s2 is not None, floor, den_ok, None)
        if cause is None:
            reps = th.boot({arm: c for arm, c in cols.items() if all(c[f"den_{g}"].sum() > 0 for g in ("freq", "rare"))})
            for arm, rep in reps.items():
                iv = th.interval(rep)
                if arm != "S2":
                    iv.pop("p_one_sided")
                res["arms"][arm]["interval"] = iv
            iv = res["arms"]["S2"]["interval"]
            cause = th.t1_status(True, True, floor, True, iv["n_undefined"])
            if cause is None:
                p_t1 = iv["p_one_sided"]
    reading = cause if cause else th.t1_reading(res["arms"]["S2"]["interval"]["lo"], res["arms"]["S2"]["interval"]["hi"])
    res["reading"] = STATUS[reading][3:]
    res["family_TH"] = th.family(p_t1, res["reading"])
    res["inputs"]["code_closure"] = code_closure()
    out_dir.mkdir(parents=True)
    h = write_once(out_dir / OUT_NAME, res)
    for ln in [STATUS[reading]] + lines:
        print(ln)
    print(f"{OUT_NAME} sha256 {h}")
    return code


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] in (["theta"], ["read"]):  # CC-560 ruling 3 (c): no input of theirs can exist after the K0 FAIL
        print(th.NA_K0)
        return 2
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    t1 = sub.add_parser("t1")
    t1.add_argument("--k0", required=True, type=Path)
    t1.add_argument("--k0-sha", required=True)
    t1.add_argument("--records", required=True, type=Path)
    t1.add_argument("--exclude", type=Path)
    t1.add_argument("--table", action="append", default=[], help="family=path, in the order P1 used")
    t1.add_argument("--store-dir", required=True, type=Path)
    t1.add_argument("--out", required=True, type=Path, help="a new folder")
    return cmd_t1(ap.parse_args(argv))


if __name__ == "__main__":
    sys.exit(main())
