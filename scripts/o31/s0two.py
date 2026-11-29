"""E-B1 (c) S0-two, tier 1 (CODE_NEEDS C01), GPU on the investigator's PC, after the G3 read with K1 not fired (G-5),
as its own job S0-two-t1 (cap 1 h; COMPUTE_ADDENDUM):

    $PY -I -B s0two.py --root JOB --k1 k1.json --k1-sha SHA --snapshot SNAP --items TSV --images DIR
                       --batch 1|8 [--parity-record FILE] --out PREFIX

S0 with evaluate.py PROMPTS["two"], read as a literal from the pinned scripts/evaluate.py (never imported) and refused
unless its UTF-8 sha256 is 5e634d4e...; greedy, 160 new tokens, bf16 base, the Q13 batch rule (G-3); every other
setting is decode.check / decode.run / decode.load_student as for the registered decodes. decode.py and g12.py are
unchanged (CC-530 ruling 7). --items is the pinned KTVIC test 558 or UIT-ViIC test 231 list (G-1). Writes
<out>.preds.json (PC only) and <out>.run.json (shas, counts, stamps, the hit_max share; no text). Ported from pkg2.
"""
import argparse
import ast
import hashlib
import json
import os
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, os.environ.get("O31_SRC", str(Path(__file__).resolve().parent / "src")))  # O31_SRC: tests only

from o31 import REUSED, decode, jobs, repo, report_rows  # noqa: E402

EVALUATE = "scripts/evaluate.py"
TWO_SHA = "5e634d4ee5e037c804b8ed45652f97af1759f1dc9e156237fd56a5e7aad7767f"  # E-B1 (c)
JOB = "S0-two-t1"
TIER1 = {REUSED["data/lb/sets/ktvic_test.tsv"], REUSED["data/lb/sets/uitviic_test.tsv"]}


def two_prompt() -> str:
    raw = (repo() / EVALUATE).read_bytes()
    if hashlib.sha256(raw).hexdigest() != REUSED[EVALUATE]:
        raise SystemExit(f"FAULT {EVALUATE} differs from its pin")
    for node in ast.parse(raw.decode("utf-8")).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", None) == "PROMPTS":
            text = ast.literal_eval(node.value)["two"]
            if hashlib.sha256(text.encode("utf-8")).hexdigest() != TWO_SHA:
                raise SystemExit("REFUSED the two-sentence prompt differs from the E-B1 (c) sha256")
            return text
    raise SystemExit(f"FAULT no PROMPTS in {EVALUATE}")


def plan(batch: int, parity_record: dict) -> dict:
    cfg = decode.check({"system": "S0", "batch": batch, "lang": "vi", "adapter": None,
                        "parity_passed": decode.parity_passed(parity_record),
                        "max_new_tokens": decode.SETTINGS["max_new_tokens"]})
    return {"cfg": cfg, "prompt": two_prompt(), "max_new_tokens": decode.SETTINGS["max_new_tokens"]}


def run_record(info: dict, p: dict, res: dict, t1: float, t2: float) -> dict:
    return {**info, "system": "S0-two", "prompt_key": "two", "batch": p["cfg"]["batch"], "job": JOB,
            "prompt_sha256": hashlib.sha256(p["prompt"].encode("utf-8")).hexdigest(),
            "max_new_tokens": p["max_new_tokens"], "preds_sha256": res["sha256"], "n": res["n"],
            "hit_max": report_rows.hit_max_share(res["rows"]), "start_utc": jobs.utc(t1), "end_utc": jobs.utc(t2),
            "wall_s": t2 - t1, "s_per_image": (t2 - t1) / res["n"]}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for k in ("root", "k1", "snapshot", "items", "images", "out"):
        ap.add_argument(f"--{k}", type=Path, required=True)
    ap.add_argument("--k1-sha", required=True)
    ap.add_argument("--batch", type=int, required=True)
    ap.add_argument("--parity-record", type=Path)
    a = ap.parse_args(argv)
    jobs.require_k1_not_fired(a.k1, a.k1_sha)
    if jobs.sha(a.items) not in TIER1:
        raise SystemExit("REFUSED S0-two at tier 1 decodes the pinned KTVIC test 558 or UIT-ViIC test 231 list (G-1)")
    rec_path = Path(str(a.out) + ".run.json")
    if rec_path.exists():
        raise SystemExit(f"REFUSED {rec_path} exists")
    p = plan(a.batch, json.loads(a.parity_record.read_text()) if a.parity_record else {})

    def step():
        model, proc, info = decode.load_student(a.snapshot, None)
        t1 = time.time()
        res = decode.run(decode.make_generate(model, proc, p["prompt"], p["max_new_tokens"]),
                         decode.read_items(a.items), a.images, a.out, p["cfg"]["batch"])
        jobs.write_once(rec_path, run_record(info, p, res, t1, time.time()))
        return 0
    return jobs.guarded(a.root, JOB, f"S0-two {a.items.name}", step)


if __name__ == "__main__":
    sys.exit(main())
