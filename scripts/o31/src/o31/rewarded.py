"""M4 (b) rewarded-error rate (CODE_NEEDS C20), CPU only, no image read; never imports the E2b files.

Segments and labels are M0's rule (scripts/vsps_j_m0/m0.py segments, claim_type: imported, unchanged; eligible labels
ACCURATE and INACCURATE), on M0's operating set. A segment is object-clean iff it mentions at least one COCO-80 class
(extract.en_classes, CHAIR synonym map) and every class it mentions is in the image's COCO-2014 instances. The rate
is the share of object-clean segments labelled INACCURATE, overall and by M0 claim type.
"""
from __future__ import annotations

from . import extract, repo

TYPES = ("count", "attribute", "relation", "object")


def rewarded_error(records: list, op_images: set[int], present: dict[int, set]) -> dict:
    """records: M-HalDetect validation records (pinned, as M0 loads them); op_images: M0's operating set (COCO ids);
    present: COCO id -> COCO-80 classes with an instance."""
    repo()
    import m0

    segs, excluded = m0.segments(records)
    segs = [s for s in segs if s["image"] in op_images]
    rows = {t: {"clean": 0, "inaccurate": 0} for t in ("all",) + TYPES}
    for s in segs:
        cls = extract.en_classes(s["text"])
        if not cls or not cls <= present.get(s["image"], set()):
            continue
        for t in ("all", s["type"]):
            rows[t]["clean"] += 1
            rows[t]["inaccurate"] += s["y"]
    for r in rows.values():
        r["rate"] = r["inaccurate"] / r["clean"] if r["clean"] else None
    return {"rows": rows, "n_segments_op": len(segs), "excluded_labels": dict(excluded)}
