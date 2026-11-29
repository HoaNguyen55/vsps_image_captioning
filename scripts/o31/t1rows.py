"""Tier-1 CPU rows that read the G3 decodes (and G3v's tables), on the investigator's PC where the decodes are:

  jstar   --items UIT.tsv --s0 P --s2 P --out jstar.json            E-B1 (b) j* (C02/C48), for the tier-1 freeze commit
  eb1     --items UIT.tsv --instance-gold G --preds S0=P S1=P S2=P [S0-two=P] --jstar J
          [--partial S0=F ...] --out eb1_uit.json                  E-B1 rows, E7-2 (ii) (C36), R-g + E7-4 (c)
  eb2     --items UIT.tsv --instance-gold G --s0 P --s2 P --g3v ROOT --k0 K0 --k0-sha SHA --out eb2_uit.json
                                                                    E-B2 S0-filter (C05/C49) on G3v's P-a tables
  o1      --items UIT.tsv --instance-gold G --s0 P --student NAME=P [...] [--ops5 OPS5] --out o1_uit.json
                                                                    E6-4 O1 (C25), the S0 cut curve at each student's R

UIT-ViIC rows use COCO-80 instance gold (G-2) and are labelled so. The KTVIC rows wait for E-B1's KTVIC extractor
(CC-538 ruling 3a; OPEN.txt B12).
Numbers, class names and shas only; no caption text. Each output is written once.
"""
import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, os.environ.get("O31_SRC", str(Path(__file__).resolve().parent / "src")))  # O31_SRC: tests only

from o31 import controls, curve, extract, g3read, gate, points, report_rows, vcoco, verify  # noqa: E402


def sha(p) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def write_once(path: Path, rec) -> None:
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o444)
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, indent=1) + "\n")


def _uit(items_path: Path):
    items = g3read.items_of("uit", items_path)
    return items, [i for i, _f, _h in items]


def _decode(path: Path, items) -> dict:
    got = vcoco.read_decode(path, items)
    return {i: got[i] for i, _f, _h in items}


def rows_of(caps: dict[str, str], gold: dict[str, set]) -> dict:
    """R, h, P, CHAIR_i, CHAIR_s and mean distinct classes per caption on instance gold, from the given captions."""
    from o31 import metrics

    r = [metrics.counts(set(extract.ordered_classes(caps[i])), gold[i]) for i in caps]
    return {**metrics.aggregate(r), "classes_per_caption": sum(x["m"] for x in r) / len(r),
            "n_other_breaks": controls.n_other_breaks(caps)}


def cmd_jstar(a) -> int:
    items, ids = _uit(a.items)
    s0, s2 = _decode(a.s0, items), _decode(a.s2, items)
    res = controls.choose_j(s0, s2)
    res["inputs"] = {"items_sha256": sha(a.items), "s0_sha256": sha(a.s0), "s2_sha256": sha(a.s2)}
    write_once(a.out, res)
    print(json.dumps({"j_star": res["j_star"]}))
    return 0


def cmd_eb1(a) -> int:
    items, ids = _uit(a.items)
    paths = dict(x.split("=", 1) for x in a.preds)
    if not {"S0", "S1", "S2"} <= set(paths) <= {"S0", "S1", "S2", "S0-two"}:
        raise SystemExit("REFUSED eb1 needs S0, S1 and S2 (and S0-two when it exists)")
    caps = {s: _decode(Path(p), items) for s, p in paths.items()}
    inst = g3read.uit_instances(a.instance_gold)
    gold = {i: inst.get(i, set()) for i in ids}
    j = json.loads(a.jstar.read_text())
    if j.get("inputs", {}).get("s0_sha256") != sha(paths["S0"]) or j.get("inputs", {}).get("s2_sha256") != sha(paths["S2"]):
        raise SystemExit("REFUSED j* was not chosen on these S0 and S2 decodes")
    caps["S0-trunc"] = {i: controls.truncate(caps["S0"][i], j["j_star"]) for i in ids}
    out = {"set": "uit", "gold": "COCO-80 instances only (G-2)", "j_star": j["j_star"],
           "j_star_in_sample": True, "rows": {s: rows_of(c, gold) for s, c in caps.items()},
           "count_matched": {y: controls.c36_rows([caps["S2"]], caps[y], gold, ids) for y in ("S0", "S0-trunc", "S0-two")
                             if y in caps},
           "inputs": {"items_sha256": sha(a.items), "jstar_sha256": sha(a.jstar), "instance_gold_sha256":
                      sha(a.instance_gold), "preds_sha256": {s: sha(p) for s, p in paths.items()}}}
    parts = dict(x.split("=", 1) for x in (a.partial or []))
    rg = {}
    for s, f in parts.items():
        rows = [json.loads(x) for x in Path(f).read_text(encoding="utf-8").splitlines() if x.strip()]
        if sorted(r["image_id"] for r in rows) != sorted(ids):
            raise SystemExit(f"REFUSED the {s} decode records are not exactly the list's images")
        rg[s] = report_rows.hit_max_share(rows)
    out["R_g"] = rg
    if "S0" in rg:
        out["E7_4c"] = report_rows.l533_sentence(rg["S0"])
    write_once(a.out, out)
    print(json.dumps({"written": a.out.name}))
    return 0


def op_star(k0_path: Path, k0_sha: str) -> list:
    raw = Path(k0_path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != k0_sha:
        raise SystemExit("REFUSED k0.json differs from the sha of the P1 record")
    k0 = json.loads(raw.decode("utf-8"))
    points.check_p1(k0)
    star = k0["decision"].get("op_star")
    if star is None:
        raise SystemExit("REFUSED no OP* (K0 FAIL with no feasible point): E-B2 is NOT RUN")
    return star["op"]


def cmd_eb2(a) -> int:
    items, ids = _uit(a.items)
    s0, s2 = _decode(a.s0, items), _decode(a.s2, items)
    op = op_star(a.k0, a.k0_sha)
    st = vcoco.status(a.g3v)
    if st["row"] != "DONE":
        raise SystemExit(f"REFUSED G3v is {st['row']}: the registered tier-1 V-COCO row is not there (E-B2 NOT RUN)")
    pre = json.loads((a.g3v / "pa_inputs.json").read_text())
    if pre["preds_sha256"] != sha(a.s0) or pre["items_sha256"] != sha(a.items):
        raise SystemExit("REFUSED G3v did not probe this S0 decode of this list")
    work, units = vcoco.pa_work(s0, items)
    vcoco.write_pa(a.g3v, pre, units)  # the recorded units must be the ones rebuilt here (refuses other bytes)
    tables = {}
    for f in op[2]:
        pf = a.g3v / f / "probes.jsonl"
        if (a.g3v / f / "probes.jsonl.sha256").read_text().split()[0] != sha(pf):
            raise SystemExit(f"REFUSED {f}'s G3v table differs from its sha")
        tables[f] = gate.load_table(pf)
    qk = {u["image"]: [{"cls": c, "qkey": k} for c, (k, _q) in zip(u["classes"], w[1])] for u, w in zip(units, work)}
    fname = {i: f for i, f, _h in items}
    inst = g3read.uit_instances(a.instance_gold)
    gold = {i: inst.get(i, set()) for i in ids}
    filt, unprobed, dropped_unprobed = {}, set(), 0
    for i in ids:
        v = controls.class_verdicts(fname[i], qk[fname[i]], tables, op)
        r = controls.s0_filter(s0[i], v)
        filt[i] = r["text"]
        unprobed |= set(r["unprobed_classes"])
        dropped_unprobed += r["n_dropped_for_unprobed"]
    out = {"set": "uit", "gold": "COCO-80 instances only (G-2)", "op_star": op,
           "rows": {"S0": rows_of(s0, gold), "S0-filter": rows_of(filt, gold), "S2": rows_of(s2, gold)},
           "count_matched_S2_vs_S0-filter": controls.c36_rows([s2], filt, gold, ids),
           "unprobed_classes": sorted(unprobed), "n_sentences_removed_for_unprobed": dropped_unprobed,
           "inputs": {"k0_sha256": a.k0_sha, "s0_sha256": sha(a.s0), "s2_sha256": sha(a.s2),
                      "tables_sha256": {f: sha(a.g3v / f / "probes.jsonl") for f in op[2]}}}
    write_once(a.out, out)
    print(json.dumps({"written": a.out.name}))
    return 0


def cmd_o1(a) -> int:
    items, ids = _uit(a.items)
    s0 = _decode(a.s0, items)
    inst = g3read.uit_instances(a.instance_gold)
    gold = {i: inst.get(i, set()) for i in ids}
    studs = dict(x.split("=", 1) for x in a.student)
    for s in studs:
        curve.allowed(s, a.ops5)
    c = curve.columns(s0, gold, ids)
    rows = {s: curve.o1_row(c, curve.student_cols([_decode(Path(p), items)], gold, ids)) for s, p in studs.items()}
    for x in a.not_run or []:  # E6-4: a student whose decode does not exist, or whose arm stopped, with its cause
        s, cause = x.split("=", 1)
        if s not in curve.TIER1_SYSTEMS or s in rows or not cause.strip():
            raise SystemExit(f"REFUSED a NOT RUN row needs a student without a decode and a cause: {x!r}")
        rows[s] = {"label": "NOT RUN", "cause": cause}
    out = {"set": "uit", "gold": "COCO-80 instances only (G-2)", "label": "descriptive (O1), no verdict",
           "rows": rows, "inputs": {"s0_sha256": sha(a.s0), "students_sha256": {s: sha(p) for s, p in studs.items()},
                                    "ops5_sha256": sha(a.ops5) if a.ops5 else None}}
    write_once(a.out, out)
    print(json.dumps({"written": a.out.name}))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jstar")
    for k in ("--items", "--s0", "--s2", "--out"):
        j.add_argument(k, type=Path, required=True)
    e = sub.add_parser("eb1")
    for k in ("--items", "--instance-gold", "--jstar", "--out"):
        e.add_argument(k, type=Path, required=True)
    e.add_argument("--preds", nargs="+", required=True)
    e.add_argument("--partial", nargs="+")
    f = sub.add_parser("eb2")
    for k in ("--items", "--instance-gold", "--s0", "--s2", "--g3v", "--k0", "--out"):
        f.add_argument(k, type=Path, required=True)
    f.add_argument("--k0-sha", required=True)
    o = sub.add_parser("o1")
    for k in ("--items", "--instance-gold", "--s0", "--out"):
        o.add_argument(k, type=Path, required=True)
    o.add_argument("--student", nargs="+", required=True)
    o.add_argument("--ops5", type=Path)
    o.add_argument("--not-run", nargs="*", help="NAME=CAUSE for a student whose decode does not exist")
    a = ap.parse_args(argv)
    if a.out.exists():
        raise SystemExit(f"REFUSED {a.out} exists")
    return {"jstar": cmd_jstar, "eb1": cmd_eb1, "eb2": cmd_eb2, "o1": cmd_o1}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
