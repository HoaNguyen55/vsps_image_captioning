"""C-VCD of E-B4 at tier 1 (CODE_NEEDS C08, C30, C55) and M8's C-VCD arms (C45), GPU on the investigator's PC, after the
G3 read with K1 not fired (G-5):

    $PY -I -B cvcd.py --arm C-VCD|C-VCD@a0.5|C-VCD@a2 --root JOB --k1 K1 --k1-sha S [--modules R ... --g3-launch L]
                      --snapshot SNAP --items TSV --images DIR --out PREFIX

C-VCD is its own job C-VCD-t1 (cap 2 h) on the pinned KTVIC test 558 or UIT-ViIC test 231 list; M8's arms run in the job
M8 (cap 2 h) on UIT-ViIC test 231 only, and only if M8 is kept (CD-9 records against G3's launch.json t0). alpha 1, beta
0.1, noise step 500, noise seed 42 per image, greedy, 160 tokens, batch 1, the S0 prompt, decode.load_student's bf16
base and processor (CD-8). Writes <out>.preds.json (PC only) and <out>.run.json (settings, noise_form, visual_tokens,
port sha, shas, counts, stamps, hit_max share; no text). Ported from pkg3.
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

from o31 import REUSED, decode, jobs, modules, report_rows, vcd  # noqa: E402

TIER1 = {REUSED["data/lb/sets/ktvic_test.tsv"], REUSED["data/lb/sets/uitviic_test.tsv"]}
UIT = REUSED["data/lb/sets/uitviic_test.tsv"]


def gate(a) -> tuple[str, float]:
    jobs.require_k1_not_fired(a.k1, a.k1_sha)
    alpha = vcd.alpha_of(a.arm)
    items_sha = jobs.sha(a.items)
    if a.arm == "C-VCD":
        if items_sha not in TIER1:
            raise SystemExit("REFUSED C-VCD at tier 1 decodes the pinned KTVIC test 558 or UIT-ViIC test 231 list")
        return "C-VCD-t1", alpha
    if items_sha != UIT:
        raise SystemExit("REFUSED M8 decodes UIT-ViIC test 231 only (no tier-2 decode)")
    if a.g3_launch is None:
        raise SystemExit("REFUSED M8 needs G3's launch.json for its keep-or-drop check (CD-9)")
    recs = [json.loads(Path(r).read_text(encoding="utf-8")) for r in (a.modules or [])]
    modules.require_kept("M8", recs, a.g3_launch)
    return "M8", alpha


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--arm", required=True)
    for k in ("root", "k1", "snapshot", "items", "images", "out"):
        ap.add_argument(f"--{k}", type=Path, required=True)
    ap.add_argument("--k1-sha", required=True)
    ap.add_argument("--modules", type=Path, nargs="*")
    ap.add_argument("--g3-launch", type=Path)
    a = ap.parse_args(argv)
    job, alpha = gate(a)
    rec_path = Path(str(a.out) + ".run.json")
    if rec_path.exists():
        raise SystemExit(f"REFUSED {rec_path} exists")
    decode.check({"system": "S0", "batch": vcd.SETTINGS["batch"], "lang": "vi", "adapter": None})
    prompt = decode.PROMPTS["vi"]

    def step():
        model, proc, info = decode.load_student(a.snapshot, None)
        tokens = vcd.visual_budget(proc)
        t1 = time.time()
        res = decode.run(vcd.make_vcd_generate(model, proc, prompt, alpha=alpha), decode.read_items(a.items), a.images,
                         a.out, vcd.SETTINGS["batch"])
        t2 = time.time()
        jobs.write_once(rec_path, {
            **info, "system": a.arm, "job": job, "settings": {**vcd.SETTINGS, "alpha": alpha},
            "noise_form": vcd.NOISE_FORM, "visual_tokens": tokens, "port_sha256": vcd.PORT_SHA,
            "prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest(), "preds_sha256": res["sha256"], "n": res["n"],
            "hit_max": report_rows.hit_max_share(res["rows"]), "start_utc": jobs.utc(t1), "end_utc": jobs.utc(t2),
            "wall_s": t2 - t1, "s_per_image": (t2 - t1) / res["n"]})
        return 0
    return jobs.guarded(a.root, job, a.arm, step)


if __name__ == "__main__":
    sys.exit(main())
