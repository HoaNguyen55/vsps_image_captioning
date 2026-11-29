"""E-B3 transfer ratio (CODE_NEEDS C07), KTVIC only (113-noun CHAIR-vi lexicon on references; never pooled with COCO).

funnel_counts() gives gate.funnel's R (macro) and P (micro) exactly, plus h = sum |M \\ G| / N over the same records
(images with empty gold skipped, N = images with non-empty gold). Supervision side: k0.json's R_sup and h_sup from the
detailed store caption of each training image; student side: the same definitions on each student's KTVIC test 558
decodes against the test references. TR_R = dR_student / dR_sup and TR_h = dh_student / dh_sup between S1 and OP*,
and least-squares slopes over the five points (only when ops5.json is IDENTIFIED and the five students exist).
"""
from __future__ import annotations

import numpy as np

from . import repo

LABELS = ("OP_strict", "OP_25", "OP_mid", "OP_75", "OP*")


def funnel_counts(pairs: list[tuple[set, set]]) -> dict:
    """pairs = [(gold, mentioned)]; R and P as gate.funnel, h from the same pairs."""
    tp = named = fp = 0
    recalls = []
    for gold, m in pairs:
        if not gold:
            continue
        tp += len(m & gold)
        named += len(m)
        fp += len(m - gold)
        recalls.append(len(m & gold) / len(gold))
    if not recalls:
        raise ValueError("no record with gold objects")
    return {"P": 100 * tp / max(named, 1), "R": 100 * sum(recalls) / len(recalls), "h": fp / len(recalls),
            "n": len(recalls)}


def lexicon_pairs(refs: dict[str, list[str]], captions: dict[str, str], ids: list[str] | None = None) -> list:
    """(gold, mentioned) per image in the order of ids (default: ascending): gold = 113-lexicon objects of the
    references (rescap.chair.objects_in, as gate.store_funnel), mentioned = those of the caption; a missing caption
    mentions nothing."""
    repo()
    from rescap.chair import objects_in

    return [(set().union(*[set(objects_in(c)) for c in refs[i]]), set(objects_in(captions.get(i, ""))))
            for i in (ids if ids is not None else sorted(refs))]


def sup_point(records: list[dict], rows: list[dict], k0_point: dict) -> dict:
    """Supervision side of one point from its store rows, in the records' order (as gate.store_funnel); refuses
    unless R and P equal the point's k0.json values exactly, so h_sup comes from the very store K0 scored."""
    from . import store

    refs = {r["image_id"]: r["reference_captions"] for r in records}
    f = funnel_counts(lexicon_pairs(refs, store.detailed_captions(rows), [r["image_id"] for r in records]))
    if f["R"] != k0_point["R"] or f["P"] != k0_point["P"]:
        raise SystemExit("REFUSED the store does not give the k0.json R_sup and P_sup of its point")
    return {"R": k0_point["R"], "P": k0_point["P"], "h": f["h"], "n": f["n"]}


def ratios(sup: dict, stu: dict) -> dict:
    """sup / stu: label -> {R, h} for the labels present. Two-point TR between OP_strict and OP*; slopes over all
    five labels only when all five are present on both sides."""
    out = {}
    if {"OP_strict", "OP*"} <= set(sup) & set(stu):
        for m in ("R", "h"):
            d_sup = sup["OP*"][m] - sup["OP_strict"][m]
            out[f"TR_{m}"] = (stu["OP*"][m] - stu["OP_strict"][m]) / d_sup if d_sup else None
    if set(LABELS) <= set(sup) & set(stu):
        for m in ("R", "h"):
            x = np.array([sup[k][m] for k in LABELS])
            y = np.array([stu[k][m] for k in LABELS])
            xc = x - x.mean()
            out[f"slope_{m}"] = float((xc * (y - y.mean())).sum() / (xc ** 2).sum()) if (xc ** 2).sum() else None
    out["pairs"] = {k: {"sup": sup.get(k), "student": stu.get(k)} for k in LABELS}
    return out
