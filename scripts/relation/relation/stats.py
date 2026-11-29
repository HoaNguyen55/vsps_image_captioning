"""RELATION analysis (CPU, numpy): risk-coverage, DR@85 by select-and-read, out-of-fold logistic fusion, paired
image-clustered bootstrap, complementarity, offset terciles, the noise-model checks and NOISE-CAL.

    python3 -I -B -m relation.stats noise   --run RUN      # writes noise_prediction.json (+ .sha256) first
    python3 -I -B -m relation.stats analyse --run RUN      # refuses without it; writes result.json

DR@85 (PILOT_PREREG.md section 4.5): thresholds t_R <= t_S on a 41-point grid (probability scale for W0 and fusion
scores; 41 label-free quantiles of the selection half for the W1 margin); SUPPORTED iff x >= t_S, REJECTED iff
x < t_R. On each image half, the pair with the largest decisive rate among pairs with accuracy >= 0.85 and >= 30
decided is selected (ties: higher accuracy, then the first pair), then read on the other half; the two readings are
averaged. No qualifying pair in a selection half = DR 0 for that reading. Bootstrap: B = 10,000 image resamples,
seed 20261128, the same resamples for every method of one language (paired); thresholds re-selected in each.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np

from . import geo
from .gpu import complete, gkey, ground_items, parse_boxes, pkey, probe_items, qkey, statements, FAMILIES
from .prep import CLAIM, GEO, sha_file

SEED, B, TARGET, MIN_DEC, MIN_BIN, NGRID = 20261128, 10_000, 0.85, 30, 50, 41
FAMS4 = ("left", "right", "above", "below")
EPS = 1e-6


def logit(p):
    p = np.clip(np.asarray(p, float), EPS, 1 - EPS)
    return np.log(p / (1 - p))


# ------------------------------------------------------------------ threshold curves
class Curve:
    """Precomputed decided / correct matrices of one score on the two halves, for the select-and-read rule."""

    def __init__(self, x, y, half, kind: str):
        self.x, self.y, self.half = np.asarray(x, float), np.asarray(y, int), np.asarray(half, int)
        self.parts = []
        for f in (0, 1):
            sel, read = self.half == f, self.half != f
            grid = np.linspace(0, 1, NGRID) if kind == "prob" else np.quantile(self.x[sel], np.linspace(0, 1, NGRID))
            a, b = np.triu_indices(NGRID)  # t_R = grid[a] <= t_S = grid[b]
            tr, ts = grid[a], grid[b]
            mats = []
            for m in (sel, read):
                xs, ys = self.x[m], self.y[m]
                S = xs[None, :] >= ts[:, None]
                R = (xs[None, :] < tr[:, None]) & ~S
                mats.append(((S | R).astype(float), ((S & (ys == 1)) | (R & (ys == 0))).astype(float), m))
            self.parts.append((mats, tr, ts))

    def read(self, w, target: float = TARGET):
        """w = statement weights (R x n). Returns (DR averaged over the two readings, ACC averaged, chosen pair per
        reading (R x 2, -1 = none))."""
        w = np.atleast_2d(w)
        drs, accs, idxs = [], [], []
        for (sel, read), _tr, _ts in self.parts:
            (Ds, Cs, ms), (Dr, Cr, mr) = sel, read
            ws, wr = w[:, ms], w[:, mr]
            dec, cor, tot = ws @ Ds.T, ws @ Cs.T, ws.sum(1, keepdims=True)
            acc = np.where(dec > 0, cor / np.maximum(dec, 1e-12), 0)
            ok = (acc >= target - 1e-12) & (dec >= MIN_DEC)
            key = np.where(ok, (dec / np.maximum(tot, 1e-12)) * 1e6 + acc, -np.inf)
            idx = np.where(ok.any(1), key.argmax(1), -1)
            rd = np.einsum("rn,rn->r", wr, Dr[np.maximum(idx, 0)])
            rc = np.einsum("rn,rn->r", wr, Cr[np.maximum(idx, 0)])
            drs.append(np.where(idx >= 0, rd / np.maximum(wr.sum(1), 1e-12), 0.0))
            accs.append(np.where((idx >= 0) & (rd > 0), rc / np.maximum(rd, 1e-12), np.nan))
            idxs.append(idx)
        acc = np.vstack(accs)
        fin = np.isfinite(acc)
        acc_mean = np.where(fin.any(0), np.where(fin, acc, 0).sum(0) / np.maximum(fin.sum(0), 1), np.nan)
        return (drs[0] + drs[1]) / 2, acc_mean, np.vstack(idxs).T

    def undecided_or_wrong(self) -> np.ndarray:
        """Statements (bool, n) that W1 leaves undecided or gets wrong in the read halves at its DR@85 point."""
        _dr, _acc, idx = self.read(np.ones((1, len(self.x))))
        out = np.zeros(len(self.x), bool)
        for f, ((sel, read), tr, ts) in enumerate(self.parts):
            m = read[2]
            if idx[0, f] < 0:
                out[m] = True
                continue
            xs, ys = self.x[m], self.y[m]
            S = xs >= ts[idx[0, f]]
            R = (xs < tr[idx[0, f]]) & ~S
            out[m] = ~((S & (ys == 1)) | (R & (ys == 0)))
        return out


# ------------------------------------------------------------------ logistic fusion, out of fold by image
def fit_logistic(X, y, lam: float = 1.0, iters: int = 100):
    mu, sd = X.mean(0), X.std(0)
    sd[sd == 0] = 1
    Z = np.c_[np.ones(len(X)), (X - mu) / sd]
    w = np.zeros(Z.shape[1])
    reg = np.full(Z.shape[1], lam)
    reg[0] = 0
    for _ in range(iters):
        p = 1 / (1 + np.exp(-np.clip(Z @ w, -30, 30)))
        g = Z.T @ (p - y) + reg * w
        H = (Z * (p * (1 - p))[:, None]).T @ Z + np.diag(reg + 1e-9)
        step = np.linalg.solve(H, g)
        w -= step
        if np.abs(step).max() < 1e-10:
            break
    return mu, sd, w


def predict(model, X):
    mu, sd, w = model
    return 1 / (1 + np.exp(-np.clip(np.c_[np.ones(len(X)), (X - mu) / sd] @ w, -30, 30)))


def oof(X, y, fold) -> np.ndarray:
    out = np.zeros(len(y))
    for f in sorted(set(fold.tolist())):
        tr, te = fold != f, fold == f
        out[te] = predict(fit_logistic(X[tr], y[tr]), X[te])
    return out


def auroc(x, y) -> float | None:
    x, y = np.asarray(x, float), np.asarray(y, int)
    n1, n0 = int(y.sum()), int((1 - y).sum())
    if not n1 or not n0:
        return None
    order = np.argsort(x, kind="mergesort")
    ranks = np.empty(len(x))
    xs = x[order]
    i = 0
    while i < len(x):
        j = i
        while j + 1 < len(x) and xs[j + 1] == xs[i]:
            j += 1
        ranks[order[i:j + 1]] = (i + j) / 2 + 1
        i = j + 1
    return float((ranks[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def weights(img_idx: np.ndarray, n_img: int, b: int, seed: int = SEED, chunk: int = 500):
    """Yields statement-weight chunks (R x n) of image-clustered resamples; deterministic for a seed."""
    rng = np.random.default_rng(seed)
    for start in range(0, b, chunk):
        W = rng.multinomial(n_img, np.full(n_img, 1 / n_img), size=min(chunk, b - start)).astype(float)
        yield W[:, img_idx]


def ci(v) -> list | None:
    v = np.asarray(v, float)
    v = v[np.isfinite(v)]
    return [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))] if len(v) else None


# ------------------------------------------------------------------ offset terciles
def tercile_rates(err, absd, scored, w):
    """Weighted error rate in the bottom and top |offset| terciles (fixed cut points) among `scored` statements."""
    q1, q2 = np.quantile(absd, [1 / 3, 2 / 3])
    bot, top = (absd <= q1) & scored, (absd > q2) & scored
    w = np.atleast_2d(w)
    eb = (w * (err & bot)).sum(1) / np.maximum((w * bot).sum(1), 1e-12)
    et = (w * (err & top)).sum(1) / np.maximum((w * top).sum(1), 1e-12)
    return eb, et, int(bot.sum()), int(top.sum())


def ratio_row(err, absd, scored, img_idx, n_img, b) -> dict:
    eb, et, nb, nt = tercile_rates(err, absd, scored, np.ones((1, len(err))))
    if nb < MIN_BIN or nt < MIN_BIN or eb[0] == 0:
        return {"ratio": None, "ci95": None, "n_bottom": nb, "n_top": nt, "err_bottom": float(eb[0]), "err_top": float(et[0]),
                "status": "UNDEFINED"}
    reps = []
    for W in weights(img_idx, n_img, b, seed=SEED + 7):
        rb, rt, _, _ = tercile_rates(err, absd, scored, W)
        reps.append(np.where(rb > 0, rt / np.maximum(rb, 1e-12), np.nan))
    return {"ratio": float(et[0] / eb[0]), "ci95": ci(np.concatenate(reps)), "n_bottom": nb, "n_top": nt,
            "err_bottom": float(eb[0]), "err_top": float(et[0]), "status": "DEFINED"}


# ------------------------------------------------------------------ assembling the per-statement table
def load_inputs(run: Path):
    rows = statements(run)
    gb = json.loads((run / "boxes.json").read_text())
    g_rows = complete(run / "ground", ground_items(rows), gkey)
    probes = {}
    for fam in FAMILIES:
        r = complete(run / f"probe_{fam}", probe_items(rows), pkey)
        probes[fam] = None if r is None else {x["key"]: x["p_yes"] for x in r}
    parses = None
    if g_rows is not None:
        parses = {tuple(x["key"].split("|", 1)): parse_boxes(x["raw"], x["w_res"], x["h_res"], x["w"], x["h"]) for x in g_rows}
    return rows, gb, parses, probes


def geo_table(rows, gb, parses) -> list[dict]:
    """Per statement of a geometry family: R_own and R_gold states, own and gold features, gold |offset|."""
    out = []
    for r in rows:
        if r["family"] not in GEO:
            out.append(None)
            continue
        key = str(r["image"])
        B, C = gb["boxes"].get(key, {}).get(r["s"], []), gb["boxes"].get(key, {}).get(r["o"], [])
        ps, po = parses[(key, r["s"])], parses[(key, r["o"])]
        d_gold = geo.signed(r["family"], *geo.offsets(B[0], C[0])) if len(B) == 1 and len(C) == 1 else None
        d_own = geo.signed(r["family"], *geo.offsets(ps["boxes"][0], po["boxes"][0])) \
            if ps["reason"] == "single" and po["reason"] == "single" else None
        out.append({"own": geo.own_state(r["family"], ps, po), "gold": geo.gold_state(r["family"], B, C),
                    "f_own": geo.features(r["family"], ps["boxes"], po["boxes"]),
                    "f_gold": geo.features(r["family"], B, C), "d_gold": d_gold, "d_own": d_own})
    return out


def correct(state: str, label: int) -> bool:
    return (state == "S" and label == 1) or (state == "C" and label == 0)


def noise_calls(rows, gb, parses, images=None) -> list:
    seen, calls = set(), []
    for r in rows:
        if r["family"] not in FAMS4 or (images is not None and r["image"] not in images):
            continue
        for c in (r["s"], r["o"]):
            k = (str(r["image"]), c)
            if k not in seen:
                seen.add(k)
                calls.append((parses[k], gb["boxes"].get(k[0], {}).get(c, [])))
    return calls


def noise_prediction(run: Path) -> dict:
    """Written and hashed before any R_own accuracy or fusion DR@85 is read (FOUNDATIONS.md (c), (d)2)."""
    rows, gb, parses, _ = load_inputs(run)
    if parses is None:
        raise SystemExit("NOT RUN: the grounding job is not complete")
    gt = geo_table(rows, gb, parses)
    nm = geo.noise(noise_calls(rows, gb, parses))
    fam_acc, pred, n_own = {}, {}, {}
    for f in FAMS4:
        idx = [k for k, r in enumerate(rows) if r["family"] == f and gt[k]["gold"] != "U"]
        fam_acc[f] = sum(correct(gt[k]["gold"], rows[k]["label"]) for k in idx) / len(idx) if idx else None
        pred[f] = geo.predicted_acc(nm["g_eff"], fam_acc[f]) if fam_acc[f] is not None and nm["g_eff"] == nm["g_eff"] else None
        n_own[f] = sum(1 for k, r in enumerate(rows) if r["family"] == f and gt[k]["own"] != "U")  # label-free
    tot = sum(n_own[f] for f in FAMS4 if pred[f] is not None)
    pooled = sum(n_own[f] * pred[f] for f in FAMS4 if pred[f] is not None) / tot if tot else None
    rec = {"noise": nm, "acc_gold_by_family": fam_acc, "predicted_acc_own_by_family": pred,
           "own_decided_by_family": n_own, "predicted_acc_own_pooled": pooled}
    f = run / "noise_prediction.json"
    f.write_text(json.dumps(rec, indent=1) + "\n")
    (run / "noise_prediction.json.sha256").write_text(f"{sha_file(f)}  noise_prediction.json\n")
    return rec


# ------------------------------------------------------------------ the analysis
def w_scores(rows, probes_f, lang):
    """W0 (probability) and W1 (claim logit minus contradiction logit; logit W0 without a contradiction)."""
    w0, w1 = [], []
    for r in rows:
        q, qc = (r["q_en"], r["q_en_contra"]) if lang == "en" else (r["q_vi"], r["q_vi_contra"])
        s = probes_f[f"{r['image']}|{qkey(lang, q)}"]
        w0.append(s)
        w1.append(float(logit(s) - logit(probes_f[f"{r['image']}|{qkey(lang, qc)}"])) if qc else float(logit(s)))
    return np.array(w0), np.array(w1)


def analyse(run: Path, b: int = B) -> dict:
    nf = run / "noise_prediction.json"
    if not nf.exists() or (run / "noise_prediction.json.sha256").read_text().split()[0] != sha_file(nf):
        raise SystemExit("REFUSED analyse needs the hashed noise_prediction.json written first")
    npred = json.loads(nf.read_text())
    rows, gb, parses, probes = load_inputs(run)
    res = {"pool": json.loads((run / "prep.json").read_text()).get("pool", "train"),
           "noise_prediction_sha256": sha_file(nf), "B": b, "seed": SEED,
           "verifiers": {f: ("RUN" if probes[f] is not None else "NOT RUN") for f in FAMILIES}}
    if parses is None or not any(v is not None for v in probes.values()):
        res["status"] = "NOT_RUN"
        return res
    res["status"] = "SCORED"
    gt = geo_table(rows, gb, parses)
    # per-family (DR, ACC) of the box rules, English statement set
    res["box_rules"] = {}
    for f in GEO:
        idx = [k for k, r in enumerate(rows) if r["family"] == f]
        row = {}
        for which in ("own", "gold"):
            dec = [k for k in idx if gt[k][which] != "U"]
            row[which] = {"n": len(idx), "DR": len(dec) / len(idx) if idx else None,
                          "ACC": sum(correct(gt[k][which], rows[k]["label"]) for k in dec) / len(dec) if dec else None}
        res["box_rules"][f] = row
    # d2: the noise model against R_own's observed pooled accuracy (English claim set)
    cl = [k for k, r in enumerate(rows) if r["family"] in FAMS4 and gt[k]["own"] != "U"]
    obs = sum(correct(gt[k]["own"], rows[k]["label"]) for k in cl) / len(cl) if cl else None
    res["d2"] = {"observed_acc_own_pooled": obs, "predicted": npred["predicted_acc_own_pooled"],
                 "diff": None if obs is None or npred["predicted_acc_own_pooled"] is None else obs - npred["predicted_acc_own_pooled"]}
    res["by_verifier"], auc_pool = {}, {}
    sets = {lang: [k for k, r in enumerate(rows) if r["family"] in CLAIM[lang] and (lang == "en" or r["vi_kept"])]
            for lang in ("en", "vi")}
    for fam, pf in probes.items():
        if pf is None:
            continue
        res["by_verifier"][fam] = {}
        xs, ys = [], []
        for lang, ids in sets.items():
            sub = [rows[k] for k in ids]
            w0, w1 = w_scores(sub, pf, lang)
            xs.append(w1)
            ys.append(np.array([r["label"] for r in sub]))
        auc_pool[fam] = auroc(np.concatenate(xs), np.concatenate(ys))
    res["w1_auroc_pooled"] = auc_pool
    strong = max(auc_pool, key=lambda f: (auc_pool[f] if auc_pool[f] is not None else -1, f == "qwen"))
    res["stronger"] = strong
    for lang, ids in sets.items():
        sub, g = [rows[k] for k in ids], [gt[k] for k in ids]
        y = np.array([r["label"] for r in sub])
        half = np.array([r["half"] for r in sub])
        fold = np.array([r["fold"] for r in sub])
        imgs = sorted({r["image"] for r in sub})
        img_idx = np.array([imgs.index(r["image"]) for r in sub])
        onehot = np.array([[r["family"] == f for f in CLAIM[lang]] for r in sub], float)
        F_own, F_gold = np.array([x["f_own"] for x in g]), np.array([x["f_gold"] for x in g])
        geo_only = Curve(oof(np.c_[F_own, onehot], y, fold), y, half, "prob")
        own = np.array([x["own"] for x in g])
        gold = np.array([x["gold"] for x in g])
        own_ok = np.array([correct(s, l) for s, l in zip(own, y)])
        gold_ok = np.array([correct(s, l) for s, l in zip(gold, y)])
        # P_geo within each training fold
        pg = np.zeros(len(sub))
        for f in sorted(set(fold.tolist())):
            tr_imgs = {r["image"] for r, fo in zip(sub, fold) if fo != f}
            nm = geo.noise(noise_calls(rows, gb, parses, tr_imgs))
            dec_tr = [(abs(x["d_gold"]), gold_ok[k]) for k, (x, fo) in enumerate(zip(g, fold))
                      if fo != f and x["gold"] != "U" and x["d_gold"] is not None]
            if dec_tr:
                cut = np.quantile([a for a, _ in dec_tr], 2 / 3)
                top = [ok for a, ok in dec_tr if a > cut]
                plateau = sum(top) / len(top) if top else 0.5
            else:
                plateau = 0.5
            for k in np.where(fold == f)[0]:
                fam = sub[k]["family"]
                sig = nm["sigma_x"] if geo.AXIS[fam] == "x" else nm["sigma_y"]
                pg[k] = geo.p_geo(g[k]["d_own"], sig, nm["g_eff"], plateau)
        # terciles over statements R_gold decides (verifier-independent rows)
        tset = np.array([x["gold"] != "U" and x["d_gold"] is not None for x in g])
        absd = np.array([abs(x["d_gold"]) if x["d_gold"] is not None else np.nan for x in g])
        if tset.sum() >= 3:
            a_t, s_t, e_gold = absd[tset], np.ones(tset.sum(), bool), ~gold_ok[tset]
            res.setdefault("terciles", {})[lang] = {
                "R_gold": ratio_row(e_gold, a_t, s_t, img_idx[tset], len(imgs), b),
                "R_own": ratio_row(~own_ok[tset], a_t, own[tset] != "U", img_idx[tset], len(imgs), b)}
            q1, q2 = np.quantile(a_t, [1 / 3, 2 / 3])
            gnoise = npred["noise"]["g_eff"]
            terc = []
            for lo, hi in ((-1, q1), (q1, q2), (q2, np.inf)):
                m = (a_t > lo) & (a_t <= hi)
                od = m & (own[tset] != "U")
                obs_t = float(own_ok[tset][od].mean()) if od.any() else None
                pred_t = geo.predicted_acc(gnoise, float(gold_ok[tset][m].mean())) if m.any() else None
                terc.append({"observed_own": obs_t, "predicted_own": pred_t,
                             "within_3": None if obs_t is None or pred_t is None else abs(obs_t - pred_t) <= 0.03})
            res["terciles"][lang]["noise_model_by_tercile"] = terc
        for fam, pf in probes.items():
            if pf is None:
                continue
            w0, w1 = w_scores(sub, pf, lang)
            Wf = np.c_[w0, logit(w0), w1, w1 - logit(w0)]
            fus = Curve(oof(np.c_[Wf, F_own, onehot], y, fold), y, half, "prob")
            fus_gold = Curve(oof(np.c_[Wf, F_gold, onehot], y, fold), y, half, "prob")
            fus_pg = Curve(oof(np.c_[Wf, logit(pg), F_own[:, :1], onehot], y, fold), y, half, "prob")
            cw1 = Curve(w1, y, half, "margin")
            one = np.ones((1, len(y)))
            pts = {name: c.read(one) for name, c in (("W1", cw1), ("fusion", fus), ("geo_only", geo_only),
                                                    ("fusion_gold", fus_gold), ("fusion_pgeo", fus_pg))}
            pt80 = {name: c.read(one, 0.80)[0][0] for name, c in (("W1", cw1), ("fusion", fus))}
            reps = {"H": [], "H_geo": [], "pgeo_minus_fusion": []}
            for W in weights(img_idx, len(imgs), b):
                d = {name: c.read(W)[0] for name, c in (("W1", cw1), ("fusion", fus), ("geo_only", geo_only),
                                                       ("fusion_pgeo", fus_pg))}
                reps["H"].append(d["fusion"] - d["W1"])
                reps["H_geo"].append(d["fusion"] - d["geo_only"])
                reps["pgeo_minus_fusion"].append(d["fusion_pgeo"] - d["fusion"])
            uw = cw1.undecided_or_wrong()
            comp = {}
            for which, st, ok in (("R_own", own, own_ok), ("R_gold", gold, gold_ok)):
                dec = uw & (st != "U")
                comp[which] = {"n_undecided_or_wrong": int(uw.sum()),
                               "share_decided_correctly": float((dec & ok).sum() / uw.sum()) if uw.any() else None,
                               "acc_among_decisions": float((dec & ok).sum() / dec.sum()) if dec.any() else None}
            fc = (w1 > 0).astype(int) == y
            split = np.array([r["vsr_split"] for r in sub])
            row = {"n": len(y), "images": len(imgs),
                   "DR85": {k: float(v[0][0]) for k, v in pts.items()},
                   "ACC85": {k: (None if not np.isfinite(v[1][0]) else float(v[1][0])) for k, v in pts.items()},
                   "DR80": {k: float(v) for k, v in pt80.items()},
                   "H": float(pts["fusion"][0][0] - pts["W1"][0][0]), "H_ci95": ci(np.concatenate(reps["H"])),
                   "H_geo": float(pts["fusion"][0][0] - pts["geo_only"][0][0]), "H_geo_ci95": ci(np.concatenate(reps["H_geo"])),
                   "pgeo_minus_fusion": float(pts["fusion_pgeo"][0][0] - pts["fusion"][0][0]),
                   "pgeo_minus_fusion_ci95": ci(np.concatenate(reps["pgeo_minus_fusion"])),
                   "complementarity": comp, "w1_auroc": auroc(w1, y), "w0_auroc": auroc(w0, y),
                   "contamination": {s: (float(fc[split == s].mean()) if (split == s).any() else None) for s in ("train", "dev", "test")}}
            if tset.sum() >= 3:
                row["tercile_W1"] = ratio_row(~fc[tset], absd[tset], np.ones(tset.sum(), bool), img_idx[tset], len(imgs), b)
            res["by_verifier"][fam][lang] = row
    # probe-only rows: every family, forced choice and AUROC of W0 and W1
    res["probe_only"] = {}
    for fam, pf in probes.items():
        if pf is None:
            continue
        for lang in ("en", "vi"):
            sub = [r for r in rows if lang == "en" or r["vi_kept"]]
            w0, w1 = w_scores(sub, pf, lang)
            for f in sorted({r["family"] for r in sub}):
                m = np.array([r["family"] == f for r in sub])
                y = np.array([r["label"] for r in sub])[m]
                res["probe_only"].setdefault(fam, {}).setdefault(lang, {})[f] = {
                    "n": int(m.sum()), "w0_auroc": auroc(w0[m], y), "w1_auroc": auroc(w1[m], y),
                    "w1_forced_acc": float(((w1[m] > 0).astype(int) == y).mean())}
    return res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("noise", "analyse"))
    ap.add_argument("--run", type=Path, required=True)
    a = ap.parse_args(argv)
    if a.cmd == "noise":
        rec = noise_prediction(a.run)
        print(json.dumps({"predicted_acc_own_pooled": rec["predicted_acc_own_pooled"], "g_eff": rec["noise"]["g_eff"]}))
        return 0
    res = analyse(a.run)
    (a.run / "result.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({"status": res["status"], "verifiers": res["verifiers"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
