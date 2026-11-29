"""The G3 read (prereg §5, §6, §9 K1, K3; ERRATUM_O31_5 G-2), CPU, where the G3 decodes are:

  $PY -I -B g3score.py score --set ktvic|uit --items TSV --refs REFS.json [--instance-gold FILE]
                            --preds S0=P S1=P S2=P [A-1=P] [--g3-stop G3/STOP.json] --out OUT
                                                                -> OUT/g3read_<set>.json, OUT/cols_<set>.json
A-1 runs last in G3 (ERRATUM_O31_8 E8-3). Its decode may be left out of a set's read only with G3's STOP.json of a K4
stop (rc 4); the record then says A-1 NOT RUN, and K1, which reads S0, S1 and S2 only, is computed as registered.
  $PY -I -B g3score.py k1 --ktvic OUT/g3read_ktvic.json --uit OUT/g3read_uit.json --out OUT/k1.json

--items is the pinned tier-1 list; every P is a G3 preds.json with its .sha256 sidecar. Each output is written once,
holds numbers, ids and shas only, and never caption text. KTVIC gold: the plain union of objects_in (ERRATUM_O31_KG
KG-1); K1 with an undefined rho: ERRATUM_O31_KG KG-2; K3: ERRATUM_O31_8 E8-1, per set, and k1 also lists the arms that
K3 stops on either set.
"""
import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, os.environ.get("O31_SRC", str(Path(__file__).resolve().parent / "src")))  # O31_SRC: tests only

from o31 import cues, g3read, lang, power, report_rows  # noqa: E402


def sha(p) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def write_once(path: Path, rec) -> None:
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o444)
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, indent=1) + "\n")


def a1_not_run(paths: dict, g3_stop) -> dict | None:
    """ERRATUM_O31_8 E8-3: A-1 is G3's last arm, so K1's rows exist after a K4 stop during A-1. A-1's decode is left
    out only with G3's STOP.json of that stop (rc 4); otherwise all four decodes are read (ruling CC-543)."""
    if "A-1" in paths:
        if g3_stop is not None:
            raise SystemExit("REFUSED --g3-stop is given only when A-1's decode is missing")
        return None
    if g3_stop is None or Path(g3_stop).name != "STOP.json":
        raise SystemExit("REFUSED A-1's decode is missing: give G3's STOP.json (a K4 stop, ERRATUM_O31_8 E8-3)")
    rec = json.loads(Path(g3_stop).read_text(encoding="utf-8"))
    if rec.get("rc") != 4:
        raise SystemExit("REFUSED A-1 is NOT RUN only after a K4 stop of G3 (STOP.json rc 4)")
    return {"A-1": "NOT RUN (K4 stop of G3, ERRATUM_O31_8 E8-3)", "g3_stop_sha256": sha(g3_stop),
            "reason": rec.get("reason")}


def cmd_score(a) -> int:
    paths = dict(x.split("=", 1) for x in a.preds)
    stop = a1_not_run(paths, a.g3_stop)
    items = g3read.items_of(a.set, a.items)
    ids = [i for i, _f, _h in items]
    preds = g3read.read_preds(paths, items)
    refs = g3read.references(a.refs, ids)
    inst = g3read.uit_instances(a.instance_gold) if a.set == "uit" else None
    cols = g3read.columns(a.set, preds, refs, inst, g3read.KTVIC_GOLD)
    k3 = lang.k3(preds, a.set)
    a.out.mkdir(parents=True, exist_ok=True)
    out, cf = a.out / f"g3read_{a.set}.json", a.out / f"cols_{a.set}.json"
    if out.exists():
        raise SystemExit(f"REFUSED {out.name} exists")
    write_once(cf, cols)
    rec = {"set": a.set, "n": len(ids), "label": "development (tier 1, seed 42)",
           "gold": "instances union Vietnamese references" if a.set == "uit" else "113-noun lexicon, plain union (ERRATUM_O31_KG KG-1)",
           "inputs": {"items_sha256": sha(a.items), "refs_sha256": sha(a.refs),
                      "instance_gold_sha256": sha(a.instance_gold) if inst is not None else None,
                      "preds_sha256": {s: sha(paths[s]) for s in preds}, "cols_sha256": sha(cf)},
           "rows": g3read.rows(cols), "stats": g3read.stats(cols), "K3": k3, "not_run": stop,
           "refs_per_image": [min(map(len, refs.values())), max(map(len, refs.values()))]}
    if inst is not None:  # UIT-ViIC: the added rows on COCO-80 instance gold only (G-2), labelled so
        ci = g3read.columns("uit", preds, refs, inst, gold_form="instances")
        gi = {i: inst.get(i, set()) for i in ids}
        rec["instance_gold_rows"] = {"label": "COCO-80 instances only (G-2)", "rows": g3read.rows(ci),
                                     "PR1": {k: v for k, v in power.pr1(ci).items()},
                                     "cues": {s: cues.rows(preds[s], gi) for s in preds},
                                     "R_d": report_rows.lexicon_validity(refs, gi)}
    write_once(out, rec)
    print(json.dumps({"set": a.set, "written": out.name}))
    return 0


def cmd_k1(a) -> int:
    recs = {k: json.loads(Path(p).read_text(encoding="utf-8")) for k, p in (("ktvic", a.ktvic), ("uit", a.uit))}
    if any(r.get("set") != k for k, r in recs.items()):
        raise SystemExit("REFUSED K1 needs the KTVIC and the UIT-ViIC G3 read")
    res = g3read.k1(recs["ktvic"]["stats"], recs["uit"]["stats"])
    res["inputs_sha256"] = {"ktvic": sha(a.ktvic), "uit": sha(a.uit)}
    res["K3_stopped"] = sorted(set(recs["ktvic"]["K3"]["stopped"]) | set(recs["uit"]["K3"]["stopped"]))
    res["not_run"] = {k: r.get("not_run") for k, r in recs.items()}
    a.out.parent.mkdir(parents=True, exist_ok=True)
    if a.out.exists():
        raise SystemExit(f"REFUSED {a.out} exists")
    write_once(a.out, res)
    print(json.dumps({"K1": res["status"]}))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("score")
    s.add_argument("--set", choices=sorted(g3read.SETS), required=True)
    s.add_argument("--items", type=Path, required=True)
    s.add_argument("--refs", type=Path, required=True)
    s.add_argument("--instance-gold", type=Path)
    s.add_argument("--g3-stop", type=Path)
    s.add_argument("--preds", nargs="+", required=True)
    s.add_argument("--out", type=Path, required=True)
    k = sub.add_parser("k1")
    for f in ("--ktvic", "--uit", "--out"):
        k.add_argument(f, type=Path, required=True)
    a = ap.parse_args(argv)
    return cmd_score(a) if a.cmd == "score" else cmd_k1(a)


if __name__ == "__main__":
    sys.exit(main())
