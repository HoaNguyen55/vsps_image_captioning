"""Tone pilot (PILOT_PREREG_TONE.md 284c6449, ruling CC-542): scoring and CPU reads.

C01 EM, delta, broken, fixed, changed, clustered paired bootstrap (l1a.classify, l1a.boot_diff / boot_ratio)
C02 eligibility and legal sets (l1b.variants)          C03 SPAN-LOCK on l1a tokens and l1a's skeleton
C09 phase-vote flags, plurality vote, V-lock           C10 D-HALF (d1') read
C12 P-FREQ                                             C19 MARK-PROBE reads (A(S), R_A, M-1 bands, M-2)
C20 labels T-F4, T-F5, T-F7, G4 downscaled ceiling, descriptive dose rows

Every threshold of section 6 is compared in integers. The registered l1a.py / l1b.py are loaded by path after a
sha256 check; nothing of them is re-implemented. Writes ids, counts and numbers only, never answer text.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
import unicodedata
from collections import Counter
from pathlib import Path

PINS = {"l1a/l1a.py": "3922ced21fcd577ae9665978083e18748abaad90764c41acc130c9ea5f7469ac",
        "l1b/l1b.py": "391f1e88599fc70872ef62b8619f79ee7313e01186b87509489c80819f4c861a",
        "prereg_l1a/l1a_lists.json": "ac5ed047dc013cb642a325b491994d516ff8ee187c26f30fa47c0b62057e0087",
        "data/questions.jsonl": "b1729683d4710259d34836d0001e37a2907c6dc5644886185120dcc6497f35bc",
        "data/image_sizes.tsv": "9ef050c84e66fa7f923405a3ea0468f4d9200952f518f398ab6ce9f6beb4f1ba"}
GOLD_PIN = ("data/ViTextVQA_dev.json", "c6ab6a7babceb5928e393ec4cc7461c68b35f4fb19ec1a39e9366318be876b81")
PRED_PINS = {"qwen25vl_7b": "ebfddfa7ddde895ce4d66005be2a082314f48d325e7055d1332a5feaa3841645",
             "qwen3vl_8b": "c4cf7cab497da4ca1c1d8d6a0ec5e07880a7e44ad737bb1a803fef81a3b36f14",
             "internvl3_8b": "9cc4db1841248a526329d213c315dd496fa832ee6d9b9f5e6125f6f7fd4dd23e"}
TRAIN_PIN = "915f569fc9848b424c75cb16133b82730aa0ec47947a46d5a311675484e638b5"  # ViTextVQA_train.json (L-542d)
Q7, Q3, I8, G4 = "qwen25vl_7b", "qwen3vl_8b", "internvl3_8b", "gemma3_4b"
N_KEPT = 4585
B_BOOT, SEED_BOOT, SEED_DRAW = 10_000, 20261128, 20261129
# section 6: margin = delta >= +1.0 point, CI lower bound > 0, broken <= 0.5%; floor = first-pass EM >= 20%


def sha(p) -> str:
    h = hashlib.sha256()
    with Path(p).open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def _load(name: str, path: Path):
    keep = list(sys.path)  # l1a/l1b prepend repo paths at import; restored so nothing else is shadowed
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    sys.path[:] = keep
    return mod


def check_pins(stage: Path, pins: dict) -> None:
    for rel, pin in pins.items():
        if not (stage / rel).is_file() or sha(stage / rel) != pin:
            raise SystemExit(f"{rel}: missing or sha256 differs from its pin")


def registered(stage) -> tuple:
    """(l1a, l1b) from the staged folder, after checking their pins."""
    stage = Path(stage)
    check_pins(stage, PINS)
    l1a = _load("l1a", stage / "l1a/l1a.py")
    l1b = _load("l1b", stage / "l1b/l1b.py")  # finds the pre-seeded sys.modules['l1a']
    return l1a, l1b


def dev_ids(stage) -> tuple[list[str], dict, dict]:
    """ids in L1-a's decode order (questions.jsonl = qa_ids_in_order), {id: image id}, {id: file}."""
    stage = Path(stage)
    lists = json.loads((stage / "prereg_l1a/l1a_lists.json").read_text(encoding="utf-8"))
    rows = [json.loads(x) for x in (stage / "data/questions.jsonl").read_text(encoding="utf-8").splitlines()]
    ids = [str(r["qa_id"]) for r in rows]
    if ids != [str(q) for q in lists["dev"]["qa_ids_in_order"]] or lists["dev"]["excluded_empty_gold"]:
        raise SystemExit("questions.jsonl order differs from l1a_lists.json, or an empty-gold exclusion exists")
    return ids, {str(r["qa_id"]): r["image_id"] for r in rows}, {str(r["qa_id"]): r["file"] for r in rows}


def gold(stage) -> dict[str, str]:
    stage = Path(stage)
    check_pins(stage, dict([GOLD_PIN]))
    dv = json.loads((stage / GOLD_PIN[0]).read_text(encoding="utf-8"))
    return {str(x["id"]): x["answers"][0] for x in dv["annotations"]}


def stored_preds(stage, model: str) -> dict[str, str]:
    p = Path(stage) / f"l1a_preds/l1a_{model}_img.preds.json"
    if sha(p) != PRED_PINS[model]:
        raise SystemExit(f"{p.name}: sha256 differs from its pin")
    return json.loads(p.read_text(encoding="utf-8"))["predictions"]


def header_sizes(stage) -> dict[str, tuple[int, int]]:
    """{file: (H, W)} from image_sizes.tsv (header sizes); a 0 x 0 row is kept as (0, 0) and never guessed."""
    rows = [x.split("\t") for x in (Path(stage) / "data/image_sizes.tsv").read_text().splitlines()[1:]]
    return {n: (int(h), int(w)) for n, w, h in rows}


# ------------------------------------------------------------------------------------------------ C01
def cls_of(l1a, g: dict, ids: list, ans: dict) -> dict[str, str]:
    return {q: l1a.classify(g[q], ans[q])["cls"] for q in ids}


def image_index(ids: list, img_of: dict) -> tuple[list[int], int]:
    imgs = sorted({img_of[q] for q in ids})
    k = {im: i for i, im in enumerate(imgs)}
    return [k[img_of[q]] for q in ids], len(imgs)


def boot_matrix(n_img: int, b: int = B_BOOT, seed: int = SEED_BOOT):
    """The one index matrix of section 6 (every arm and backbone)."""
    import numpy as np

    return np.random.default_rng(seed).integers(0, n_img, (b, n_img))


def arm_stats(l1a, c0: dict, cx: dict, sig_changed: dict, ids: list, img_idx: list, rng_idx) -> dict:
    """c0, cx: {id: class} of F0 and of arm X on the same ids; sig_changed: {id: final differs from a}.
    delta in EM points, paired image-clustered percentile CI (l1a.boot_diff with one shared matrix)."""
    import numpy as np

    r0 = np.array([c0[q] == "correct" for q in ids], float)
    rx = np.array([cx[q] == "correct" for q in ids], float)
    one = np.ones(len(ids))
    pt, lo, hi = l1a.boot_diff(rx, one, r0, one, np.array(img_idx), rng_idx)
    n, right0 = len(ids), int(r0.sum())
    net = int(rx.sum()) - right0
    broken = sum(c0[q] == "correct" and cx[q] != "correct" for q in ids)
    return {"n": n, "em0": right0 / n, "em": float(rx.sum() / n), "net": net, "delta_pts": 100 * pt, "lo_pts": 100 * lo,
            "hi_pts": 100 * hi, "broken": broken, "right0": right0,
            "broken_rate": broken / right0 if right0 else None,
            "fixed": sum(c0[q] != "correct" and cx[q] == "correct" for q in ids),
            "changed": sum(bool(sig_changed.get(q)) for q in ids)}


def meets_margin(s: dict) -> bool:
    """delta >= +1.0 point (100 * net >= n), CI lower bound > 0, broken <= 0.5% (200 * broken <= right0)."""
    return 100 * s["net"] >= s["n"] and s["lo_pts"] > 0 and 200 * s["broken"] <= s["right0"]


def passes_floor(n_right: int, n: int) -> bool:
    return 5 * n_right >= n  # first-pass EM >= 20%


# ------------------------------------------------------------------------------------------------ C02
def legal_sets(l1a, l1b, a: str) -> list[tuple[int, int, str, list[str]]]:
    """Per syllable of NFC(a): (start, end, own form, L1-b variants); no 256 cap (l1b.variants keeps its own
    108-per-syllable rule)."""
    base = unicodedata.normalize("NFC", a)
    return [(m.start(), m.end(), m.group(), l1b.variants(m.group())) for m in l1a.TOK.finditer(base)]


def eligible(l1a, l1b, a: str) -> bool:
    return any(v for *_x, v in legal_sets(l1a, l1b, a))


def toks(l1a, s: str) -> list[str]:
    return l1a.tokens(s)


def sigs(l1a, s: str) -> tuple:
    return tuple(l1a.sig(t) for t in l1a.tokens(s))


def skel(l1a, s: str) -> tuple:
    return tuple(l1a.sig(t)[0] for t in l1a.tokens(s))


# ------------------------------------------------------------------------------------------------ C03
DISTINCT = ("sig", "text")  # manifest slot spanlock_distinct: forms told apart by l1a signature or by token text


def span_lock(l1a, a: str, t: str, distinct: str) -> str:
    """Spans of len(tokens(a)) syllables of tokens(t) whose l1a skeleton equals K(a); exactly one distinct form
    -> that span (its first occurrence, l1a tokens joined by one space); otherwise a. K(final) = K(a) always."""
    if distinct not in DISTINCT:
        raise SystemExit(f"spanlock_distinct {distinct!r} is not one of {DISTINCT}")
    at, tt = l1a.tokens(a), l1a.tokens(t)
    n, ka = len(at), skel(l1a, a)
    if not n:
        return a
    spans = [tt[j:j + n] for j in range(len(tt) - n + 1)]
    hit = [s for s in spans if tuple(l1a.sig(x)[0] for x in s) == ka]
    key = (lambda s: tuple(l1a.sig(x) for x in s)) if distinct == "sig" else (lambda s: tuple(s))
    if len({key(s) for s in hit}) != 1:
        return a
    return " ".join(hit[0])


def changed(l1a, a: str, final: str) -> bool:
    return sigs(l1a, a) != sigs(l1a, final)


# ------------------------------------------------------------------------------------------------ C12
def train_counts(l1a, answers: list[str]) -> tuple[Counter, Counter]:
    """(whole-answer signature counts, syllable signature counts) of ViTextVQA train gold answers."""
    whole, syl = Counter(), Counter()
    for x in answers:
        s = sigs(l1a, x)
        if s:
            whole[s] += 1
            syl.update(s)
    return whole, syl


def _top(counter_items: list[tuple]) -> tuple | None:
    """The unique most frequent key, or None on a tie for the top."""
    if not counter_items:
        return None
    best = max(c for _k, c in counter_items)
    top = [k for k, c in counter_items if c == best]
    return top[0] if len(top) == 1 else None


def pfreq(l1a, l1b, a: str, whole: Counter, syl: Counter) -> str:
    """Each eligible a -> the member of its legal set most frequent among train gold answers: whole answer first,
    then per syllable; a tie keeps a (whole level) or keeps that syllable (syllable level)."""
    ls = legal_sets(l1a, l1b, a)
    if not any(v for *_x, v in ls):
        return a
    forms = [{l1a.sig(o.lower()): o} | {l1a.sig(v.lower()): v for v in vs} for _s, _e, o, vs in ls]
    hit = [(k, c) for k, c in whole.items() if len(k) == len(ls) and all(x in f for x, f in zip(k, forms))]
    if hit:
        choice = _top(hit)
        if choice is None:
            return a
    else:
        choice = tuple(_top([(x, syl[x]) for x in f if syl[x]]) or l1a.sig(o.lower())
                       for f, (_s, _e, o, _v) in zip(forms, ls))
    out, base = [], unicodedata.normalize("NFC", a)
    pos = 0
    for (s, e, o, _v), x, f in zip(ls, choice, forms):
        out += [base[pos:s], f[x] if x != l1a.sig(o.lower()) else o]
        pos = e
    return "".join(out + [base[pos:]])


# ------------------------------------------------------------------------------------------------ C10
def dhalf_read(l1a, g: dict, pop: list, ans_full: dict, ans_half: dict, img_idx: list, rng_idx) -> dict:
    """(d1') on one backbone over 6.2's population: b = base-letter error rate; m = mark-only error rate over items
    base-right in both conditions; evaluable iff the paired CI lower bound of b_half - b_full > 0; fires iff
    RR_m <= 1.25, i.e. 4 * diac_half <= 5 * diac_full (one denominator). m_full = 0 is NOT_EVALUABLE."""
    import numpy as np

    cf, ch = cls_of(l1a, g, pop, ans_full), cls_of(l1a, g, pop, ans_half)
    bf = np.array([cf[q] == "base" for q in pop], float)
    bh = np.array([ch[q] == "base" for q in pop], float)
    one = np.ones(len(pop))
    d, lo, hi = l1a.boot_diff(bh, one, bf, one, np.array(img_idx), rng_idx)
    brb = [q for q in pop if cf[q] != "base" and ch[q] != "base"]
    df = sum(cf[q] == "diac" for q in brb)
    dh = sum(ch[q] == "diac" for q in brb)
    out = {"n_pop": len(pop), "b_full": float(bf.sum() / len(pop)), "b_half": float(bh.sum() / len(pop)), "b_diff": d,
           "b_diff_lo": lo, "b_diff_hi": hi, "n_base_right_both": len(brb), "diac_full": df, "diac_half": dh,
           "RR_m": dh / df if df else None, "RR_b": float(bh.sum() / bf.sum()) if bf.sum() else None}  # CC-555: plain types
    out["evaluable"] = bool(lo > 0) and df > 0
    out["why_not_evaluable"] = None if out["evaluable"] else ("b does not rise" if not lo > 0 else "m_full = 0")
    out["fires"] = out["evaluable"] and 4 * dh <= 5 * df
    out["RR_m_le_RR_b_descriptive"] = (None if out["RR_m"] is None or out["RR_b"] is None
                                       else out["RR_m"] <= out["RR_b"])
    return out


def kill_f(reads: dict) -> str:
    """reads: backbone -> dhalf_read() or {"not_assessable": reason}. KILL_F iff (d1') fires on 2 of 2 evaluable;
    fewer than 2 evaluable -> NEEDS_PI; else NO_KILL."""
    ev = [r for r in reads.values() if r.get("evaluable")]
    if len(ev) < 2:
        return "NEEDS_PI"
    return "KILL_F" if all(r["fires"] for r in ev) else "NO_KILL"


# ------------------------------------------------------------------------------------------------ C09
def pv_flags(l1a, p: dict, f7_pass: str) -> dict:
    """p: {"P00","P70","P07","P77","G28"[,"R00"]} -> DF4, AF4, F7, F28[, F0]; answers compared by l1a signatures."""
    n = {k: sigs(l1a, v) for k, v in p.items()}
    four = [n[k] for k in ("P00", "P70", "P07", "P77")]
    allsame = len(set(four)) == 1
    one_skel = len({tuple(x[0] for x in s) for s in four}) == 1
    out = {"DF4": int(not allsame and one_skel), "AF4": int(not allsame), "F7": int(n["P00"] != n[f7_pass]),
           "F28": int(n["P00"] != n["G28"])}
    if "R00" in n:
        out["F0"] = int(n["P00"] != n["R00"])
    return out


def pv_vote(l1a, p: dict) -> str:
    """Plurality of {P00, P70, P07, P77} by l1a signature, ties to P00; V-lock keeps it only if its skeleton equals
    P00's, else P00."""
    order = ("P00", "P70", "P07", "P77")
    cnt = Counter(sigs(l1a, p[k]) for k in order)
    best = max(cnt.values())
    top = [s for s, c in cnt.items() if c == best]
    p00 = sigs(l1a, p["P00"])
    win = p00 if p00 in top else (top[0] if len(top) == 1 else p00)
    if tuple(x[0] for x in win) != tuple(x[0] for x in p00):
        return p["P00"]
    return next(p[k] for k in order if sigs(l1a, p[k]) == win)


def border_ok(box_resized: tuple, resized_hw: tuple, border_px: int) -> bool:
    """True if the box (x1, y1, x2, y2 in resized pixels) is at least border_px from the right and bottom edges."""
    x2, y2 = box_resized[2], box_resized[3]
    return x2 <= resized_hw[1] - border_px and y2 <= resized_hw[0] - border_px


def ratio_ci(num: list, den: list, img_idx: list, rng_idx) -> tuple:
    """sum(num) / sum(den) with the image-clustered percentile CI (l1a.boot_ratio); (nan, nan, nan) if sum(den) = 0."""
    import numpy as np

    l1a = sys.modules["l1a"]
    return l1a.boot_ratio(np.array(num, float), np.array(den, float), np.array(img_idx), rng_idx)


# ------------------------------------------------------------------------------------------------ C19
def ambiguity(prior: Counter) -> dict:
    """prior: Counter of (skeleton, tone) -> count. A(S) = 1 - max_t P(t | S), add-one smoothing over 6 tones."""
    tones = ("none", "huyen", "sac", "nga", "hoi", "nang")
    by = {}
    for (s, t), c in prior.items():
        by.setdefault(s, Counter())[t] += c
    return {s: 1 - max((c[t] + 1) / (sum(c.values()) + len(tones)) for t in tones) for s, c in by.items()}


def terciles(values: list[float]) -> tuple[float, float]:
    """Cut points (lower, upper) at the 1/3 and 2/3 order statistics of the given values."""
    v = sorted(values)
    if len(v) < 3:
        raise SystemExit("terciles need at least 3 values")
    return v[len(v) // 3], v[(2 * len(v)) // 3]


def r_a(rows: list[tuple[float, int]], cuts: tuple[float, float]) -> float | None:
    """rows: (A(S) of an eligible syllable, 1 if its marks are wrong). (error rate, top tercile) / (bottom tercile)."""
    top = [e for a, e in rows if a >= cuts[1]]
    bot = [e for a, e in rows if a < cuts[0]]
    if not top or not bot or not sum(bot):
        return None
    return (sum(top) / len(top)) / (sum(bot) / len(bot))


BANDS = ((0, 1), (1, 2), (2, 4), (4, None))  # u = h_R / 14 (MARK-PROBE bands, slot mp_bands)
MIN_BAND = 300


def band_of(u: float, bands=BANDS) -> int:
    for k, (lo, hi) in enumerate(bands):
        if u >= lo and (hi is None or u < hi):
            return k
    raise ValueError(u)


def m1_read(rows: list[dict], img_idx_of, rng_idx, bands=BANDS) -> dict:
    """rows: {"img": image index, "u": u, "probe": 0/1, "lm": 0/1} on instances whose read skeleton equals gold's.
    Per band with >= 300 instances: a_probe - a_LM in points with its clustered CI; other bands are not read."""
    import numpy as np

    l1a = sys.modules["l1a"]
    out = {}
    for k in range(len(bands)):
        r = [x for x in rows if band_of(x["u"], bands) == k]
        if len(r) < MIN_BAND:
            out[k] = {"n": len(r), "read": False}
            continue
        one = np.ones(len(r))
        pt, lo, hi = l1a.boot_diff(np.array([x["probe"] for x in r], float), one,
                                   np.array([x["lm"] for x in r], float), one,
                                   np.array([img_idx_of(x) for x in r]), rng_idx)
        out[k] = {"n": len(r), "read": True, "diff_pts": 100 * pt, "lo_pts": 100 * lo, "hi_pts": 100 * hi}
    read = [b for b in out.values() if b["read"]]
    last = out[len(bands) - 1]
    out["K1"] = bool(read) and all(b["diff_pts"] < 2 for b in read)
    out["holds"] = (any(b["diff_pts"] >= 5 and b["lo_pts"] > 0 for b in read) and last["read"]
                    and last["diff_pts"] < 2)
    out["assessable"] = bool(read)
    return out


def m2_holds(a_probe: float, a_prior: float, selectivity: float) -> bool:
    """a_probe beats the skeleton prior by >= 10 points and selectivity >= 10 (all in points)."""
    return a_probe - a_prior >= 10 and selectivity >= 10


# ------------------------------------------------------------------------------------------------ C20
def tf4_label(fix_lt: int, n_lt: int, fix_ge: int, n_ge: int) -> str:
    """V1's fix rate among I8 diac errors with vertical factor < 1 (lt) against >= 1 (ge). A label, not a kill:
    rate_ge >= 0.8 x rate_lt contradicts A (B may still hold)."""
    if not n_lt or not n_ge:
        return "NOT_COMPUTABLE"
    return "A_CONTRADICTED" if 5 * fix_ge * n_lt >= 4 * fix_lt * n_ge else "A_NOT_CONTRADICTED"


TF5_RANGE = {Q7: (0.13, 0.48), Q3: (0.13, 0.50)}  # I8's range comes from its F0' (CC-551): tf5_range


def tf5_range(ceiling_pts: float) -> tuple[float, float]:
    """T-F5: ceiling on downscaled images x pi x phi, pi 0.3-0.7, phi 0.5-0.8 (section 5)."""
    return round(ceiling_pts * 0.3 * 0.5, 2), round(ceiling_pts * 0.7 * 0.8, 2)


def tf5_label(b: str, delta_pts: float, net: int, n: int, rng: tuple | None = None) -> str:
    lo, hi = rng or TF5_RANGE.get(b, (None, None))
    if b in (Q7, Q3) and 100 * net >= n:
        return "B_CARRIES_GAIN"
    if lo is None:
        return "NO_PREDICTION"
    return "BELOW" if delta_pts < lo else "INSIDE" if delta_pts <= hi else "ABOVE"


def tf7_label(broken_v4: int, broken_v1: int) -> str:
    return "CONTRADICTED" if broken_v4 < broken_v1 else "HOLDS"


def downscaled_ceiling(c0: dict, elig: set, down: set, n: int) -> float:
    """S0d's downscaled-only ceiling: eligible diac errors on downscaled items, in EM points of n."""
    return 100 * sum(c0[q] == "diac" and q in elig and q in down for q in c0) / n


DOSE_BINS = (0, 14, 28, 56, 84)  # h' bins of TONE-FIX's draft, descriptive only


def dose_rows(items: list[tuple[float, str, bool]]) -> dict:
    """items: (h' in resized px, F0 class, V1 fixed). Per bin: n, diac rate among base-right, V1 fix rate."""
    out = {}
    for k, lo in enumerate(DOSE_BINS):
        hi = DOSE_BINS[k + 1] if k + 1 < len(DOSE_BINS) else None
        r = [x for x in items if x[0] >= lo and (hi is None or x[0] < hi)]
        br = [x for x in r if x[1] != "base"]
        dia = [x for x in r if x[1] == "diac"]
        out[f"{lo}-{hi or 'inf'}"] = {"n": len(r), "diac_rate_base_right": sum(x[1] == "diac" for x in br) / len(br)
                                      if br else None, "fix_rate": sum(x[2] for x in dia) / len(dia) if dia else None}
    return out
