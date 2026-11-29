"""XLING-AGREE GPU runner, round 2 (ruling CC-545 X1-X5): fresh vi, en and vp detailed captions of Qwen2.5-VL-7B-Instruct
on Karpathy-train images.

    python3 -I -B -m xling.decode draw    --karpathy dataset_coco.zip --uit-ids uitviic_all_ids.txt --out RUN --count-ids M0.txt
    python3 -I -B -m xling.decode prepare --run RUN --w25 w25.json --images DIR --expect-sha IMAGES.sha256 --count-ids M0.txt
    python3 -I -B -m xling.decode smoke   --run RUN --snapshot SNAPSHOT
    python3 -I -B -m xling.decode run     --run RUN --snapshot SNAPSHOT

Pool (ledger line L-545c): the Karpathy split "train" ids minus every UIT-ViIC id, sorted, shuffled with seed 20261128;
the first 3,000 are drawn first; the W25 pass of L-545a's clause then runs on the drawn images (outside this code) and a
hit leaves the pool without replacement. Registered settings (PILOT_PREREG.md section 3): Qwen/Qwen2.5-VL-7B-Instruct @
cc594898, bf16, sdpa, device {"": 0}, greedy, batch 1, max_new_tokens 160, chat template [image, text], the pixel budget
of scripts/coco_probe.py (min 256, max 1024 visual tokens of 28x28 px). Each image is decoded in the order vi, en, vp,
so a cap stop leaves one common prefix. Cap: 12 h wall time from launch.json t0 (smoke included); STOP.json is never
resumed. Every decode runs on the one card named in RUN/gpu.txt before the smoke. Logs print counts and times only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import sys
import time
import zipfile
from pathlib import Path

SEED = 20261128
N_DRAW = 3000
CAP_H = 12.0
P = 28 * 28
MAX_NEW = 160
PROMPTS = {"vi": "Mô tả chi tiết bức ảnh này bằng tiếng Việt.",  # the stored run's prompt (evaluate.PROMPTS["detailed"])
           "en": "Describe this image in detail in English.",  # evaluate.PROMPTS["detailed_en"]
           "vp": "Hãy mô tả thật chi tiết những gì có trong bức ảnh này."}  # same-language control, fixed in round 1
ARMS = ("vi", "en", "vp")
PIXELS = (256 * P, 1024 * P)  # scripts/coco_probe.py
CARDS = ("RTX 3090", "RTX 4090")  # CC-545 X5: one of these, named before the smoke
STOP = "STOP.json"
PIN = {"karpathy_zip": "4cfd70132527b80933105e5829dc9034eaab9573482e2e680abbab6130244817",  # L-545c
       "m0_ids": "91db7e2fbb3d479f79ed19fca4aa100399730910cd7511f832576350f26f9b63"}  # VSPS-J M0 dev-touched ids
PINS = json.loads((Path(__file__).resolve().parent / "data" / "model_pins.json").read_text())["qwen25vl_7b"]


def sha_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def git_blob_sha1(p: Path) -> str:
    data = Path(p).read_bytes()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def check_snapshot(snapshot: Path) -> None:
    """The snapshot folder is .../snapshots/<pinned revision> and every pinned file has its registered hash."""
    if Path(snapshot).name != PINS["revision"]:
        raise SystemExit(f"FAULT snapshot folder is not the pinned revision {PINS['revision'][:8]}")
    bad = [rel for rel, pin in PINS["files"].items()
           if not (Path(snapshot) / rel).is_file()
           or (sha_file if pin["kind"] == "sha256" else git_blob_sha1)(Path(snapshot) / rel) != pin["hash"]]
    if bad:
        raise SystemExit(f"FAULT {len(bad)} pinned model file(s) missing or changed, e.g. {bad[:3]}")


def pinned(path: Path, key: str) -> Path:
    if sha_file(path) != PIN[key]:
        raise SystemExit(f"FAULT {key}: sha256 differs from the pin {PIN[key][:8]}")
    return path


def ids_of(path: Path) -> set[int]:
    return {int(x) for x in path.read_text().split()}


# ------------------------------------------------------------------ draw and prepare (CPU)
def work_order(ids, seed: int = SEED) -> list[int]:
    out = sorted(ids)
    random.Random(seed).shuffle(out)
    return out


def draw(karpathy: Path, uit_ids: Path, out: Path, count_ids: Path) -> dict:
    """L-545c: Karpathy "train" minus every UIT-ViIC id, sorted, seeded shuffle, first N_DRAW; written before W25."""
    if (out / "drawn.txt").exists():
        raise SystemExit("REFUSED drawn.txt exists; the draw is made once")
    m0 = ids_of(pinned(count_ids, "m0_ids"))  # both pins before any write
    imgs = json.loads(zipfile.ZipFile(pinned(karpathy, "karpathy_zip")).read("dataset_coco.json"))["images"]
    train = {im["cocoid"] for im in imgs if im["split"] == "train"}
    other = {im["cocoid"] for im in imgs if im["split"] != "train"}  # Karpathy test, val and restval: never drawn
    folder = {im["cocoid"]: im.get("filepath") for im in imgs}
    uit = ids_of(uit_ids)
    if not uit & train:
        raise SystemExit("FAULT no UIT-ViIC id lies in Karpathy train; the staged id list cannot be the full UIT-ViIC list")
    drawn = work_order(train - uit)[:N_DRAW]
    if len(drawn) != N_DRAW or set(drawn) & (other | uit) or any(folder[i] != "train2014" for i in drawn):
        raise SystemExit("FAULT the draw is not 3,000 train2014 ids outside Karpathy test, val, restval and UIT-ViIC")
    out.mkdir(parents=True, exist_ok=True)
    (out / "drawn.txt").write_text("".join(f"{i}\n" for i in drawn))
    rec = {"seed": SEED, "n_draw": N_DRAW,
           "counts": {"karpathy_train": len(train), "uit_ids_listed": len(uit), "uit_in_train_removed": len(uit & train),
                      "pool": len(train - uit), "drawn": len(drawn),
                      "counted_ids_drawn": len(set(drawn) & m0)},
           "inputs": {"karpathy_zip": sha_file(karpathy), "uit_ids": sha_file(uit_ids), "drawn": sha_file(out / "drawn.txt")}}
    (out / "draw.json").write_text(json.dumps(rec, indent=1) + "\n")
    print(json.dumps(rec["counts"]))
    return rec


def prepare(run: Path, w25: Path, images: Path, expect: Path, count_ids: Path) -> dict:
    """After the coordinator's W25 pass on drawn.txt: hits leave without replacement; per-image hashes checked."""
    rec = json.loads((run / "draw.json").read_text())
    if sha_file(run / "drawn.txt") != rec["inputs"]["drawn"]:
        raise SystemExit("FAULT drawn.txt changed since the draw")
    drawn = [int(x) for x in (run / "drawn.txt").read_text().split()]
    w = json.loads(w25.read_text())
    removed = {int(x) for x in w["removed"]}
    if w.get("drawn_sha256") != rec["inputs"]["drawn"] or w.get("complete") is not True or not removed <= set(drawn):
        raise SystemExit("REFUSED the W25 record is not a completed pass on this drawn.txt (L-545c); no GPU job starts")
    kept = [i for i in drawn if i not in removed]
    want = {}
    for line in expect.read_text().splitlines():
        h, name = line.split()
        want[Path(name).name] = h
    man, bad = [], []
    for i in kept:
        p = images / f"COCO_train2014_{i:012d}.jpg"
        h = sha_file(p) if p.is_file() else None
        if h is None or want.get(p.name) != h:
            bad.append(p.name)
        man.append(f"{i}\t{p}\t{h}")
    if bad:
        raise SystemExit(f"FAULT {len(bad)} image(s) missing or with an unexpected sha256, e.g. {bad[:3]}")
    (run / "manifest.tsv").write_text("\n".join(man) + "\n")
    work = {"coco": kept, "seed": SEED,
            "counts": {"drawn": len(drawn), "w25_removed": len(removed), "kept": len(kept),
                       "counted_ids_kept": len(set(kept) & ids_of(pinned(count_ids, "m0_ids")))},
            "inputs": {"draw": rec["inputs"], "w25": sha_file(w25), "images_sha256": sha_file(expect),
                       "manifest": sha_file(run / "manifest.tsv")}}
    (run / "work.json").write_text(json.dumps(work, indent=1) + "\n")
    print(json.dumps(work["counts"]))
    return work


def load_manifest(run: Path) -> dict[int, tuple[Path, str]]:
    work = json.loads((run / "work.json").read_text())
    if sha_file(run / "manifest.tsv") != work["inputs"]["manifest"]:
        raise SystemExit("FAULT manifest.tsv changed since prepare")
    out = {}
    for line in (run / "manifest.tsv").read_text().splitlines():
        i, p, h = line.split("\t")
        out[int(i)] = (Path(p), h)
    return out


# ------------------------------------------------------------------ the decode loop (model-agnostic; tests use fakes)
def read_rows(path: Path) -> list[dict]:
    """Complete rows of a resumable jsonl; a torn last line from a killed run is cut off first."""
    if not path.exists():
        return []
    raw = path.read_text(encoding="utf-8")
    if raw and not raw.endswith("\n"):
        raw = raw[: raw.rfind("\n") + 1]
        path.write_text(raw, encoding="utf-8")
    return [json.loads(x) for x in raw.splitlines()]


def halt(run: Path, rc: int, reason: str) -> int:
    (run / STOP).write_text(json.dumps({"rc": rc, "reason": reason, "utc": time.time()}) + "\n")
    print(reason)
    return rc


def t0_of(run: Path, clock=time.time) -> float:
    lf = run / "launch.json"
    if not lf.exists():
        lf.write_text(json.dumps({"t0": clock(), "cap_h": CAP_H}) + "\n")
    return json.loads(lf.read_text())["t0"]


def named_card(run: Path, device_name: str) -> str:
    """X5: RUN/gpu.txt (one nvidia-smi line: name, memory) names one RTX 3090 or 4090, and the device is that card."""
    lines = (run / "gpu.txt").read_text().strip().splitlines() if (run / "gpu.txt").exists() else []
    name = lines[0].split(",")[0].strip() if len(lines) == 1 else ""
    if not name.endswith(CARDS) or name != device_name:
        raise SystemExit(f"REFUSED gpu.txt must name the one card in use, an RTX 3090 or 4090 (device: {device_name})")
    return lines[0].strip()


def run_arms(gen, run: Path, manifest: dict, clock=time.time) -> int:
    """gen(path, prompt) -> (caption, n_new_tokens, hit_max). Appends one row per (image, arm), arms in ARMS order."""
    if (run / STOP).exists():
        raise SystemExit(f"REFUSED {STOP} exists; no resume without a ruling")
    t0 = t0_of(run, clock)
    work = json.loads((run / "work.json").read_text())
    files = {a: run / f"coco_{a}.jsonl" for a in ARMS}
    done = {a: {r["cocoid"] for r in read_rows(files[a])} for a in ARMS}
    for k, i in enumerate(work["coco"]):
        for a in ARMS:
            if i in done[a]:
                continue
            if (clock() - t0) / 3600 > CAP_H:
                return halt(run, 4, f"CAP_STOP at image index {k}")
            path, h = manifest[i]
            if sha_file(path) != h:
                return halt(run, 2, "FAULT image bytes differ from the manifest")
            t = time.perf_counter()
            cap, n_tok, hit = gen(path, PROMPTS[a])
            row = {"cocoid": i, "caption": cap, "n_tok": n_tok, "hit_max": hit, "sec": time.perf_counter() - t}
            with open(files[a], "a", encoding="utf-8") as fh:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")
                fh.flush()
                os.fsync(fh.fileno())
    print(f"done, {len(work['coco'])} images x {len(ARMS)} arms; elapsed {(clock() - t0) / 3600:.2f} h")
    return 0


def longest_input(manifest: dict) -> int:
    """The work image with the most pixels (ties: smallest id); the smoke runs on it."""
    from PIL import Image

    def px(k):
        with Image.open(manifest[k][0]) as im:
            return im.size[0] * im.size[1]
    return max(sorted(manifest), key=px)


# ------------------------------------------------------------------ host loader (GPU; the tests drive it with stub libraries)
def load_gen(snapshot: Path):
    import torch
    import transformers
    from PIL import Image

    if transformers.__version__ != "4.51.3":
        raise SystemExit(f"FAULT transformers {transformers.__version__}, registered 4.51.3")
    check_snapshot(snapshot)
    model = transformers.Qwen2_5_VLForConditionalGeneration.from_pretrained(
        snapshot, attn_implementation="sdpa", torch_dtype=torch.bfloat16, device_map={"": 0}).eval()
    proc = transformers.AutoProcessor.from_pretrained(snapshot, min_pixels=PIXELS[0], max_pixels=PIXELS[1])

    def gen(path, prompt, full: bool = False):
        image = Image.open(path).convert("RGB")
        msgs = [{"role": "user", "content": [{"type": "image"}, {"type": "text", "text": prompt}]}]
        text = proc.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
        inputs = proc(text=[text], images=[image], return_tensors="pt").to(model.device)
        extra = {"min_new_tokens": MAX_NEW} if full else {}
        with torch.no_grad():
            ids = model.generate(**inputs, max_new_tokens=MAX_NEW, do_sample=False, **extra)
        new = ids[0, inputs["input_ids"].shape[1]:]
        cap = proc.batch_decode(new[None], skip_special_tokens=True)[0].strip()
        return cap, int(new.shape[0]), int(new.shape[0]) >= MAX_NEW
    return gen


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=("draw", "prepare", "smoke", "run"))
    for a in ("--karpathy", "--uit-ids", "--out", "--count-ids", "--run", "--w25", "--images", "--expect-sha", "--snapshot"):
        ap.add_argument(a, type=Path)
    a = ap.parse_args(argv)
    if os.environ.get("HF_HUB_OFFLINE") != "1":
        raise SystemExit("REFUSED HF_HUB_OFFLINE must be 1")
    if a.cmd == "draw":
        draw(a.karpathy, a.uit_ids, a.out, a.count_ids)
        return 0
    if a.cmd == "prepare":
        prepare(a.run, a.w25, a.images, a.expect_sha, a.count_ids)
        return 0
    man = load_manifest(a.run)
    import torch

    card = named_card(a.run, torch.cuda.get_device_name(0))
    if a.cmd == "smoke":
        t0_of(a.run)
        gen = load_gen(a.snapshot)  # one model load; the forced-length smoke passes full=True
        k = longest_input(man)
        rec = {"gpu": card, "longest": k, "arms": {}}
        for arm in ARMS:  # nothing of the smoke is written to the arm files
            torch.cuda.reset_peak_memory_stats()
            t = time.perf_counter()
            cap, n, _hit = gen(man[k][0], PROMPTS[arm], full=True)
            rec["arms"][arm] = {"sec": time.perf_counter() - t, "n_tok": n, "empty": not cap,
                                "peak_gb": torch.cuda.max_memory_allocated() / 2**30}
        # an upper bound: the largest image, forced to 160 new tokens
        rec["sec_per_decode_forced"] = sum(v["sec"] for v in rec["arms"].values()) / len(ARMS)
        rec["projected_h_upper"] = len(man) * len(ARMS) * rec["sec_per_decode_forced"] / 3600
        rec["ok"] = all(v["n_tok"] == MAX_NEW and not v["empty"] for v in rec["arms"].values())
        (a.run / "smoke.json").write_text(json.dumps(rec, indent=1) + "\n")
        print(json.dumps({k2: rec[k2] for k2 in ("ok", "sec_per_decode_forced", "projected_h_upper")}))
        return 0 if rec["ok"] else halt(a.run, 2, "FAULT smoke on the longest input")
    smoke = json.loads((a.run / "smoke.json").read_text()) if (a.run / "smoke.json").exists() else {}
    if not smoke.get("ok") or smoke.get("gpu") != card:
        raise SystemExit("REFUSED run needs a passed smoke.json on this same card")
    return run_arms(load_gen(a.snapshot), a.run, man)


if __name__ == "__main__":
    sys.exit(main())
