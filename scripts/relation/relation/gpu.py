"""RELATION GPU jobs: grounding calls (Qwen2.5-VL) and yes/no probes (Qwen2.5-VL, Vintern-1B, InternVL3-8B).

    python3 -I -B -m relation.gpu ground --run RUN --snapshot QWEN_SNAPSHOT [--cap-h 2.5]
    python3 -I -B -m relation.gpu probe  --run RUN --family qwen|vintern|internvl3 --snapshot SNAPSHOT [--cap-h H]

Every job: work list from statements.jsonl in image order; a full-size smoke on the longest input (largest image,
longest question or class name, forced to the full token budget for grounding) at the registered batch 1, then the
smoke rule on the first 20 items; then a resumable pass that appends one row per item and fsyncs. The cap is wall
time from the job's own launch.json t0; a cap stop or fault writes STOP.json, which is never resumed. A job whose
projected hours (smoke speed x items) exceed its cap does not start (NOT RUN). Logs print counts and times only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import statistics
import sys
import time
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
PINS = json.loads((DATA / "model_pins.json").read_text())
FAMILIES = {"qwen": {"pin": "qwen25vl_7b", "transformers": "4.51.3", "cap_h": 5.8},
            "vintern": {"pin": "vintern_1b_v3_5", "transformers": "4.51.3", "cap_h": 1.0},
            "internvl3": {"pin": "internvl3_8b", "transformers": "4.57.6", "cap_h": 8.0}}
GROUND_CAP_H, GROUND_MAX_NEW = 2.5, 256
P = 28 * 28
QWEN_PIXELS = (256 * P, 1024 * P)  # the coco_probe.py budget
GROUND_Q = "Locate every {c} in this image and output the bbox coordinates in JSON format."
YES = {"vi": ("Có", "có", " Có", " có"), "en": ("Yes", "yes", " Yes", " yes")}
NO = {"vi": ("Không", "không", " Không", " không"), "en": ("No", "no", " No", " no")}
WORDS = {"vi": ("có", "không"), "en": ("yes", "no")}
SMOKE_N, MASS_FLOOR = 20, 0.5
STOP = "STOP.json"


def sha_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def git_blob_sha1(p: Path) -> str:
    data = Path(p).read_bytes()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def check_snapshot(pin: dict, snapshot: Path) -> None:
    if Path(snapshot).name != pin["revision"]:
        raise SystemExit(f"FAULT snapshot folder is not the pinned revision {pin['revision'][:8]}")
    bad = [rel for rel, h in pin["files"].items()
           if not (Path(snapshot) / rel).is_file()
           or (sha_file if h["kind"] == "sha256" else git_blob_sha1)(Path(snapshot) / rel) != h["hash"]]
    if bad:
        raise SystemExit(f"FAULT {len(bad)} pinned model file(s) missing or changed, e.g. {bad[:3]}")


# ------------------------------------------------------------------ work lists
def statements(run: Path) -> list[dict]:
    prep = json.loads((run / "prep.json").read_text())
    if sha_file(run / "statements.jsonl") != prep["inputs"]["statements"]:
        raise SystemExit("FAULT statements.jsonl changed since prep")
    return [json.loads(x) for x in (run / "statements.jsonl").read_text(encoding="utf-8").splitlines()]


def qkey(lang: str, q: str) -> str:
    return lang + ":" + hashlib.sha256(q.encode()).hexdigest()[:16]


def probe_items(rows: list[dict]) -> list[tuple[int, str, str, str]]:
    """[(image, lang, qkey, question)], unique per image, in (image, lang, question) order."""
    seen = {}
    for r in rows:
        for lang, keys in (("en", ("q_en", "q_en_contra")), ("vi", ("q_vi", "q_vi_contra"))):
            for k in keys:
                if r.get(k):
                    seen[(r["image"], lang, r[k])] = None
    return [(i, lang, qkey(lang, q), q) for (i, lang, q) in sorted(seen)]


def ground_items(rows: list[dict]) -> list[tuple[int, str]]:
    from .prep import GEO
    return sorted({(r["image"], c) for r in rows if r["family"] in GEO for c in (r["s"], r["o"])})


def manifest(run: Path) -> dict[int, tuple[Path, str]]:
    prep = json.loads((run / "prep.json").read_text())
    if sha_file(run / "manifest.tsv") != prep["inputs"]["manifest"]:
        raise SystemExit("FAULT manifest.tsv changed since prep")
    out = {}
    for line in (run / "manifest.tsv").read_text().splitlines():
        i, p, h = line.split("\t")
        out[int(i)] = (Path(p), h)
    return out


# ------------------------------------------------------------------ grounding output
def parse_boxes(raw: str, w_res: int, h_res: int, w: int, h: int) -> dict:
    """Qwen2.5-VL box JSON -> {"reason": single|empty|multi|malformed|outside, "boxes": [[x, y, bw, bh] in original px]}.
    Coordinates are absolute pixels of the resized input (Qwen2.5-VL report), scaled by w / w_res and h / h_res."""
    m = re.search(r"\[.*\]", raw, re.S)
    try:
        items = json.loads(m.group(0)) if m else None
    except json.JSONDecodeError:
        items = None
    if not isinstance(items, list) or any(not isinstance(x, dict) or "bbox_2d" not in x for x in items):
        return {"reason": "malformed", "boxes": []}
    out = []
    for x in items:
        b = x["bbox_2d"]
        if not (isinstance(b, list) and len(b) == 4 and all(isinstance(v, (int, float)) for v in b)):
            return {"reason": "malformed", "boxes": []}
        x1, y1, x2, y2 = b[0] * w / w_res, b[1] * h / h_res, b[2] * w / w_res, b[3] * h / h_res
        if x2 <= x1 or y2 <= y1 or x1 < -1 or y1 < -1 or x2 > w + 1 or y2 > h + 1:
            return {"reason": "outside", "boxes": []}
        out.append([x1, y1, x2 - x1, y2 - y1])
    reason = "empty" if not out else "single" if len(out) == 1 else "multi"
    return {"reason": reason, "boxes": out}


def convention_check(recs: list[tuple[tuple, dict]], gold: dict) -> dict:
    """Smoke guard on the box convention: median IoU against a single gold instance when the raw boxes are read as
    absolute pixels of the resized input (registered) and as 0-1000 relative coordinates. ok = False when the
    relative reading is better by more than 0.2 (then the job does not start and the coordinator rules)."""
    from .geo import iou
    a, r = [], []
    for it, x in recs:
        g = gold.get(str(it[0]), {}).get(it[1], [])
        if len(g) != 1:
            continue
        pa = parse_boxes(x["raw"], x["w_res"], x["h_res"], x["w"], x["h"])
        pr = parse_boxes(x["raw"], 1000, 1000, x["w"], x["h"])
        if pa["reason"] == "single":
            a.append(iou(pa["boxes"][0], g[0]))
        if pr["reason"] == "single":
            r.append(iou(pr["boxes"][0], g[0]))
    med = lambda v: statistics.median(v) if v else None  # noqa: E731
    out = {"n_absolute": len(a), "n_relative": len(r), "median_iou_absolute": med(a), "median_iou_relative": med(r)}
    out["ok"] = not (out["median_iou_relative"] is not None and
                     (out["median_iou_absolute"] or 0) + 0.2 < out["median_iou_relative"])
    return out


# ------------------------------------------------------------------ the resumable pass (model-agnostic; tests use fakes)
def read_rows(path: Path) -> list[dict]:
    if not path.exists():
        return []
    raw = path.read_text(encoding="utf-8")
    if raw and not raw.endswith("\n"):
        raw = raw[: raw.rfind("\n") + 1]
        path.write_text(raw, encoding="utf-8")
    return [json.loads(x) for x in raw.splitlines()]


def halt(out: Path, rc: int, reason: str) -> int:
    (out / STOP).write_text(json.dumps({"rc": rc, "reason": reason, "utc": time.time()}) + "\n")
    print(reason)
    return rc


def smoke_ok(rows: list[dict]) -> dict:
    first = rows[:SMOKE_N]
    masses = [r["mass"] for r in first]
    ok = len(first) == SMOKE_N and all(math.isfinite(r["p_yes"]) for r in first) and statistics.median(masses) >= MASS_FLOOR
    return {"n": len(first), "median_mass": statistics.median(masses) if masses else None, "ok": ok}


def run_job(fn, items: list, keyf, out: Path, man: dict, cap_h: float, kind: str, clock=time.time) -> int:
    """fn(path, item) -> dict of recorded fields. kind 'probe' adds the finite and smoke-rule checks."""
    out.mkdir(parents=True, exist_ok=True)
    if (out / STOP).exists():
        raise SystemExit(f"REFUSED {out / STOP} exists; no resume without a ruling")
    lf = out / "launch.json"
    if not lf.exists():
        lf.write_text(json.dumps({"t0": clock(), "cap_h": cap_h, "items": len(items)}) + "\n")
    t0 = json.loads(lf.read_text())["t0"]
    rf = out / "rows.jsonl"
    rows = read_rows(rf)
    done = {r["key"] for r in rows}
    with open(rf, "a", encoding="utf-8") as fh:
        for it in items:
            k = keyf(it)
            if k in done:
                continue
            if (clock() - t0) / 3600 > cap_h:
                return halt(out, 4, f"CAP_STOP after {len(done)} of {len(items)} items")
            path, h = man[it[0]]
            if sha_file(path) != h:
                return halt(out, 2, "FAULT image bytes differ from the manifest")
            t = time.perf_counter()
            rec = {"key": k, **fn(path, it), "sec": time.perf_counter() - t}
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            fh.flush()
            os.fsync(fh.fileno())
            done.add(k)
            rows.append(rec)
            if kind == "probe":
                if not math.isfinite(rec["p_yes"]):
                    return halt(out, 2, "FAULT non-finite probe score")
                if len(rows) == SMOKE_N and not smoke_ok(rows)["ok"]:
                    return halt(out, 2, "FAULT smoke rule (finite, median yes+no mass >= 0.5 over the first 20 probes)")
    (out / "DONE.json").write_text(json.dumps({"rows": len(done), "sha256": sha_file(rf),
                                               "elapsed_h": (clock() - t0) / 3600}) + "\n")
    print(f"{out.name}: DONE {len(done)} items, {(clock() - t0) / 3600:.2f} h")
    return 0


def complete(out: Path, items: list, keyf) -> list[dict] | None:
    """The job's rows if, and only if, it finished (DONE.json, sha equal, every item exactly once); else None."""
    if not (out / "DONE.json").exists() or (out / STOP).exists():
        return None
    if json.loads((out / "DONE.json").read_text())["sha256"] != sha_file(out / "rows.jsonl"):
        raise SystemExit(f"FAULT {out}/rows.jsonl changed after DONE")
    rows = read_rows(out / "rows.jsonl")
    if sorted(r["key"] for r in rows) != sorted(keyf(i) for i in items):
        raise SystemExit(f"FAULT {out}: rows are not exactly the work items")
    return rows


def pkey(it) -> str:
    return f"{it[0]}|{it[2]}"


def gkey(it) -> str:
    return f"{it[0]}|{it[1]}"


def longest(items: list, man: dict, textf):
    """Largest image (pixels), then longest text: the smoke input."""
    from PIL import Image

    def px(i):
        with Image.open(man[i][0]) as im:
            return im.size[0] * im.size[1]
    top = max(sorted({it[0] for it in items}), key=px)
    return max((it for it in items if it[0] == top), key=lambda it: len(textf(it)))


# ------------------------------------------------------------------ host loaders (GPU; the tests drive them with stub libraries)
def yes_no_ids(tok, lang: str) -> tuple[list[int], list[int]]:
    def first(ws):
        return sorted({tok.encode(w, add_special_tokens=False)[0] for w in ws})
    yes, no = first(YES[lang]), first(NO[lang])
    dec = lambda ids: [tok.decode([i]).strip().lower() for i in ids]  # noqa: E731
    ok = (yes and no and not set(yes) & set(no) and all(d and WORDS[lang][0].startswith(d) for d in dec(yes))
          and all(d and WORDS[lang][1].startswith(d) for d in dec(no)))
    if not ok:
        raise SystemExit(f"FAULT {lang} yes/no first tokens do not decode to prefixes of {WORDS[lang]}")
    return yes, no


def load_probe(family: str, snapshot: Path):
    import torch
    import transformers
    from PIL import Image

    spec = FAMILIES[family]
    if transformers.__version__ != spec["transformers"]:
        raise SystemExit(f"FAULT {family} needs transformers {spec['transformers']}, found {transformers.__version__}")
    check_snapshot(PINS[spec["pin"]], snapshot)
    if family == "vintern":
        from .vintern import VinternProbe
        vp = VinternProbe(snapshot, max_tiles=PINS["vintern_1b_v3_5"]["max_tiles"])
        ids = {lang: yes_no_ids(vp.tok, lang) for lang in YES}

        def fn(path, it):
            py, pn, top = vp.first_step(Image.open(path).convert("RGB"), it[3], *ids[it[1]])
            return {"p_yes": py / (py + pn) if py + pn > 0 else float("nan"), "mass": py + pn, "top": top}
        return fn
    if family == "qwen":
        net = transformers.Qwen2_5_VLForConditionalGeneration.from_pretrained(
            snapshot, attn_implementation="sdpa", torch_dtype=torch.bfloat16, device_map={"": 0}).eval()
        proc = transformers.AutoProcessor.from_pretrained(snapshot, min_pixels=QWEN_PIXELS[0], max_pixels=QWEN_PIXELS[1])
    else:
        net = transformers.AutoModelForImageTextToText.from_pretrained(
            snapshot, attn_implementation="sdpa", torch_dtype=torch.bfloat16, device_map={"": 0}).eval()
        proc = transformers.AutoProcessor.from_pretrained(snapshot)
    tok = getattr(proc, "tokenizer", proc)
    ids = {lang: yes_no_ids(tok, lang) for lang in YES}

    def fn(path, it):
        image = Image.open(path).convert("RGB")
        if family == "qwen":  # evaluate.py's path
            msgs = [{"role": "user", "content": [{"type": "image"}, {"type": "text", "text": it[3]}]}]
            text = proc.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
            enc = proc(text=[text], images=[image], return_tensors="pt").to(net.device)
        else:  # decode_hf_vlm.py's InternVL3-hf path (E2b, G2)
            msgs = [{"role": "user", "content": [{"type": "image", "image": image}, {"type": "text", "text": it[3]}]}]
            enc = proc.apply_chat_template(msgs, add_generation_prompt=True, tokenize=True, return_dict=True,
                                           return_tensors="pt").to(net.device, net.dtype)
        with torch.no_grad():
            pr = torch.softmax(net(**enc).logits[0, -1].float(), dim=-1)
        yes, no = ids[it[1]]
        py, pn = pr[yes].sum().item(), pr[no].sum().item()
        return {"p_yes": py / (py + pn) if py + pn > 0 else float("nan"), "mass": py + pn,
                "top": tok.decode([int(pr.argmax())]).strip()}
    return fn


def load_ground(snapshot: Path):
    import torch
    import transformers
    from PIL import Image

    if transformers.__version__ != "4.51.3":
        raise SystemExit("FAULT grounding needs transformers 4.51.3")
    check_snapshot(PINS["qwen25vl_7b"], snapshot)
    net = transformers.Qwen2_5_VLForConditionalGeneration.from_pretrained(
        snapshot, attn_implementation="sdpa", torch_dtype=torch.bfloat16, device_map={"": 0}).eval()
    proc = transformers.AutoProcessor.from_pretrained(snapshot, min_pixels=QWEN_PIXELS[0], max_pixels=QWEN_PIXELS[1])

    def fn(path, it, full: bool = False):
        image = Image.open(path).convert("RGB")
        msgs = [{"role": "user", "content": [{"type": "image"}, {"type": "text", "text": GROUND_Q.format(c=it[1])}]}]
        text = proc.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
        enc = proc(text=[text], images=[image], return_tensors="pt").to(net.device)
        extra = {"min_new_tokens": GROUND_MAX_NEW} if full else {}
        with torch.no_grad():
            ids = net.generate(**enc, max_new_tokens=GROUND_MAX_NEW, do_sample=False, **extra)
        raw = proc.batch_decode(ids[:, enc["input_ids"].shape[1]:], skip_special_tokens=True)[0]
        _t, gh, gw = enc["image_grid_thw"][0].tolist()
        return {"raw": raw, "w_res": gw * 14, "h_res": gh * 14, "w": image.size[0], "h": image.size[1]}
    return fn


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=("ground", "probe"))
    ap.add_argument("--run", type=Path, required=True)
    ap.add_argument("--snapshot", type=Path, required=True)
    ap.add_argument("--family", choices=sorted(FAMILIES))
    ap.add_argument("--cap-h", type=float)
    a = ap.parse_args(argv)
    if os.environ.get("HF_HUB_OFFLINE") != "1":
        raise SystemExit("REFUSED HF_HUB_OFFLINE must be 1")
    import torch

    rows, man = statements(a.run), manifest(a.run)
    if a.cmd == "ground":
        items, keyf, out = ground_items(rows), gkey, a.run / "ground"
        cap = a.cap_h if a.cap_h is not None else GROUND_CAP_H
        big = longest(items, man, lambda it: it[1])
        fn = load_ground(a.snapshot)
        fn_full = lambda path, it: fn(path, it, full=True)  # noqa: E731
    else:
        items, keyf, out = probe_items(rows), pkey, a.run / f"probe_{a.family}"
        cap = a.cap_h if a.cap_h is not None else FAMILIES[a.family]["cap_h"]  # 0 or less = the night is used up
        big = longest(items, man, lambda it: it[3])
        fn_full = fn = load_probe(a.family, a.snapshot)
    out.mkdir(parents=True, exist_ok=True)
    if not (out / "smoke.json").exists():
        torch.cuda.reset_peak_memory_stats()
        t = time.perf_counter()
        rec = fn_full(man[big[0]][0], big)
        sec = time.perf_counter() - t
        t = time.perf_counter()
        first = [(it, fn(man[it[0]][0], it)) for it in items[:SMOKE_N]]
        speed = (time.perf_counter() - t) / SMOKE_N
        sm = {"longest_image": big[0], "longest_sec": sec, "peak_gb": torch.cuda.max_memory_allocated() / 2**30,
              "sec_per_item": speed, "items": len(items), "projected_h": speed * len(items) / 3600, "cap_h": cap,
              "finite": a.cmd == "ground" or math.isfinite(rec["p_yes"])}
        sm["starts"] = sm["finite"] and sm["projected_h"] <= cap
        if a.cmd == "ground":
            sm["convention"] = convention_check(first, json.loads((a.run / "boxes.json").read_text())["boxes"])
            sm["starts"] = sm["starts"] and sm["convention"]["ok"]
        (out / "smoke.json").write_text(json.dumps(sm, indent=1) + "\n")
        print(json.dumps({k: sm[k] for k in ("sec_per_item", "projected_h", "cap_h", "starts")}))
    sm = json.loads((out / "smoke.json").read_text())
    if not sm["starts"]:
        return halt(out, 3, "NOT RUN: smoke failed or projected hours exceed the cap")
    return run_job(fn, items, keyf, out, man, cap, "ground" if a.cmd == "ground" else "probe")


if __name__ == "__main__":
    sys.exit(main())
