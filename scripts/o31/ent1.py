"""E-B4 English tier-1 decodes of S0 and S2 on UIT-ViIC test 231 (COMPUTE_ADDENDUM: job EN-t1, cap 1 h, shared with
C-SEN's English row in csen.py), GPU on the investigator's PC after the G3 read with K1 not fired (G-5):

    $PY -I -B ent1.py --system S0|S2 --root JOB --k1 K1 --k1-sha S --snapshot SNAP [--adapter DIR --train-record
        G3/train_S2.json] --items UIT.tsv --images DIR --batch 1|8 [--parity-record F] --out PREFIX

Decoding as G-3 (decode.load_student, decode.make_generate: greedy, 160 tokens, bf16 base; batch 8 only with the Q13
parity record) with the English prompt of ERRATUM_O31_2 E6 (decode.PROMPTS["en"]). S2 runs only with the adapter whose
sha G3's training record holds. Writes <out>.preds.json (PC only) and <out>.run.json (shas, counts, stamps; no text).
"""
import argparse
import hashlib
import json
import os
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, os.environ.get("O31_SRC", str(Path(__file__).resolve().parent / "src")))  # O31_SRC: tests only

from o31 import REUSED, decode, jobs, report_rows  # noqa: E402

JOB = "EN-t1"
UIT = REUSED["data/lb/sets/uitviic_test.tsv"]


def gate(a) -> None:
    jobs.require_k1_not_fired(a.k1, a.k1_sha, a.system)
    if jobs.sha(a.items) != UIT:
        raise SystemExit("REFUSED the English tier-1 rows decode the pinned UIT-ViIC test 231 list (E-B4)")
    if a.system == "S2":
        tr = json.loads(a.train_record.read_text()) if a.train_record else {}
        ad = Path(a.adapter or "") / "adapter_model.safetensors"
        if tr.get("arm") != "S2" or tr.get("rc") != 0 or tr.get("global_step_equals_n_steps") is not True \
                or not ad.is_file() or jobs.sha(ad) != tr.get("adapter_sha256"):
            raise SystemExit("REFUSED the adapter is not the one G3 trained for S2")
    elif a.adapter is not None:
        raise SystemExit("REFUSED S0 is the base model without an adapter")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--system", choices=("S0", "S2"), required=True)
    for k in ("root", "k1", "snapshot", "items", "images", "out"):
        ap.add_argument(f"--{k}", type=Path, required=True)
    ap.add_argument("--k1-sha", required=True)
    ap.add_argument("--adapter", type=Path)
    ap.add_argument("--train-record", type=Path)
    ap.add_argument("--batch", type=int, required=True)
    ap.add_argument("--parity-record", type=Path)
    a = ap.parse_args(argv)
    gate(a)
    rec_path = Path(str(a.out) + ".run.json")
    if rec_path.exists():
        raise SystemExit(f"REFUSED {rec_path} exists")
    cfg = decode.check({"system": a.system, "batch": a.batch, "lang": "en", "adapter": a.adapter,
                        "parity_passed": decode.parity_passed(json.loads(a.parity_record.read_text())
                                                              if a.parity_record else {})})
    prompt = decode.PROMPTS["en"]

    def step():
        model, proc, info = decode.load_student(a.snapshot, a.adapter)
        t1 = time.time()
        res = decode.run(decode.make_generate(model, proc, prompt), decode.read_items(a.items), a.images, a.out,
                         cfg["batch"])
        t2 = time.time()
        jobs.write_once(rec_path, {**info, "system": a.system, "lang": "en", "job": JOB, "batch": cfg["batch"],
                                   "prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest(), "n": res["n"],
                                   "preds_sha256": res["sha256"], "hit_max": report_rows.hit_max_share(res["rows"]),
                                   "start_utc": jobs.utc(t1), "end_utc": jobs.utc(t2), "wall_s": t2 - t1})
        return 0
    return jobs.guarded(a.root, JOB, f"English {a.system}", step)


if __name__ == "__main__":
    sys.exit(main())
