"""M3 MME check (CODE_NEEDS C18 with ERRATUM_O31_7 CD-10, C57): parser, scoring with a paired image bootstrap, the laptop
overlap pass, and the pin record. Ported from pkg4.

Parser (CD-10): an output counts as "yes" (or "no") iff the first maximal run of letters of the stripped, lower-cased
output equals "yes" (or "no"); anything else is wrong (no model extracts answers).
Pin record (CD-10): M3's MME copy is the one named in a pin record {repository, revision, files: {path: sha256},
terms, terms_allow, recorded_utc} made before the first MME output; without it, or if terms_allow is not true, M3 is
NOT RUN. Its stamp, and whether it is earlier than the t0 of G3's launch.json, are reported beside M3's rows. Per subtask: acc = correct questions / questions, acc+ = images with both questions correct / images,
score = 100 (acc + acc+); totals = sums over MME's perception and cognition subtasks. CIs: paired bootstrap over MME
images (shared index matrix, B = 10,000, seed 20261127). Custody: on the laptop, before any MME image goes to the PC,
every MME image is checked against KV-4,224 by exact sha and the committed W25 rule (x = MME: a hit leaves MME).
Decoding (host): MME's own question text, greedy, 10 new tokens, bf16 base, batch 1 (decode.make_generate).
"""
from __future__ import annotations

import re

import numpy as np

from . import metrics, overlap

MAX_NEW = 10
PERCEPTION = ("existence", "count", "position", "color", "posters", "celebrity", "scene", "landmark", "artwork", "OCR")
COGNITION = ("commonsense_reasoning", "numerical_calculation", "text_translation", "code_reasoning")
_WORD = re.compile(r"[^\W\d_]+")
PIN_KEYS = ("repository", "revision", "files", "terms", "terms_allow", "recorded_utc")


def parse(output: str) -> str | None:
    m = _WORD.search(output.strip().lower())
    return m.group(0) if m and m.group(0) in ("yes", "no") else None


def check_pin(pin: dict, items_path, g3_t0: float | None) -> dict:
    """CD-10: the pin record names the copy and allows the use; the items file is one of its pinned files."""
    import hashlib
    from datetime import datetime, timezone
    from pathlib import Path

    if not isinstance(pin, dict) or any(k not in pin for k in PIN_KEYS) or not isinstance(pin["files"], dict) \
            or not pin["files"]:
        raise SystemExit("REFUSED M3 is NOT RUN: no complete MME pin record (CD-10)")
    if pin["terms_allow"] is not True:
        raise SystemExit("REFUSED M3 is NOT RUN: the recorded terms do not allow this use (CD-10)")
    items_sha = hashlib.sha256(Path(items_path).read_bytes()).hexdigest()
    if items_sha not in pin["files"].values():
        raise SystemExit("REFUSED the MME items file is not one of the pin record's files")
    when = datetime.strptime(pin["recorded_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp()
    return {"pin_recorded_utc": pin["recorded_utc"], "before_g3_t0": None if g3_t0 is None else when < g3_t0,
            "repository": pin["repository"], "revision": pin["revision"], "pin_time": when}


def image_rows(rows: list[dict]) -> list[dict]:
    """rows: [{image, subtask, answer (gold yes/no), output}] -> per image {subtask, n_q, n_correct, both}."""
    per: dict = {}
    for r in rows:
        if r["subtask"] not in PERCEPTION + COGNITION:
            raise SystemExit(f"REFUSED unknown MME subtask {r['subtask']!r}")
        d = per.setdefault((r["subtask"], r["image"]), {"subtask": r["subtask"], "n_q": 0, "n_correct": 0})
        d["n_q"] += 1
        d["n_correct"] += parse(r["output"]) == r["answer"].strip().lower()
    out = list(per.values())
    if any(d["n_q"] != 2 for d in out):
        raise SystemExit("REFUSED every MME image has exactly two questions (acc+)")
    for d in out:
        d["both"] = int(d["n_correct"] == 2)
    return out


def scores_of(S: dict) -> dict:
    """S: column sums per subtask (q_<s>, c_<s>, i_<s>, b_<s>) -> subtask scores and the two totals."""
    out = {}
    for s in PERCEPTION + COGNITION:
        if f"i_{s}" in S:
            out[s] = 100 * (metrics._ratio(S[f"c_{s}"], S[f"q_{s}"]) + metrics._ratio(S[f"b_{s}"], S[f"i_{s}"]))
    for name, group in (("perception", PERCEPTION), ("cognition", COGNITION)):
        parts = [out[s] for s in group if s in out]
        if parts:
            out[name] = sum(parts)
    return out


def columns(img: list[dict]) -> dict:
    cols = {}
    for s in {d["subtask"] for d in img}:
        m = np.array([d["subtask"] == s for d in img], float)
        cols[f"q_{s}"] = m * np.array([d["n_q"] for d in img], float)
        cols[f"c_{s}"] = m * np.array([d["n_correct"] for d in img], float)
        cols[f"i_{s}"] = m
        cols[f"b_{s}"] = m * np.array([d["both"] for d in img], float)
    return cols


def paired(img_x: list[dict], img_y: list[dict], b: int = metrics.B_MAIN, seed: int = metrics.SEED_MAIN) -> dict:
    """X - Y per subtask and total, images paired by position (the same MME images in the same order)."""
    from .familyt import boot

    if [d["subtask"] for d in img_x] != [d["subtask"] for d in img_y]:
        raise SystemExit("REFUSED paired MME rows must cover the same images in the same order")
    cx, cy = columns(img_x), columns(img_y)
    cols = {**{f"x.{k}": v for k, v in cx.items()}, **{f"y.{k}": v for k, v in cy.items()}}

    def stat(S):
        sx = scores_of({k[2:]: v for k, v in S.items() if k.startswith("x.")})
        sy = scores_of({k[2:]: v for k, v in S.items() if k.startswith("y.")})
        return {k: sx[k] - sy[k] for k in sx}
    point, reps = boot(cols, stat, b, seed)
    return {k: {"point": point[k], "ci95": metrics.ci(reps[k])[:2], "undefined": metrics.ci(reps[k])[2]} for k in point}


def overlap_pass(feats_mme: dict, feats_kv: dict) -> dict:
    """Laptop, before any push: x = MME images vs KV-4,224 (exact sha + W25); hits leave M3's MME set."""
    r = overlap.rule(feats_mme, feats_kv)
    hit = np.asarray(feats_mme["ids"])[r["excluded"]].tolist()
    return {"removed": sorted(hit), "kept": sorted(set(feats_mme["ids"]) - set(hit)),
            "counts": {k: int(v.sum()) for k, v in r.items()}}


def require_cleared(item_ids: list[str], ov: dict) -> None:
    """The host runner refuses any MME item that the laptop pass did not keep (or a missing pass)."""
    if not ov or set(item_ids) - set(ov.get("kept", [])):
        raise SystemExit("REFUSED MME items not cleared by the laptop overlap pass")
