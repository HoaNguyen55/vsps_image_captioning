"""E-B3 and E-B6 students after the G3 read (K1 not fired, G-5), with the launcher guards of CC-526 N9 and CC-530
ruling 4 (b): GPU on the investigator's PC.

  sft     --label OP_25|OP_75 --root JOB --k1 K1 --k1-sha S --ops5 OPS5 --ops5-sha S --k0 K0 --k0-sha S --store-dir D --out A
  sft-a8  --root JOB --k1 K1 --k1-sha S --a8 a8.json --a8-sha S --k0 K0 --k0-sha S --store-dir D --out A
  decode  --label OP_25|OP_75|A-8 --root JOB --k1 K1 --k1-sha S --train-record R [--ops5 OPS5 --ops5-sha S]
          --snapshot SNAP --adapter A --items TSV --images DIR --batch 1|8 [--parity-record F] --out PREFIX

Guards (BLOCKING items of CC-526 N9 and CC-530 4 (b)):
- OP_25 / OP_75: ops5.json equals its .sha256 line and the sha that the decision log recorded before any training
  (--ops5-sha, E4-3), says IDENTIFIED, and its k0_sha256 equals P1's recorded k0.json sha (--k0-sha); the store's
  sft.jsonl has the sha256 that ops5.json gives the point (points.require_identified, E5).
- A-8: a8.json's store sha equals the written A8/sft.jsonl, and its inputs (n_records, n_excluded, exclude_sha256)
  equal k0.json's (CC-530 R4).
- Training: the S2 recipe at seed 42 and N_steps = 2 x floor(rows_S1 / 8) from P1's S1 store (E8), train.check and
  train.launch unchanged (train.check's arm field names the recipe, "S2"); the record shows global_step = N_steps.
- Decoding: G-3 (greedy, 160 tokens, bf16 base, the Q13 batch rule), the S0 prompt, the pinned tier-1 lists, and only
  with the adapter whose sha the training record holds; an OP_25 / OP_75 decode also refuses unless ops5.json equals
  its .sha256 line and the decision-log sha, says IDENTIFIED, is the one the training record used, and gives the point
  the store sha the student was trained on (CC-526 N9: "a trainer or decoder").
Jobs (COMPUTE_ADDENDUM): EB3-sft (both SFTs, cap 12 h), EB3-t1-decodes (cap 2 h), A8 (SFT and decodes, cap 7 h).
"""
import argparse
import hashlib
import json
import os
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, os.environ.get("O31_SRC", str(HERE / "src")))  # O31_SRC: tests only

from o31 import REUSED, decode, jobs, points, report_rows, train  # noqa: E402

LABELS = ("OP_25", "OP_75")
TIER1 = {REUSED["data/lb/sets/ktvic_test.tsv"], REUSED["data/lb/sets/uitviic_test.tsv"]}
SEED = 42


def sha(p) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def k0_of(path: Path, want: str) -> dict:
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != want:
        raise SystemExit("REFUSED k0.json differs from the sha of the P1 record")
    k0 = json.loads(raw.decode("utf-8"))
    points.check_p1(k0)
    return k0


def rows_s1(k0: dict, store_dir: Path) -> int:
    f = Path(store_dir) / k0["s1"]["store"] / "sft.jsonl"
    if not f.is_file() or sha(f) != k0["s1"]["sft_sha256"]:
        raise SystemExit("REFUSED S1's store is not the sft.jsonl whose sha256 k0.json reports (E5)")
    n = sum(1 for x in f.read_text(encoding="utf-8").splitlines() if x.strip())
    if n != k0["s1"].get("rows"):
        raise SystemExit("REFUSED S1's store row count differs from k0.json's s1 rows")
    return n


def guard_ops5(a, k0: dict) -> dict:
    """CC-530 4 (b) plus points.require_identified."""
    if sha(a.ops5) != a.ops5_sha:
        raise SystemExit("REFUSED ops5.json differs from the sha the decision log recorded (E4-3)")
    rec = json.loads(Path(a.ops5).read_text(encoding="utf-8"))
    if rec.get("k0_sha256") != a.k0_sha:
        raise SystemExit("REFUSED ops5.json was not computed from P1's recorded k0.json")
    store = Path(a.store_dir) / rec.get("five", {}).get(a.label, {}).get("store", "?") / "sft.jsonl"
    if not store.is_file():
        raise SystemExit(f"REFUSED no store for {a.label} under --store-dir")
    g = points.require_identified(a.ops5, a.label, store)
    return {**g, "store": store}


def guard_a8(a, k0: dict) -> dict:
    if sha(a.a8) != a.a8_sha:
        raise SystemExit("REFUSED a8.json differs from the sha of the A-8 build record")
    rec = json.loads(Path(a.a8).read_text(encoding="utf-8"))
    keys = ("n_records", "n_excluded", "exclude_sha256")
    if {k: rec.get("inputs", {}).get(k) for k in keys} != {k: k0.get("inputs", {}).get(k) for k in keys}:
        raise SystemExit("REFUSED a8.json's inputs differ from k0.json's (CC-530 R4)")
    store = Path(a.store_dir) / "A8" / "sft.jsonl"
    if not store.is_file() or sha(store) != rec.get("sft_sha256"):
        raise SystemExit("REFUSED the A8 store is not the sft.jsonl whose sha a8.json records (E5)")
    return {"label": "A-8", "sft_sha256": rec["sft_sha256"], "store": store, "a8_sha256": a.a8_sha}


def train_one(a, job: str, label: str, guard: dict, k0: dict) -> int:
    rec_path = Path(a.root) / f"train_{label}.json"
    if rec_path.exists():
        raise SystemExit(f"REFUSED {rec_path} exists")
    if Path(a.out).exists() and any(Path(a.out).iterdir()):
        raise SystemExit(f"REFUSED {a.out} is not empty: an SFT run is never resumed or overwritten")
    n = rows_s1(k0, a.store_dir)
    cfg = train.check({"arm": "S2", "seed": SEED, "data": str(guard["store"].parent), "out": str(a.out),
                       "steps": train.n_steps(n), "rows_s1": n})
    t0 = jobs.clock(a.root, job)

    def step():
        t1 = time.time()
        rc = train.launch(cfg)
        t2 = time.time()
        f = Path(a.out) / "metrics.jsonl"
        rows = [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()] if f.exists() else []
        gs = rows[-1].get("step") if rows else None
        ad = Path(a.out) / "adapter_model.safetensors"
        jobs.write_once(rec_path, {"label": label, "recipe": "S2", "seed": SEED, "store_sha256": guard["sft_sha256"],
                                   "k0_sha256": a.k0_sha, "guard": {k: v for k, v in guard.items() if k != "store"},
                                   "rows_s1": n, "n_steps": cfg["steps"], "global_step": gs,
                                   "global_step_equals_n_steps": gs == cfg["steps"], "rc": rc,
                                   "adapter_sha256": sha(ad) if ad.exists() else None, "launch_t0": t0,
                                   "start_utc": jobs.utc(t1), "end_utc": jobs.utc(t2), "wall_s": t2 - t1})
        if rc:
            return rc
        return 0 if gs == cfg["steps"] else 3
    return jobs.guarded(a.root, job, f"SFT {label}", step)


def cmd_sft(a) -> int:
    jobs.require_k1_not_fired(a.k1, a.k1_sha)
    k0 = k0_of(a.k0, a.k0_sha)
    return train_one(a, "EB3-sft", a.label, guard_ops5(a, k0), k0)


def cmd_sft_a8(a) -> int:
    jobs.require_k1_not_fired(a.k1, a.k1_sha)
    k0 = k0_of(a.k0, a.k0_sha)
    return train_one(a, "A8", "A-8", guard_a8(a, k0), k0)


def decode_ops5(a, tr: dict) -> None:
    """CC-526 N9 for the decoder of an OP_25 / OP_75 student."""
    if a.ops5 is None or a.ops5_sha is None:
        raise SystemExit(f"REFUSED a decode of {a.label} needs ops5.json and its decision-log sha")
    s = sha(a.ops5)
    side = Path(str(a.ops5) + ".sha256")
    line = side.read_text().split() if side.exists() else []
    if s != a.ops5_sha or not line or line[0] != s or s != tr.get("guard", {}).get("ops5_sha256"):
        raise SystemExit("REFUSED ops5.json is not the recorded one that the training used (E4-3)")
    rec = json.loads(Path(a.ops5).read_text(encoding="utf-8"))
    if rec.get("schema") != points.SCHEMA or rec.get("result") != "IDENTIFIED":
        raise SystemExit("REFUSED ops5.json does not say IDENTIFIED (ERRATUM_O31_4 E4-4)")
    if rec["five"][a.label]["sft_sha256"] != tr.get("store_sha256"):
        raise SystemExit(f"REFUSED the student was not trained on the {a.label} store that ops5.json names (E5)")


def cmd_decode(a) -> int:
    jobs.require_k1_not_fired(a.k1, a.k1_sha)
    tr = json.loads(Path(a.train_record).read_text(encoding="utf-8"))
    if tr.get("label") != a.label or tr.get("rc") != 0 or tr.get("global_step_equals_n_steps") is not True:
        raise SystemExit(f"REFUSED no complete training record for {a.label}")
    if a.label in LABELS:
        decode_ops5(a, tr)
    if sha(Path(a.adapter) / "adapter_model.safetensors") != tr.get("adapter_sha256"):
        raise SystemExit(f"REFUSED the adapter is not the one trained for {a.label}")
    if sha(a.items) not in TIER1:
        raise SystemExit("REFUSED a tier-1 decode uses the pinned KTVIC test 558 or UIT-ViIC test 231 list (G-1)")
    rec_path = Path(str(a.out) + ".run.json")
    if rec_path.exists():
        raise SystemExit(f"REFUSED {rec_path} exists")
    cfg = decode.check({"system": "S2", "batch": a.batch, "lang": "vi", "adapter": a.adapter,
                        "parity_passed": decode.parity_passed(json.loads(a.parity_record.read_text())
                                                              if a.parity_record else {})})
    job = "A8" if a.label == "A-8" else "EB3-t1-decodes"

    def step():
        model, proc, info = decode.load_student(a.snapshot, a.adapter)
        t1 = time.time()
        res = decode.run(decode.make_generate(model, proc, decode.PROMPTS["vi"]), decode.read_items(a.items),
                         a.images, a.out, cfg["batch"])
        t2 = time.time()
        jobs.write_once(rec_path, {**info, "label": a.label, "job": job, "batch": cfg["batch"], "n": res["n"],
                                   "preds_sha256": res["sha256"], "hit_max": report_rows.hit_max_share(res["rows"]),
                                   "train_record_sha256": sha(a.train_record), "start_utc": jobs.utc(t1),
                                   "end_utc": jobs.utc(t2), "wall_s": t2 - t1, "s_per_image": (t2 - t1) / res["n"]})
        return 0
    return jobs.guarded(a.root, job, f"decode {a.label}", step)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sft")
    s.add_argument("--label", choices=LABELS, required=True)
    s.add_argument("--ops5", type=Path, required=True)
    s.add_argument("--ops5-sha", required=True)
    s8 = sub.add_parser("sft-a8")
    s8.add_argument("--a8", type=Path, required=True)
    s8.add_argument("--a8-sha", required=True)
    for p in (s, s8):
        for k in ("--k0", "--store-dir"):
            p.add_argument(k, type=Path, required=True)
        p.add_argument("--k0-sha", required=True)
    d = sub.add_parser("decode")
    d.add_argument("--label", choices=LABELS + ("A-8",), required=True)
    for k in ("--train-record", "--snapshot", "--adapter", "--items", "--images"):
        d.add_argument(k, type=Path, required=True)
    d.add_argument("--batch", type=int, required=True)
    d.add_argument("--parity-record", type=Path)
    d.add_argument("--ops5", type=Path)
    d.add_argument("--ops5-sha")
    for p in (s, s8, d):
        p.add_argument("--root", type=Path, required=True)
        p.add_argument("--k1", type=Path, required=True)
        p.add_argument("--k1-sha", required=True)
        p.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    return {"sft": cmd_sft, "sft-a8": cmd_sft_a8, "decode": cmd_decode}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
