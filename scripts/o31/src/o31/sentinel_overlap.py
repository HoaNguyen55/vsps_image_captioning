"""C-SEN preconditions of E-B4 (CODE_NEEDS C10): PS-2 record check, the PS-3 overlap pass, the adapter pins.

PS-3 runs on the laptop on descriptors only (no SENTINEL training image goes to the PI's PC, G-1):
(i) the COCO id of each training image, from the Visual Genome image metadata (coco_id), against the COCO ids of
    UIT-ViIC test 231 and the Karpathy test 5,000;
(ii) exact sha and the committed W25 rule (overlap.rule, unchanged) with x = each evaluation set (UIT-ViIC 231,
    Karpathy test 5,000, KTVIC test 558) against the training images.
A hit leaves x for every C-SEN row. A set where any part cannot be completed has its C-SEN rows NOT RUN.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

from . import overlap, sources

SEN_REPO = "psp-dada/Qwen2.5-VL-7B-Instruct-SENTINEL"  # E-B4 (SENTINEL README and model card)
BASE = "Qwen/Qwen2.5-VL-7B-Instruct"
EVAL_SETS = ("uit_test", "karpathy_test", "ktvic_test")
COCO_ID_SETS = ("uit_test", "karpathy_test")
PS2_EVIDENCE = ("per-model training file", "authors' statement")
ADAPTER_FILES = ("adapter_config.json", "adapter_model.safetensors")


def ps3(vg_meta: list[dict] | None, coco_ids: dict[str, dict[str, int]], feats: dict[str, dict] | None) -> dict:
    """vg_meta: Visual Genome metadata rows of the SENTINEL training images ({image_id, coco_id or None});
    coco_ids: {set: {list id: COCO image id}} for the COCO sets; feats: W25 feature dicts of each evaluation set and
    of "sentinel" (ids = list ids for the evaluation sets). Returns per set its status, hits by part and removed ids."""
    coco = None if vg_meta is None else {int(r["coco_id"]) for r in vg_meta if r.get("coco_id") is not None}
    out = {}
    for s in EVAL_SETS:
        missing, hit_i, hit_ii = [], [], []
        if s in COCO_ID_SETS:
            if coco is None or s not in coco_ids:
                missing.append("(i) coco_id")
            else:
                hit_i = sorted(i for i, c in coco_ids[s].items() if int(c) in coco)
        if feats is None or s not in feats or "sentinel" not in feats:
            missing.append("(ii) exact sha and W25")
        else:
            r = overlap.rule(feats[s], feats["sentinel"])
            hit_ii = sorted(np.asarray(feats[s]["ids"])[r["excluded"]].tolist())
        out[s] = {"status": "NOT RUN" if missing else "DONE", "missing": missing, "hits_coco_id": hit_i,
                  "hits_w25": hit_ii, "removed": sorted(set(hit_i) | set(hit_ii))}
    return out


def check_ps2(rec: dict, folder: Path) -> dict:
    """PS-2: the evidence that names this adapter's training images is a saved file (sources manifest)."""
    if rec.get("adapter") != SEN_REPO or rec.get("evidence") not in PS2_EVIDENCE:
        raise SystemExit("REFUSED PS-2 record: adapter and evidence kind (per-model training file or authors' statement)")
    shas = sources.check_manifest(folder)
    if shas.get(rec.get("file")) != rec.get("sha256"):
        raise SystemExit("REFUSED PS-2 evidence is not a saved file with that sha256")
    return rec


# C34 (ERRATUM_O31_6 E6-7.6): the dataset files at revision 597859d8, LFS sha256 from the saved dataset tree
# (o31_pins cards/sentinel_dataset_tree.json, saved 2026-11-28)
PAIRS_FILE = ("Qwen2_5_VL_7B_Instruct_SENTINEL_7k.json",
              "5aec9639e4e6871aec87fffedd80343e09240542a985ef59559affa42b7c0897")
IMAGE_DATA = ("image_data.jsonl", "ec4d4d70993f28d5d6c7c9db21c99917f0f981f78d21d81f048494fe15e59ba7")
_IMG_EXT = (".jpg", ".jpeg", ".png")


def _image_field(pairs: list[dict]) -> str:
    """'images' (the LLaMA-Factory entry); otherwise the single field whose values are image paths in every pair."""
    def is_path(v):
        v = v if isinstance(v, list) else [v]
        return bool(v) and all(isinstance(x, str) and x.lower().endswith(_IMG_EXT) for x in v)
    if pairs and all("images" in p for p in pairs):
        return "images"
    cands = [k for k in pairs[0] if all(is_path(p.get(k)) for p in pairs)] if pairs else []
    if len(cands) != 1:
        raise SystemExit("REFUSED C-SEN is NOT RUN: no single image field in the per-model pairs (PS-2)")
    return cands[0]


def sentinel_train_ids(pairs_path: Path, image_data_path: Path) -> dict:
    """Laptop only (PS-2, C34): the Visual Genome image ids of this adapter's training pairs. The two files must have
    their pinned LFS sha256; every pair's image must be identified in image_data.jsonl by image_path, else NOT RUN."""
    for path, (_name, want) in ((pairs_path, PAIRS_FILE), (image_data_path, IMAGE_DATA)):
        if hashlib.sha256(Path(path).read_bytes()).hexdigest() != want:
            raise SystemExit(f"REFUSED {Path(path).name} differs from its pinned LFS sha256 (C34)")
    pairs = json.loads(Path(pairs_path).read_text(encoding="utf-8"))
    field = _image_field(pairs)
    by_path = {}
    for line in Path(image_data_path).read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            by_path[r["image_path"]] = r["image_id"]
    ids, missing = set(), 0
    for p in pairs:
        for im in (p[field] if isinstance(p[field], list) else [p[field]]):
            if im in by_path:
                ids.add(by_path[im])
            else:
                missing += 1
    if missing:
        raise SystemExit(f"REFUSED C-SEN is NOT RUN: {missing} pair images are not identified in image_data.jsonl")
    lst = sorted(ids, key=str)
    return {"field": field, "n_pairs": len(pairs), "ids": lst,
            "ids_sha256": hashlib.sha256("".join(f"{x}\n" for x in lst).encode()).hexdigest()}


def check_pins(adapter: Path, pins: dict) -> dict:
    """PS-1: the adapter folder matches the pins recorded at pin time (repo, 40-hex revision, per-file sha256)."""
    rev = pins.get("revision", "")
    if pins.get("repo") != SEN_REPO or len(rev) != 40 or not all(c in "0123456789abcdef" for c in rev):
        raise SystemExit("REFUSED adapter pins: repo and a 40-hex revision")
    files = pins.get("files", {})
    if not set(ADAPTER_FILES) <= set(files):
        raise SystemExit(f"REFUSED adapter pins must list {ADAPTER_FILES}")
    for name, sha in files.items():
        if hashlib.sha256((Path(adapter) / name).read_bytes()).hexdigest() != sha:
            raise SystemExit(f"REFUSED adapter file {name} differs from its pin")
    cfg = json.loads((Path(adapter) / "adapter_config.json").read_text(encoding="utf-8"))
    if cfg.get("base_model_name_or_path") != BASE:
        raise SystemExit("REFUSED the adapter's base is not Qwen/Qwen2.5-VL-7B-Instruct (PS-1)")
    return {"revision": rev, "n_files": len(files)}


def require(ps3_res: dict, set_name: str, item_ids: list[str]) -> dict:
    """A C-SEN job on one set runs only if PS-3 is DONE there and no item is a hit."""
    st = ps3_res.get(set_name)
    if not st or st["status"] != "DONE":
        raise SystemExit(f"REFUSED PS-3 is not complete for {set_name}: its C-SEN rows are NOT RUN")
    bad = set(item_ids) & set(st["removed"])
    if bad:
        raise SystemExit(f"REFUSED {len(bad)} items are PS-3 hits and leave every C-SEN row of {set_name}")
    return {"set": set_name, "n_items": len(item_ids), "n_removed": len(st["removed"])}
