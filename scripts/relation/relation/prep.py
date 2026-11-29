"""RELATION statements: VSR pairs on development images, rendered in English and Vietnamese (CPU).

    python3 -I -B -m relation.prep --vsr-dir VSR --karpathy dataset_coco.zip --drop drop_ids.txt \
        --annotations annotations_trainval2014.zip --images DIR --out RUN [--expect-sha IMAGES.sha256] [--count-ids M0.txt]

Frozen here (PILOT_PREREG.md section 2): the parse of the scouting's oracle (oracle_geometry_dev.py), its families,
the Vietnamese entity names (first plain term of coco80_vi.json per class), the predicate lexicon of g1/DATA.md
section 7, the contradiction graph, the question templates, and the many-to-one drop (false statements whose
Vietnamese predicate is trên or bên cạnh are not in the Vietnamese arm). Output: statements.jsonl, boxes.json (COCO
boxes of the kept images), manifest.tsv, prep.json (counts and input sha256). Counts only on screen.
Pool "train" (registered): Karpathy train, train2014 images and boxes. Pool "test": the fallback (Karpathy test, val2014).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
import zipfile
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
SEED = 20261128
FAM = {"left": {"left of", "at the left side of"}, "right": {"right of", "at the right side of"},
       "above": {"above", "over"}, "below": {"below", "under", "beneath", "at the bottom of", "down from"},
       "on": {"on", "on top of"},
       "near": {"near", "next to", "beside", "close to", "by", "at the side of", "adjacent to", "alongside"},
       "far": {"far from", "far away from", "away from"}, "front": {"in front of"}, "behind": {"behind"},
       "in": {"in", "inside", "within"}, "outside": {"outside"}}
FAMILY_OF = {r: f for f, rs in FAM.items() for r in rs}
CLAIM = {"en": ("left", "right", "above", "below"), "vi": ("left", "right", "below")}
GEO = ("left", "right", "above", "below", "on")  # families that get grounding calls and the geometry rule
#: English contradiction relation per family (graph trái-phải, trên-dưới, trước-sau, trong-ngoài)
CONTRA_EN = {"left": "right of", "right": "left of", "above": "below", "below": "above", "on": "under",
             "front": "behind", "behind": "in front of", "in": "outside", "outside": "inside"}
#: Vietnamese predicate per family, and its contradiction (g1/DATA.md section 7; ngoài added for the graph)
PRED_VI = {"left": "bên trái", "right": "bên phải", "above": "trên", "below": "dưới", "on": "trên",
           "near": "bên cạnh", "front": "phía trước", "behind": "phía sau", "in": "trong", "outside": "bên ngoài"}
CONTRA_VI = {"left": "bên phải", "right": "bên trái", "above": "dưới", "below": "trên", "on": "dưới",
             "front": "phía sau", "behind": "phía trước", "in": "bên ngoài", "outside": "trong"}
MANY_TO_ONE = {"above", "on", "near"}  # trên covers on/above; bên cạnh covers next to/beside/near/by
Q_EN = "In the image, is the {s} {r} the {o}? Answer only 'yes' or 'no'."
Q_VI = "Trong ảnh, {s} có ở {r} {o} không? Chỉ trả lời 'có' hoặc 'không'."


def sha_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def entity_vi() -> dict[str, str]:
    d = json.loads((DATA / "coco80_vi.json").read_text(encoding="utf-8"))
    return {c: next(t for t in ts if isinstance(t, str) and not t.startswith("_rui_ro")) for c, ts in d.items()
            if not c.startswith("_")}


def parse(caption: str, relation: str, names: set[str]):
    m = re.match(r"^The (.+?) (?:is|are) " + re.escape(relation) + r" the (.+?)\.?$", caption)
    if not m or m.group(1) not in names or m.group(2) not in names or m.group(1) == m.group(2):
        return None
    return m.group(1), m.group(2)


def render(rec: dict, s: str, o: str, ent: dict[str, str]) -> dict:
    """One statement's questions. vi_kept: in the Vietnamese arm (mapped predicate, and not a false many-to-one)."""
    rel, fam = rec["relation"], FAMILY_OF.get(rec["relation"])
    out = {"relation": rel, "family": fam or "other", "s": s, "o": o, "label": int(rec["label"]),
           "q_en": Q_EN.format(s=s, r=rel, o=o),
           "q_en_contra": Q_EN.format(s=s, r=CONTRA_EN[fam], o=o) if fam in CONTRA_EN else None}
    mapped = fam in PRED_VI
    out["vi_kept"] = mapped and not (fam in MANY_TO_ONE and out["label"] == 0)
    out["vi_reason"] = "kept" if out["vi_kept"] else ("unmapped" if not mapped else "false_many_to_one")
    out["q_vi"] = Q_VI.format(s=ent[s], r=PRED_VI[fam], o=ent[o]) if out["vi_kept"] else None
    out["q_vi_contra"] = Q_VI.format(s=ent[s], r=CONTRA_VI[fam], o=ent[o]) if out["vi_kept"] and fam in CONTRA_VI else None
    return out


def halves(images, seed: int = SEED) -> dict[int, int]:
    """2-fold split by image for the select-and-read rule: half 0 or 1 per image."""
    ids = sorted(set(images))
    random.Random(seed).shuffle(ids)
    return {i: int(k >= len(ids) // 2) for k, i in enumerate(ids)}


def folds(images, k: int = 5, seed: int = SEED) -> dict[int, int]:
    ids = sorted(set(images))
    random.Random(seed + 1).shuffle(ids)
    return {i: n % k for n, i in enumerate(ids)}


#: pool -> (Karpathy split, COCO-2014 folder): "train" is the registered pool; "test" is the fallback of section 2
POOLS = {"train": ("train", "train2014"), "test": ("test", "val2014")}


def prep(vsr_dir: Path, karpathy: Path, drop: Path, ann: Path, images: Path, out: Path, expect: Path | None = None,
         count_ids: Path | None = None, pool: str = "train") -> dict:
    split, folder = POOLS[pool]
    kp = json.loads(zipfile.ZipFile(karpathy).read("dataset_coco.json"))["images"]
    ktrain = {im["cocoid"] for im in kp if im["split"] == split}
    dropped = {int(x) for x in drop.read_text().split()}
    inst = json.loads(zipfile.ZipFile(ann).read(f"annotations/instances_{folder}.json"))
    cat = {c["id"]: c["name"] for c in inst["categories"]}
    names, ent = set(cat.values()), entity_vi()
    if names != set(ent) or len(names) != 80:
        raise SystemExit("FAULT the COCO category names and the coco80_vi.json classes differ")
    counts = {"vsr_rows": 0, "not_karpathy_train": 0, "dropped_owner_ids": 0, "unparsed_or_same_class": 0}
    rows = []
    for split in ("train", "dev", "test"):
        for n, line in enumerate((vsr_dir / f"random_{split}.jsonl").read_text(encoding="utf-8").splitlines()):
            r = json.loads(line)
            counts["vsr_rows"] += 1
            img = int(r["image"][:-4])
            if img not in ktrain:
                counts["not_karpathy_train"] += 1
                continue
            if img in dropped:
                counts["dropped_owner_ids"] += 1
                continue
            so = parse(r["caption"], r["relation"], names)
            if so is None:
                counts["unparsed_or_same_class"] += 1
                continue
            rows.append({"id": f"{split}:{n}", "image": img, "vsr_split": split, **render(r, *so, ent)})
    imgs = {r["image"] for r in rows}
    boxes: dict[str, dict[str, list]] = {}
    for a in inst["annotations"]:
        if a["image_id"] in imgs and not a["iscrowd"]:
            boxes.setdefault(str(a["image_id"]), {}).setdefault(cat[a["category_id"]], []).append(a["bbox"])
    size = {str(im["id"]): [im["width"], im["height"]] for im in inst["images"] if im["id"] in imgs}
    want = {}
    if expect:
        for line in expect.read_text().splitlines():
            h, name = line.split()
            want[Path(name).name] = h
    man, bad = [], []
    for i in sorted(imgs):
        p = images / f"COCO_{folder}_{i:012d}.jpg"
        if not p.is_file() or (expect and want.get(p.name) != sha_file(p)):
            bad.append(p.name)
            continue
        man.append(f"{i}\t{p}\t{sha_file(p)}")
    if bad:
        raise SystemExit(f"FAULT {len(bad)} image(s) missing or with an unexpected sha256, e.g. {bad[:3]}")
    h, f = halves(imgs), folds(imgs)
    for r in rows:
        r["half"], r["fold"] = h[r["image"]], f[r["image"]]
    out.mkdir(parents=True, exist_ok=True)
    (out / "statements.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    (out / "boxes.json").write_text(json.dumps({"boxes": boxes, "size": size}))
    (out / "manifest.tsv").write_text("\n".join(man) + "\n")
    fam_n = {}
    for r in rows:
        fam_n[r["family"]] = fam_n.get(r["family"], 0) + 1
    counts |= {"statements": len(rows), "images": len(imgs), "by_family": fam_n,
               "vi_kept": sum(r["vi_kept"] for r in rows),
               "vi_dropped_false_many_to_one": sum(r["vi_reason"] == "false_many_to_one" for r in rows),
               "vi_unmapped": sum(r["vi_reason"] == "unmapped" for r in rows),
               "claim_en": sum(r["family"] in CLAIM["en"] for r in rows),
               "claim_vi": sum(r["family"] in CLAIM["vi"] and r["vi_kept"] for r in rows)}
    if count_ids:  # kept-and-counted ids of another owner (the M0 dev-touched list): images and statements
        keep = {int(x) for x in count_ids.read_text().split()}
        counts["counted_ids"] = {"images": len(imgs & keep), "statements": sum(r["image"] in keep for r in rows)}
    rec = {"pool": pool, "counts": counts, "inputs": {f"vsr_{s}": sha_file(vsr_dir / f"random_{s}.jsonl") for s in ("train", "dev", "test")}
           | {"karpathy": sha_file(karpathy), "drop": sha_file(drop), "annotations": sha_file(ann),
              "statements": sha_file(out / "statements.jsonl"), "boxes": sha_file(out / "boxes.json"),
              "manifest": sha_file(out / "manifest.tsv")}}
    (out / "prep.json").write_text(json.dumps(rec, indent=1) + "\n")
    print(json.dumps(counts))
    return rec


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    for a in ("--vsr-dir", "--karpathy", "--drop", "--annotations", "--images", "--out"):
        ap.add_argument(a, type=Path, required=True)
    ap.add_argument("--expect-sha", type=Path)
    ap.add_argument("--count-ids", type=Path, help="ids kept and counted (M0 dev-touched list)")
    ap.add_argument("--pool", choices=sorted(POOLS), default="train", help="test = the fallback without the ledger line")
    a = ap.parse_args(argv)
    prep(a.vsr_dir, a.karpathy, a.drop, a.annotations, a.images, a.out, a.expect_sha, a.count_ids, a.pool)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
