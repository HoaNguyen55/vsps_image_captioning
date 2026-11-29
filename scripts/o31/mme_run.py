"""M3 MME decode (CODE_NEEDS C18, C57), GPU on the investigator's PC, after the G3 read with K1 not fired (G-5), as the job
M3 (cap 2 h), only if M3 is kept (CD-9) and only after the laptop overlap pass; S0, S1 or S2 (seed 42) at batch 1:

    $PY -I -B mme_run.py --system S0|S1|S2 --root JOB --k1 K1 --k1-sha S --g3-launch L [--modules R ...]
        --pin PIN.json --items mme_items.jsonl --overlap mme_overlap.json --snapshot SNAP
        [--adapter DIR --train-record G3/train_<arm>.json] --images DIR --out PREFIX

mme_items.jsonl rows (made at pin time from the pinned copy): {id, image, sha256, subtask, question, answer}. Refuses:
M3 dropped; no complete pin record, terms not allowing the use, the items file not among the pinned files, or a pin
record not earlier than this job's t0 (CD-10: before the first MME output); an item the laptop pass did not keep; an
image whose bytes differ from its sha; a student adapter other than the one G3 trained. Decoding: MME's own question
text, greedy, 10 new tokens, bf16 base, batch 1. Writes <out>.rows.jsonl (PC only: outputs) and <out>.run.json (counts,
shas, the pin stamp and whether it precedes G3's t0). Ported from pkg4.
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

from o31 import decode, jobs, mme, modules  # noqa: E402

JOB = "M3"


def sha(p) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def plan(a) -> tuple[list[dict], dict]:
    jobs.require_k1_not_fired(a.k1, a.k1_sha, a.system)
    recs = [json.loads(Path(r).read_text(encoding="utf-8")) for r in (a.modules or [])]
    modules.require_kept("M3", recs, a.g3_launch)
    pin = mme.check_pin(json.loads(a.pin.read_text(encoding="utf-8")), a.items, modules.g3_t0(a.g3_launch))
    items = [json.loads(x) for x in a.items.read_text(encoding="utf-8").splitlines() if x.strip()]
    mme.require_cleared([it["image"] for it in items], json.loads(a.overlap.read_text()))
    decode.check({"system": a.system, "batch": 1, "lang": "vi", "adapter": a.adapter})
    if a.system != "S0":
        tr = json.loads(a.train_record.read_text()) if a.train_record else {}
        if tr.get("arm") != a.system or tr.get("rc") != 0 or tr.get("global_step_equals_n_steps") is not True \
                or sha(Path(a.adapter) / "adapter_model.safetensors") != tr.get("adapter_sha256"):
            raise SystemExit(f"REFUSED the adapter is not the one G3 trained for {a.system}")
    return items, pin


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--system", choices=("S0", "S1", "S2"), required=True)
    for k in ("root", "k1", "g3-launch", "pin", "items", "overlap", "snapshot", "images", "out"):
        ap.add_argument(f"--{k}", type=Path, required=True)
    ap.add_argument("--k1-sha", required=True)
    ap.add_argument("--modules", type=Path, nargs="*")
    ap.add_argument("--adapter", type=Path)
    ap.add_argument("--train-record", type=Path)
    a = ap.parse_args(argv)
    items, pin = plan(a)
    rec_path = Path(str(a.out) + ".run.json")
    if rec_path.exists():
        raise SystemExit(f"REFUSED {rec_path} exists")
    lj = Path(a.root) / "launch.json"
    t_ref = json.loads(lj.read_text())["t0"] if lj.exists() else time.time()
    if pin["pin_time"] >= t_ref:  # before the clock, so a refused launch starts no cap clock
        raise SystemExit("REFUSED M3 is NOT RUN: the pin record is not earlier than the first MME output (CD-10)")
    jobs.clock(a.root, JOB)

    def step():
        from PIL import Image

        model, proc, info = decode.load_student(a.snapshot, a.adapter)
        t1 = time.time()
        rows = []
        for it in items:
            raw = (a.images / it["image"]).read_bytes()
            if hashlib.sha256(raw).hexdigest() != it["sha256"]:
                raise SystemExit(f"FAULT {it['image']}: sha256 differs from the pinned item")
            gen = decode.make_generate(model, proc, it["question"], max_new_tokens=mme.MAX_NEW)
            _ids, out, _hit = gen([Image.open(a.images / it["image"]).convert("RGB")])[0]
            rows.append({"id": it["id"], "image": it["image"], "subtask": it["subtask"], "answer": it["answer"],
                         "output": out})
        Path(str(a.out) + ".rows.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
        img = mme.image_rows(rows)
        t2 = time.time()
        jobs.write_once(rec_path, {**info, "system": a.system, "job": JOB, "n_items": len(rows), "n_images": len(img),
                                   "max_new_tokens": mme.MAX_NEW, "items_sha256": sha(a.items),
                                   "pin": {k: v for k, v in pin.items() if k != "pin_time"},
                                   "start_utc": jobs.utc(t1), "end_utc": jobs.utc(t2), "wall_s": t2 - t1})
        return 0
    return jobs.guarded(a.root, JOB, f"MME {a.system}", step)


if __name__ == "__main__":
    sys.exit(main())
