"""C-SEN decode of E-B4 at tier 1 (CODE_NEEDS C10), GPU on the investigator's PC after the G3 read with K1 not fired
(G-5): the released SENTINEL LoRA adapter on the bf16 base. Ported from pkg3.

    $PY -I -B csen.py --set uit_test|ktvic_test --lang en|vi --root JOB --k1 K1 --k1-sha S --adapter DIR
        --pins pins.json --ps2 ps2.json --ps2-sources DIR --ps3 ps3.json --snapshot SNAP --items TSV --images DIR
        --batch 1|8 [--parity-record FILE] --out PREFIX

Jobs: Vietnamese on KTVIC test 558 or UIT-ViIC 231 = C-SEN-vi-t1 (cap 1 h); English on UIT-ViIC 231 = EN-t1 (cap 1 h).
The tier-2 job (English, Karpathy test) runs in the T2 period and is not in this package.

Refuses unless PS-1 (pins), PS-2 (saved evidence) and PS-3 (complete for the set, no hit in the items) hold. Decoding
as G-3: decode.load_student (bf16 base + peft adapter, base checked), decode.make_generate (greedy, 160 tokens),
decode.run; batch 8 only with the Q13 parity record. English uses the ERRATUM_O31_2 E6 prompt, Vietnamese the S0
prompt. Writes <out>.preds.json (host only) and <out>.run.json (shas and counts).
"""
import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, os.environ.get("O31_SRC", str(Path(__file__).resolve().parent / "src")))  # O31_SRC: mutant runs only

import time  # noqa: E402

from o31 import REUSED, decode, jobs, report_rows, sentinel_overlap as so  # noqa: E402

LISTS = {"uit_test": REUSED["data/lb/sets/uitviic_test.tsv"], "ktvic_test": REUSED["data/lb/sets/ktvic_test.tsv"]}


def plan(a) -> dict:
    so.check_pins(a.adapter, json.loads(a.pins.read_text()))
    so.check_ps2(json.loads(a.ps2.read_text()), a.ps2_sources)
    items = decode.read_items(a.items)
    req = so.require(json.loads(a.ps3.read_text()), a.set, [i for i, _f, _h in items])
    rec = json.loads(a.parity_record.read_text()) if a.parity_record else {}
    if a.batch not in (1, 8) or (a.batch == 8 and not decode.parity_passed(rec)):
        raise SystemExit("REFUSED batch 1, or batch 8 with the Q13 parity record (G-3)")
    return {"items": items, "req": req, "prompt": decode.PROMPTS[a.lang], "batch": a.batch,
            "ps3_sha256": hashlib.sha256(a.ps3.read_bytes()).hexdigest(),
            "pins_sha256": hashlib.sha256(a.pins.read_bytes()).hexdigest()}


def job_of(set_name: str, lang: str) -> str:
    if lang == "vi" and set_name in ("ktvic_test", "uit_test"):
        return "C-SEN-vi-t1"
    if lang == "en" and set_name == "uit_test":
        return "EN-t1"
    raise SystemExit("REFUSED that C-SEN row is not a tier-1 job of this package (tier 2 runs in the T2 period)")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--set", choices=so.EVAL_SETS, required=True)
    ap.add_argument("--lang", choices=("en", "vi"), required=True)
    for k in ("root", "k1", "adapter", "pins", "ps2", "ps2-sources", "ps3", "snapshot", "items", "images", "out"):
        ap.add_argument(f"--{k}", type=Path, required=True)
    ap.add_argument("--k1-sha", required=True)
    ap.add_argument("--batch", type=int, required=True)
    ap.add_argument("--parity-record", type=Path)
    a = ap.parse_args(argv)
    job = job_of(a.set, a.lang)
    jobs.require_k1_not_fired(a.k1, a.k1_sha)
    if jobs.sha(a.items) != LISTS[a.set]:
        raise SystemExit(f"REFUSED a tier-1 C-SEN decode uses the pinned {a.set} list (G-1)")
    p = plan(a)
    rec_path = Path(str(a.out) + ".run.json")
    if rec_path.exists():
        raise SystemExit(f"REFUSED {rec_path} exists")

    def step():
        model, proc, info = decode.load_student(a.snapshot, a.adapter)
        t1 = time.time()
        res = decode.run(decode.make_generate(model, proc, p["prompt"]), p["items"], a.images, a.out, p["batch"])
        t2 = time.time()
        jobs.write_once(rec_path, {
            **info, "system": "C-SEN", "job": job, "set": a.set, "lang": a.lang, "batch": p["batch"], **p["req"],
            "prompt_sha256": hashlib.sha256(p["prompt"].encode()).hexdigest(), "ps3_sha256": p["ps3_sha256"],
            "pins_sha256": p["pins_sha256"], "preds_sha256": res["sha256"], "n": res["n"],
            "hit_max": report_rows.hit_max_share(res["rows"]), "start_utc": jobs.utc(t1), "end_utc": jobs.utc(t2),
            "wall_s": t2 - t1})
        return 0
    return jobs.guarded(a.root, job, f"C-SEN {a.set} {a.lang}", step)


if __name__ == "__main__":
    sys.exit(main())
