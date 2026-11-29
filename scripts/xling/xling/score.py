"""XLING-AGREE scorer (CPU, numpy): co-mention rates, chance rate, pi_V, paired image bootstrap, sensitivity rows.

    python3 -I -B -m xling.score --run RUN --annotations annotations_trainval2014.zip --out RUN/result.json

Definitions (PILOT_PREREG.md section 4). Per image i: V_i, P_i = COCO-80 classes of the fresh y_vi, y_vp (matcher v2);
E_i = classes of y_en (CHAIR synonyms); G_i = classes with an instance in instances_train2014. Vietnamese arm: pairs (i, c), c in V_i;
A_en = [c in E_i], A_vp = [c in P_i], R = [c in G_i]. c_R(x) = mean A_x over R = 1, c_H(x) = mean A_x over R = 0.
e_c = share of images with c not in G_i and not in V_i whose y_en names c; e = mean of e_c over the R = 0 pairs;
pi_V = (c_H(en) - e) / (c_R(en) - e), reported only when c_R(en) - e >= 0.2. English arm: the same with the roles of
y_en and y_vi swapped. Coverage-adjusted rate (CC-545 X4): c_H*(vp) = c_H(vp) x c_R(en) / c_R(vp), UNDEFINED when
c_R(vp) is UNDEFINED or 0, and d_lang_adj = c_H*(vp) - c_H(en); both are recomputed inside every bootstrap replicate
(raw d_lang is reported and never decides). Bootstrap: images resampled with replacement, B = 10,000, seed 20261128, 95 % percentile
intervals. A rate on fewer than MIN_PAIRS pairs is UNDEFINED (None).
"""
from __future__ import annotations

import argparse
import json
import zipfile
from pathlib import Path

import numpy as np

from . import lex
from .decode import ARMS, sha_file

SEED, B, MIN_PAIRS, MIN_IMAGES, PI_GUARD = 20261128, 10_000, 100, 2_000, 0.2
GOLD = "annotations/instances_train2014.json"
STATS = ("c_R_en", "c_H_en", "c_R_vp", "c_H_vp", "c_H_vp_adj", "e", "pi_V", "d_sep", "d_lang", "d_lang_adj", "d_cov",
         "c_H_vp_or", "c_H_vp_rd", "d_lang_min",
         "EN_c_R", "EN_c_H", "EN_e", "EN_pi_V")


def gold_classes(zip_path: Path, member: str, ids: set[int]) -> dict[int, set[str]]:
    inst = json.loads(zipfile.ZipFile(zip_path).read(member))
    name = {c["id"]: c["name"] for c in inst["categories"]}
    lex.check_classes(set(name.values()))
    gold: dict[int, set[str]] = {i: set() for i in ids}
    for a in inst["annotations"]:
        if a["image_id"] in gold:
            gold[a["image_id"]].add(name[a["category_id"]])
    return gold


def instance_counts(zip_path: Path, member: str, ids: set[int]) -> dict[str, int]:
    inst = json.loads(zipfile.ZipFile(zip_path).read(member))
    name = {c["id"]: c["name"] for c in inst["categories"]}
    n: dict[str, int] = {}
    for a in inst["annotations"]:
        if a["image_id"] in ids:
            n[name[a["category_id"]]] = n.get(name[a["category_id"]], 0) + 1
    return n


def arrays(ids, vi, en, vp, gold, classes, keep_mention=lambda c, terms: True) -> dict:
    """Per-image count matrices (N x K) that every statistic and every bootstrap replicate is a ratio of."""
    terms, syn = lex.load_vi_terms(), lex.load_synonyms()
    k = {c: j for j, c in enumerate(classes)}
    n, K = len(ids), len(classes)
    m = {x: np.zeros((n, K)) for x in ("mR", "mH", "aRen", "aHen", "aRvp", "aHvp", "den", "num",
                                       "EmR", "EmH", "EaR", "EaH", "Eden", "Enum")}
    for r, i in enumerate(ids):
        V = lex.vi_mentions(vi[i], terms)
        Vs, E, Pp, G = set(V), lex.en_classes(en[i], syn), set(lex.vi_mentions(vp[i], terms)), gold[i]
        for c in classes:
            j = k[c]
            if c in Vs and keep_mention(c, V[c]):
                t = "R" if c in G else "H"
                m["m" + t][r, j] = 1
                m["a" + t + "en"][r, j] = c in E
                m["a" + t + "vp"][r, j] = c in Pp
            if c not in G and c not in Vs:
                m["den"][r, j] = 1
                m["num"][r, j] = c in E
            if c in E:
                t = "R" if c in G else "H"
                m["Em" + t][r, j] = 1
                m["Ea" + t][r, j] = c in Vs
            if c not in G and c not in E:
                m["Eden"][r, j] = 1
                m["Enum"][r, j] = c in Vs
    return m


def _ratio(a, b):
    return np.where(b >= MIN_PAIRS, a / np.maximum(b, 1), np.nan)


def stats(m: dict, W: np.ndarray) -> dict[str, np.ndarray]:
    """Every statistic for each row of image weights W (R x N); W = ones((1, N)) is the point estimate."""
    s = {x: W @ m[x] for x in m}  # R x K weighted counts
    tot = {x: s[x].sum(1) for x in s}
    out = {"c_R_en": _ratio(tot["aRen"], tot["mR"]), "c_H_en": _ratio(tot["aHen"], tot["mH"]),
           "c_R_vp": _ratio(tot["aRvp"], tot["mR"]), "c_H_vp": _ratio(tot["aHvp"], tot["mH"])}
    e_c = s["num"] / np.maximum(s["den"], 1)
    out["e"] = np.where(tot["mH"] >= MIN_PAIRS, (e_c * s["mH"]).sum(1) / np.maximum(tot["mH"], 1), np.nan)
    Ee_c = s["Enum"] / np.maximum(s["Eden"], 1)
    out["EN_c_R"], out["EN_c_H"] = _ratio(tot["EaR"], tot["EmR"]), _ratio(tot["EaH"], tot["EmH"])
    out["EN_e"] = np.where(tot["EmH"] >= MIN_PAIRS, (Ee_c * s["EmH"]).sum(1) / np.maximum(tot["EmH"], 1), np.nan)
    for p, (cr, ch, e) in {"": ("c_R_en", "c_H_en", "e"), "EN_": ("EN_c_R", "EN_c_H", "EN_e")}.items():
        gap = out[cr] - out[e]
        out[p + "pi_V"] = np.where(gap >= PI_GUARD, (out[ch] - out[e]) / np.where(gap == 0, np.nan, gap), np.nan)
    out["d_sep"] = out["c_R_en"] - out["c_H_en"]
    out["d_lang"] = out["c_H_vp"] - out["c_H_en"]
    crvp = np.where(out["c_R_vp"] > 0, out["c_R_vp"], np.nan)  # NaN (UNDEFINED) stays NaN; 0 becomes UNDEFINED
    out["c_H_vp_adj"] = out["c_H_vp"] * out["c_R_en"] / crvp
    out["d_lang_adj"] = out["c_H_vp_adj"] - out["c_H_en"]
    out["d_cov"] = out["c_R_vp"] - out["c_R_en"]
    # CC-547 G-b2: the same contrast under two more coverage-only nulls, equal odds ratio and equal risk difference;
    # d_lang_min uses the smallest of the three adjusted rates, per replicate; UNDEFINED if any one is (NaN propagates)
    with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
        lg = {x: np.where((out[x] > 0) & (out[x] < 1), np.log(out[x] / (1 - out[x])), np.nan)
              for x in ("c_H_vp", "c_R_vp", "c_R_en")}
        out["c_H_vp_or"] = 1 / (1 + np.exp(-(lg["c_H_vp"] - lg["c_R_vp"] + lg["c_R_en"])))
    out["c_H_vp_rd"] = out["c_H_vp"] - out["d_cov"]
    out["d_lang_min"] = np.minimum(np.minimum(out["c_H_vp_adj"], out["c_H_vp_or"]), out["c_H_vp_rd"]) - out["c_H_en"]
    return out


def bootstrap(m: dict, b: int = B, seed: int = SEED, chunk: int = 500) -> dict[str, list]:
    n = next(iter(m.values())).shape[0]
    rng = np.random.default_rng(seed)
    reps = {x: [] for x in STATS}
    for start in range(0, b, chunk):
        W = rng.multinomial(n, np.full(n, 1 / n), size=min(chunk, b - start)).astype(float)
        for x, v in stats(m, W).items():
            reps[x].append(v)
    ci = {}
    for x in STATS:
        v = np.concatenate(reps[x])
        v = v[np.isfinite(v)]
        ci[x] = [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))] if len(v) >= 0.95 * b else None
    return ci


def row(m: dict, b: int = B) -> dict:
    pt = {x: (None if not np.isfinite(v[0]) else float(v[0])) for x, v in stats(m, np.ones((1, m["mR"].shape[0]))).items()}
    counts = {"pairs_R": int(m["mR"].sum()), "pairs_H": int(m["mH"].sum())}
    return {"point": pt, "ci95": bootstrap(m, b), "counts": counts}


def complete_prefix(order: list[int], done: dict[str, set[int]]) -> list[int]:
    """Images of the work order up to the first one missing from any arm (the cap stop leaves one prefix)."""
    out = []
    for i in order:
        if not all(i in done[a] for a in ARMS):
            break
        out.append(i)
    return out


def score(run: Path, ann: Path, b: int = B) -> dict:
    work = json.loads((run / "work.json").read_text())
    caps = {a: {r["cocoid"]: r["caption"] for r in map(json.loads, (run / f"coco_{a}.jsonl").read_text(encoding="utf-8").splitlines())}
            if (run / f"coco_{a}.jsonl").exists() else {} for a in ARMS}
    classes = sorted(set(lex.load_synonyms().values()))
    res = {"inputs": {"annotations": sha_file(ann),
                      **{f"coco_{a}": sha_file(run / f"coco_{a}.jsonl") for a in ARMS if (run / f"coco_{a}.jsonl").exists()}},
           "B": b, "seed": SEED, "rows": {}}
    ids = complete_prefix(work["coco"], {a: set(caps[a]) for a in ARMS})
    res["coco_images_scored"], res["coco_images_planned"] = len(ids), len(work["coco"])
    if len(ids) < MIN_IMAGES:
        res["status"] = "NOT_RUN"
        return res
    res["status"] = "SCORED"
    gold = gold_classes(ann, GOLD, set(ids))
    n_inst = instance_counts(ann, GOLD, set(ids))
    args = (ids, caps["vi"], caps["en"], caps["vp"], gold, classes)
    res["rows"]["all"] = row(arrays(*args), b)
    res["rows"]["filtered"] = row(arrays(*args, keep_mention=lambda c, t: not lex.head_listed(t)), b)
    big = {c for c, v in n_inst.items() if v >= 50}
    res["rows"]["cls50"] = row(arrays(*args, keep_mention=lambda c, t: c in big), b)
    res["classes_ge50"] = len(big)
    terms = lex.load_vi_terms()
    removed: dict[str, int] = {}
    for i in ids:
        for c, t in lex.vi_mentions(caps["vi"][i], terms).items():
            if lex.head_listed(t):
                for h in {w for x in t for w in x.split() if w in lex.HEADS}:
                    removed[h] = removed.get(h, 0) + 1
    res["filtered_removed_by_head"] = removed
    res["empty_captions"] = {f"coco_{a}": sum(not v for v in caps[a].values()) for a in ARMS}
    return res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    for x in ("--run", "--annotations", "--out"):
        ap.add_argument(x, type=Path, required=True)
    a = ap.parse_args(argv)
    res = score(a.run, a.annotations)
    a.out.write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({"status": res["status"], "images": res["coco_images_scored"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
