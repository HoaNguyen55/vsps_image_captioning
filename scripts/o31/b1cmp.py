"""CC-529 N2 / CC-532 ruling 4 and W3: batch-1 comparison of the O31 decoder with FAIR's evaluate.generate.

Runs on the investigator's PC before the first g12.py parity-decode or decode call, on a GPU free of every registered
step, with $PY (transformers 4.51.3) and HF_HUB_OFFLINE=1, on the five H-G smoke images (probe.explored custody):

  $PY -I -B b1cmp.py evaluate --snapshot SNAP --images DIR --names F1..F5 --out OUT   process A
  $PY -I -B b1cmp.py decode   --snapshot SNAP --images DIR --names F1..F5 --out OUT   process B
  $PY -I -B b1cmp.py compare  --out OUT                                                -> OUT/b1cmp.json

A: scripts/evaluate.py (sha-pinned, imported through repo()) runs generate() unchanged, with stand-ins for
file_names() and KTVIC only (the five names; OUT/ktvic/images -> the smoke folder); it loads the base by hub id from
the HF cache, which stage1.check_qwen first binds to the pinned snapshot. The generated ids are taken from the
argument of processor.batch_decode. B: decode.load_student(SNAP, None) and make_generate(PROMPTS["vi"]) at batch 1.
Token ids stay in OUT/a.ids.json and OUT/b.ids.json on the PC. OUT/b1cmp.json, the record that is pulled, holds per
image: ids equal, the first differing position, the two token counts, the sha256 of each id list and whether each
caption is non-empty; never caption text. Exit 0 iff every image is token-equal; any mismatch goes to a ruling.
"""
import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, os.environ.get("O31_SRC", str(HERE / "src")))  # O31_SRC: tests only

from o31 import decode, probe, repo  # noqa: E402

MAX_NEW, MAX_VISION = 160, 512  # evaluate.py defaults; decode.SETTINGS holds the same


def ids_sha(ids: list) -> str:
    return hashlib.sha256(json.dumps([int(t) for t in ids]).encode()).hexdigest()


def first_diff(a: list, b: list):
    if a == b:
        return None
    return next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))


def _start(a, tag: str) -> Path:
    if os.environ.get("HF_HUB_OFFLINE") != "1":
        raise SystemExit("REFUSED HF_HUB_OFFLINE=1 is required")
    probe.explored(a.names, a.images)
    a.out.mkdir(parents=True, exist_ok=True)
    f = a.out / f"{tag}.ids.json"
    if f.exists():
        raise SystemExit(f"REFUSED {f} exists")
    return f


def _write(f: Path, ids: dict, nonempty: dict) -> None:
    f.write_text(json.dumps({"ids": ids, "nonempty": nonempty}) + "\n")


def run_evaluate(a, ev=None) -> int:
    """Process A: evaluate.generate unchanged; only file_names, KTVIC and the id capture are stand-ins."""
    f = _start(a, "a")
    if ev is None:
        from o31 import stage1

        stage1.check_qwen(a.snapshot)  # the HF-cache snapshot is the pinned revision (refs/main, file pins)
        repo()
        import evaluate as ev
    kt = a.out / "ktvic"
    (kt).mkdir(exist_ok=True)
    if not (kt / "images").exists():
        (kt / "images").symlink_to(Path(a.images).resolve(), target_is_directory=True)
    ev.KTVIC = kt
    ev.file_names = lambda split: {n: n for n in a.names}
    real_load, got = ev.load_model, []

    def load_model(args):
        model, proc = real_load(args)
        real_bd = proc.batch_decode

        def batch_decode(ids, *x, **k):
            got.append([int(t) for t in ids[0].tolist()])
            return real_bd(ids, *x, **k)
        proc.batch_decode = batch_decode
        return model, proc
    ev.load_model = load_model
    args = argparse.Namespace(split="o31_b1cmp", model=None, adapter=None, four_bit=False, tags=None,
                              max_new_tokens=MAX_NEW, max_vision_tokens=MAX_VISION,
                              prompt_text=ev.PROMPTS["detailed"])
    caps = ev.generate(args, list(a.names))
    if len(got) != len(a.names):
        raise SystemExit("FAULT the id capture did not see one batch_decode call per image")
    _write(f, dict(zip(a.names, got)), {n: bool(caps[n][0]) for n in a.names})
    return 0


def run_decode(a) -> int:
    """Process B: the O31 decoder at batch 1."""
    from PIL import Image

    f = _start(a, "b")
    model, proc, _info = decode.load_student(a.snapshot, None)
    gen = decode.make_generate(model, proc, decode.PROMPTS["vi"])
    ids, ne = {}, {}
    for n in a.names:
        (row,) = gen([Image.open(a.images / n).convert("RGB")])
        ids[n], ne[n] = row[0], bool(row[1])
    _write(f, ids, ne)
    return 0


def compare(out: Path) -> int:
    A, B = (json.loads((out / f"{t}.ids.json").read_text()) for t in ("a", "b"))
    if A["ids"].keys() != B["ids"].keys():
        raise SystemExit("FAULT the two processes decoded different images")
    per = {}
    for n in sorted(A["ids"]):
        x, y = A["ids"][n], B["ids"][n]
        per[n] = {"ids_equal": x == y, "first_diff": first_diff(x, y), "n_tokens_evaluate": len(x),
                  "n_tokens_decode": len(y), "sha256_evaluate": ids_sha(x), "sha256_decode": ids_sha(y),
                  "nonempty_evaluate": A["nonempty"][n], "nonempty_decode": B["nonempty"][n]}
    ok = all(v["ids_equal"] for v in per.values())
    rec = {"check": "CC-532 W3 batch-1 comparison", "all_equal": ok, "n": len(per), "per_image": per}
    (out / "b1cmp.json").write_text(json.dumps(rec, indent=1) + "\n")
    print(json.dumps({"all_equal": ok, "n": len(per)}))
    return 0 if ok else 2


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("evaluate", "decode"):
        p = sub.add_parser(name)
        p.add_argument("--snapshot", type=Path, required=True)
        p.add_argument("--images", type=Path, required=True)
        p.add_argument("--names", nargs="+", required=True)
        p.add_argument("--out", type=Path, required=True)
    sub.add_parser("compare").add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    if a.cmd == "compare":
        return compare(a.out)
    return run_evaluate(a) if a.cmd == "evaluate" else run_decode(a)


if __name__ == "__main__":
    sys.exit(main())
