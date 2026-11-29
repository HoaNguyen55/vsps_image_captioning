"""G3, the registered dev pilot (COMPUTE_PLAN v3 row G3, cap 20 h; prereg §2, §4.5, K4), as one job with one clock.

  clock          --root G3                               writes G3/launch.json once: t0, job G3, cap_h 20.0
  train          --root G3 --k0 K0 --k0-sha SHA --store-dir DIR --arm S1|S2|A-1 --out DIR
  decode         --root G3 -- <g12.py decode arguments>          (g12.py unchanged, after the cap check)
  parity-decode  --root G3 -- <g12.py parity-decode arguments>
  end            --root G3                               writes G3/end.json once
  h5             --k0 K0 --k0-sha SHA --store-dir DIR --arm S2 --out DIR      CC-504 H5, before G3's t0
  smoke8         --snapshot SNAP --images DIR --names F1..F5 --out DIR       CC-534 N4, before G3's t0

Clock (K4; ERRATUM_O31_2 E7). Every step of the job needs ROOT/launch.json and refuses after a STOP.json (no resume
without a ruling). A step that would start at or after t0 + 20 h writes STOP.json and exits 4; a running step is
stopped the same way when the cap is reached.
Train (ERRATUM_O31_1 E5, E8). P1's k0.json must have the sha of the P1 record, the 30 points (points.check_p1) and K0
PASS. The arm's store is k0.json's s1 (S1), decision.op_star (S2) or decision.op_mid (A-1). Its sft.jsonl must have
the sha256 k0.json reports, as must the other two. N_steps = 2 x floor(rows_S1 / 8) over every row of S1's store, at
seed 42. train.check and train.launch run unchanged. ROOT/train_<arm>.json records the shas, N_steps and global_step
(the last "step" of the trainer's metrics.jsonl), which must equal N_steps; the output folder must not exist.
Decodes: S0, S1, S2 and A-1 (parity-decode: the Q13 systems S0, S1, S2); decode only on the pinned KTVIC test 558 or
UIT-ViIC test 231 list (G-1), at the batch of ROOT/Q13/parity.json (G-3); parity-decode only on the pinned 50-image
list into ROOT/Q13 (ERRATUM_O31_8 E8-2); a student only with the adapter whose sha its train_<arm>.json records. Records (CD-7,
CC-529 N5): <out>.g3.json for decode and OUT/<system>.g3.json for parity-decode, with start and end stamps and the
seconds per decoded image.
h5 and smoke8 run in their own folders, outside the G3 clock, on a GPU free of registered steps. h5 trains N_steps(16)
= 4 steps on the 16 longest rows of the arm's store and checks global_step; smoke8 decodes one batch of 8 copies of the
largest smoke image, resized in memory to the 512-visual-token cap. Both record the peak GPU memory.
Numbers and shas only; no caption or training text is printed or recorded.
"""
import argparse
import hashlib
import json
import math
import os
import sys
import threading
import time
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, os.environ.get("O31_SRC", str(HERE / "src")))  # O31_SRC: tests only

from o31 import REUSED, decode, points, probe, train  # noqa: E402

JOB, CAP_H, SEED = "G3", 20.0, 42  # COMPUTE_PLAN v3 G3 cap; the dev seed (prereg §2)
ARM_ENTRY = {"S1": "s1", "S2": "op_star", "A-1": "op_mid"}  # S1 retrained; S2 at OP*; S2's recipe at OP_mid (A-1)
H5_ROWS, SMOKE_BATCH = 16, 8
TIER1 = {REUSED["data/lb/sets/ktvic_test.tsv"], REUSED["data/lb/sets/uitviic_test.tsv"]}  # G-1: the tier-1 lists
DECODE_ARMS = {"decode": ("S0", "S1", "S2", "A-1"), "parity-decode": decode.SYSTEMS}  # G3's arms; Q13 systems
PARITY50 = "9baaafcfae218df24f7821db46bbcbbbfccf3626ba2b9888d585e369d9cf9720"  # ERRATUM_O31_8 E8-2: ktvic_test.tsv rows 1-50


def sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def utc(t: float) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))


def write_once(path: Path, rec: dict) -> None:
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o444)  # refuses an existing file
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(rec) + "\n")


def peak_gib():
    """(peak allocated, card total) in GiB on cuda:0, or (None, None) without a GPU."""
    try:
        import torch
        if not torch.cuda.is_initialized():  # never opens a CUDA context itself (tests on a GPU host in use)
            return None, None
        return torch.cuda.max_memory_allocated(0) / 2 ** 30, torch.cuda.get_device_properties(0).total_memory / 2 ** 30
    except ImportError:
        return None, None


# ------------------------------------------------------------------ the G3 clock (K4)
def clock_t0(root: Path) -> float:
    lf = Path(root) / "launch.json"
    if not lf.exists():
        raise SystemExit(f"REFUSED {lf} does not exist: G3's clock is written first (g3.py clock)")
    rec = json.loads(lf.read_text())
    if rec.get("job") != JOB or rec.get("cap_h") != CAP_H:
        raise SystemExit(f"REFUSED {lf} is not G3's clock (job G3, cap 20 h)")
    return rec["t0"]


def guarded(root: Path, step: str, fn):
    """Run one step of G3 under its cap; returns fn's result, or 4 with STOP.json if the cap has been reached."""
    root = Path(root)
    probe._stopped(root)
    t0 = clock_t0(root)
    left = t0 + CAP_H * 3600 - time.time()
    if left <= 0:
        return probe.halt(root, 4, f"CAP_STOP before {step}: G3 cap {CAP_H} h from launch.json t0")

    def cap_hit():
        probe.halt(root, 4, f"CAP_STOP during {step}: G3 cap {CAP_H} h from launch.json t0")
        os._exit(4)
    timer = threading.Timer(left, cap_hit)
    timer.daemon = True
    timer.start()
    try:
        return fn()
    finally:
        timer.cancel()


def cmd_clock(a) -> int:
    a.root.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    try:
        write_once(a.root / "launch.json", {"t0": t0, "t0_utc": utc(t0), "job": JOB, "cap_h": CAP_H})
    except FileExistsError:
        raise SystemExit(f"REFUSED {a.root / 'launch.json'} exists: G3's clock is written once") from None
    print(json.dumps({"job": JOB, "t0_utc": utc(t0), "cap_h": CAP_H}))
    return 0


def cmd_end(a) -> int:
    t0, t1 = clock_t0(a.root), time.time()
    try:
        write_once(a.root / "end.json", {"end": t1, "end_utc": utc(t1), "t0": t0, "wall_h": (t1 - t0) / 3600,
                                         "stopped": (a.root / probe.STOP).exists()})
    except FileExistsError:
        raise SystemExit("REFUSED end.json exists") from None
    return 0


# ------------------------------------------------------------------ training (E5, E8)
def arms(k0_path: Path, k0_sha: str, store_dir: Path) -> tuple[dict, int]:
    """{arm: {store, sft_sha256, dir}} for S1, S2 and A-1, each store sha-checked against P1's k0.json, and rows_S1."""
    raw = Path(k0_path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != k0_sha:
        raise SystemExit("REFUSED k0.json differs from the sha of the P1 record")
    k0 = json.loads(raw.decode("utf-8"))
    points.check_p1(k0)
    d = k0["decision"]
    if d.get("pass") is not True:
        raise SystemExit("REFUSED K0 FAIL in P1's k0.json: no G3 SFT (prereg §4.5; COMPUTE_PLAN G3 gate)")
    out = {}
    for arm, key in ARM_ENTRY.items():
        e = k0["s1"] if key == "s1" else d[key]
        f = Path(store_dir) / e["store"] / "sft.jsonl"
        if not f.is_file() or sha(f) != e["sft_sha256"]:
            raise SystemExit(f"REFUSED the {arm} store is not the sft.jsonl whose sha256 k0.json reports (E5)")
        out[arm] = {"store": e["store"], "sft_sha256": e["sft_sha256"], "dir": f.parent}
    rows = sum(1 for x in (out["S1"]["dir"] / "sft.jsonl").read_text(encoding="utf-8").splitlines() if x.strip())
    if rows != k0["s1"].get("rows"):
        raise SystemExit("REFUSED S1's store row count differs from k0.json's s1 rows")
    return out, rows


def global_step(out: Path):
    """The trainer's global_step: the "step" of the last row of metrics.jsonl (train_stage2 dumps log_history)."""
    f = Path(out) / "metrics.jsonl"
    rows = [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()] if f.exists() else []
    return rows[-1].get("step") if rows else None


def fresh(out: Path) -> None:
    if Path(out).exists() and any(Path(out).iterdir()):
        raise SystemExit(f"REFUSED {out} is not empty: a G3 SFT run is never resumed or overwritten (E7, K4)")


def sft(cfg: dict, out: Path, rec_path: Path, extra: dict, run) -> int:
    """train.launch(cfg) through run(fn); then the E8 record; rc 3 if global_step != N_steps."""
    t1 = time.time()
    rc = run(lambda: train.launch(cfg))
    t2 = time.time()
    gs = global_step(out)
    ad = Path(out) / "adapter_model.safetensors"
    pk, tot = peak_gib()
    write_once(rec_path, {**extra, "seed": cfg["seed"], "n_steps": cfg["steps"], "global_step": gs,
                          "global_step_equals_n_steps": gs == cfg["steps"], "rc": rc,
                          "adapter_sha256": sha(ad) if ad.exists() else None, "start_utc": utc(t1), "end_utc": utc(t2),
                          "wall_s": t2 - t1, "peak_allocated_gib": pk, "card_gib": tot})
    if rc:
        return rc
    if gs != cfg["steps"]:
        print(f"FAULT global_step {gs} != N_steps {cfg['steps']} (ERRATUM_O31_1 E8)")
        return 3
    return 0


def cmd_train(a) -> int:
    t0 = clock_t0(a.root)
    st, rows = arms(a.k0, a.k0_sha, a.store_dir)
    rec_path = a.root / f"train_{a.arm}.json"
    if rec_path.exists():
        raise SystemExit(f"REFUSED {rec_path} exists")
    fresh(a.out)
    cfg = train.check({"arm": a.arm, "seed": SEED, "data": str(st[a.arm]["dir"]), "out": str(a.out),
                       "steps": train.n_steps(rows), "rows_s1": rows})
    extra = {"arm": a.arm, "store": st[a.arm]["store"], "store_sha256": st[a.arm]["sft_sha256"], "k0_sha256": a.k0_sha,
             "rows_s1": rows, "launch_t0": t0}
    return sft(cfg, a.out, rec_path, extra, lambda fn: guarded(a.root, f"train {a.arm}", fn))


def cmd_h5(a) -> int:
    """CC-504 H5: global_step = N_steps under transformers 4.51.3, on the 16 longest rows of the arm's store."""
    st, _rows = arms(a.k0, a.k0_sha, a.store_dir)
    a.out.mkdir(parents=True, exist_ok=True)
    if (a.out / "h5.json").exists():
        raise SystemExit("REFUSED h5.json exists")
    lines = [x for x in (st[a.arm]["dir"] / "sft.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    pick = sorted(sorted(range(len(lines)), key=lambda i: (-len(json.loads(lines[i])["response"]), i))[:H5_ROWS])
    if len(pick) != H5_ROWS:
        raise SystemExit(f"REFUSED the store has fewer than {H5_ROWS} rows")
    data = a.out / "data"
    data.mkdir()
    (data / "sft.jsonl").write_text("".join(lines[i] + "\n" for i in pick), encoding="utf-8")
    fresh(a.out / "adapter")
    cfg = train.check({"arm": a.arm, "seed": SEED, "data": str(data), "out": str(a.out / "adapter"),
                       "steps": train.n_steps(H5_ROWS), "rows_s1": H5_ROWS})
    extra = {"check": "H5", "arm": a.arm, "store_sha256": st[a.arm]["sft_sha256"], "rows": H5_ROWS,
             "max_response_chars": max(len(json.loads(lines[i])["response"]) for i in pick)}
    return sft(cfg, a.out / "adapter", a.out / "h5.json", extra, lambda fn: fn())


# ------------------------------------------------------------------ decodes under the clock (CD-7, CC-529 N5)
def _arg(rest: list, flag: str) -> str:
    if rest.count(flag) != 1 or rest.index(flag) + 1 >= len(rest):
        raise SystemExit(f"REFUSED the g12.py arguments must name {flag} once")
    return rest[rest.index(flag) + 1]


def cmd_g12(a, cmd: str) -> int:
    sys.path.insert(0, str(HERE))
    import g12

    rest = a.rest[1:] if a.rest[:1] == ["--"] else a.rest
    system, out, items = _arg(rest, "--system"), Path(_arg(rest, "--out")), Path(_arg(rest, "--items"))
    n = len(decode.read_items(items))
    if system not in DECODE_ARMS[cmd]:
        raise SystemExit(f"REFUSED {system} is not a G3 system for {cmd}")
    if cmd == "decode" and sha(items) not in TIER1:
        raise SystemExit("REFUSED a G3 decode uses the pinned KTVIC test 558 or UIT-ViIC test 231 list (G-1)")
    q13 = (Path(a.root) / "Q13").resolve()
    if cmd == "parity-decode" and (sha(items) != PARITY50 or out.resolve() != q13):
        raise SystemExit("REFUSED the Q13 check decodes the pinned 50-image list into ROOT/Q13 (ERRATUM_O31_8 E8-2)")
    if cmd == "decode":
        q13_rec = Path(_arg(rest, "--parity-record"))
        if q13_rec.resolve() != q13 / "parity.json" or not q13_rec.is_file() \
                or str(json.loads(q13_rec.read_text()).get("batch")) != _arg(rest, "--batch"):
            raise SystemExit("REFUSED a G3 decode runs at the batch of G3's own Q13 record ROOT/Q13/parity.json (G-3)")
    if system != "S0":
        trained_adapter(a.root, system, Path(_arg(rest, "--adapter")))
    rec_path = Path(str(out) + ".g3.json") if cmd == "decode" else out / f"{system}.g3.json"
    n_dec = n if cmd == "decode" else 2 * n  # parity-decode: batch 1 and batch 8 over the same images
    t0 = clock_t0(a.root)
    if rec_path.exists():
        raise SystemExit(f"REFUSED {rec_path} exists")
    t1 = time.time()
    rc = guarded(a.root, f"{cmd} {system}", lambda: g12.main([cmd, *rest]))
    t2 = time.time()
    pk, tot = peak_gib()
    rec_path.parent.mkdir(parents=True, exist_ok=True)
    write_once(rec_path, {"job": JOB, "cmd": cmd, "system": system, "n_images": n, "n_decodes": n_dec, "rc": rc,
                          "launch_t0": t0, "start_utc": utc(t1), "end_utc": utc(t2), "wall_s": t2 - t1,
                          "s_per_image": (t2 - t1) / n_dec, "peak_allocated_gib": pk, "card_gib": tot})
    return rc


def trained_adapter(root: Path, arm: str, adapter: Path) -> None:
    """A G3 student decodes only with the adapter that G3 trained for that arm (train_<arm>.json, E8 met)."""
    f = Path(root) / f"train_{arm}.json"
    rec = json.loads(f.read_text()) if f.exists() else {}
    if rec.get("rc") != 0 or rec.get("global_step_equals_n_steps") is not True:
        raise SystemExit(f"REFUSED no complete G3 training record for {arm}")
    if sha(Path(adapter) / "adapter_model.safetensors") != rec.get("adapter_sha256"):
        raise SystemExit(f"REFUSED the adapter is not the one G3 trained for {arm}")


# ------------------------------------------------------------------ CC-534 N4: one full batch of 8 at the token cap
def cmd_smoke8(a) -> int:
    from PIL import Image

    probe.explored(a.names, a.images)
    a.out.mkdir(parents=True, exist_ok=True)
    if (a.out / "smoke8.json").exists():
        raise SystemExit("REFUSED smoke8.json exists")
    ims = [Image.open(a.images / n).convert("RGB") for n in a.names]
    big = max(ims, key=lambda im: im.width * im.height)
    s = math.sqrt(decode.SETTINGS["max_pixels"] / (big.width * big.height))
    if s > 1:  # in memory only: the processor then caps it at 512 visual tokens, the longest prompt class
        big = big.resize((math.ceil(big.width * s), math.ceil(big.height * s)))
    model, proc, info = decode.load_student(a.snapshot, None)
    gen = decode.make_generate(model, proc, decode.PROMPTS["vi"])
    rows = gen([big] * SMOKE_BATCH)
    pk, tot = peak_gib()
    ok = len(rows) == SMOKE_BATCH and all(r[1] for r in rows)
    write_once(a.out / "smoke8.json", {**info, "batch": SMOKE_BATCH, "pixels": [big.width, big.height],
                                       "n_tokens": [len(r[0]) for r in rows], "hit_max": [r[2] for r in rows],
                                       "nonempty": all(r[1] for r in rows), "peak_allocated_gib": pk,
                                       "card_gib": tot, "ok": ok,
                                       "image_sha256": {n: sha(a.images / n) for n in a.names}})
    print(json.dumps({"smoke8": ok, "peak_allocated_gib": pk}))
    return 0 if ok else 2


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("clock", "end"):
        sub.add_parser(name).add_argument("--root", type=Path, required=True)
    for name in ("train", "h5"):
        t = sub.add_parser(name)
        if name == "train":
            t.add_argument("--root", type=Path, required=True)
        t.add_argument("--k0", type=Path, required=True)
        t.add_argument("--k0-sha", required=True)
        t.add_argument("--store-dir", type=Path, required=True)
        t.add_argument("--arm", choices=sorted(ARM_ENTRY), required=True)
        t.add_argument("--out", type=Path, required=True)
    for name in ("decode", "parity-decode"):
        d = sub.add_parser(name)
        d.add_argument("--root", type=Path, required=True)
        d.add_argument("rest", nargs=argparse.REMAINDER)
    s = sub.add_parser("smoke8")
    s.add_argument("--snapshot", type=Path, required=True)
    s.add_argument("--images", type=Path, required=True)
    s.add_argument("--names", nargs="+", required=True)
    s.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    if a.cmd in ("decode", "parity-decode"):
        return cmd_g12(a, a.cmd)
    return {"clock": cmd_clock, "end": cmd_end, "train": cmd_train, "h5": cmd_h5, "smoke8": cmd_smoke8}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
