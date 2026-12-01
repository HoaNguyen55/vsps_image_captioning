"""Stimulus primitives for PREREG_TONE_LADDER_v4.md section 3 (rendered text only).
PHASES = [0, 14, 21, 28] at h in {8, 10, 12, 14}; fonts are read only from stimuli/fonts/ (copied with their licences); the renderer refuses
to run when FREETYPE_PROPERTIES is set (it changes the rasteriser's hinting). families_vi() is kept as the record of
the family rule but is never called by the registered pipeline: the families are read from the frozen
families_vi.tsv, and main() refuses unless --rebuild-families-from-captions and a ledger id are both given.
The registered set is enumerated by make_set.py.

Rules implemented here (the registration cites this file by sha256):
- Vietnamese tone families: toneless form b (tone removed, vowel-quality marks and d-stroke kept) from the
  KTVIC and UIT-OpenViIC TRAIN captions (text only); final not in {p, t, c, ch} so all six tones are legal; the
  tone-bearing vowel is unambiguous (exactly one vowel letter, or exactly one vowel with a quality mark), and is
  not i or y; at least 2 of the 6 variants attested; 72 families drawn with seed 20261130, stratified 36 plain
  (a, e, o, u), 24 stacked (a-circumflex, a-breve, e-circumflex, o-circumflex), 12 horn (o-horn, u-horn).
- French e-families: from a fixed list (FR_WORDS below, written before any model output) of 48 common words with
  exactly one accented e; the family is the five forms e / e-acute / e-grave / e-circumflex / e-diaeresis at that
  slot, the rest of the word unchanged (so one form is attested and four are mostly nonce).
- Canvas: Qwen2.5-VL 532 x 532 (19 x 28, no resize by smart_resize), InternVL3 448 x 448 (one tile). White
  background, black text, one word centred horizontally with its left edge on a 28-px cell boundary + 14 px.
- Size: x-height h in px, realised by searching the font size; phase: the x-height top line at y = 28 n + phase.
- MARK BOX of the tone-bearing vowel: its advance box widened by 0.15 h, from 0.9 h above the x-height line
  down to the x-height line + 1 px, and from the baseline - 1 px to 0.45 h below it.
- Audit of the NATURAL renders: a precomposed render that differs from the unmarked render outside the mark box
  is counted (by font, size, tone, stratum). In Noto Sans and Noto Serif the precomposed glyph re-positions or
  re-hints the vowel body (stacked marks) or the horn (hoi on o-horn, u-horn): a tone-correlated artefact outside
  the mark, which a probe could read.
- Therefore every registered stimulus is a COMPOSITE: the unmarked render outside the mark box and the natural
  precomposed render inside it. Outside the box the six variants are then pixel-identical by construction (checked
  again here); inside it each carries the font's own mark. The composite-natural difference is reported.
"""
import json
import random
import re
import sys
import unicodedata as ud
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import os

if os.environ.get("FREETYPE_PROPERTIES"):
    raise SystemExit("refused: FREETYPE_PROPERTIES is set (it changes the FreeType interpreter and the renders)")
FONT_DIR = Path(__file__).resolve().parent / "fonts"
FONTS = {"NotoSans": str(FONT_DIR / "NotoSans-Regular.ttf"),
         "NotoSerif": str(FONT_DIR / "NotoSerif-Regular.ttf"),
         "DejaVuSans": str(FONT_DIR / "DejaVuSans.ttf")}
FONT_SHA256 = {"NotoSans": "89c3c497f618fdaa0b2d", "NotoSerif": "9d7583b7dc9e812afd32",
               "DejaVuSans": "ae7b7855e115a5966d8b"}     # prefixes; full shas in the MANIFEST header
CAPS = [Path.home() / "vsps_work/y1_ncs/datasets/ktvic/train_data.json",
        Path.home() / "vsps_work/y1_ncs/datasets/openviic/uit-openviic-annotation-train.json"]
TONES = ["", "̀", "́", "̉", "̃", "̣"]        # ngang huyen sac hoi nga nang
TONE_NAMES = ["ngang", "huyen", "sac", "hoi", "nga", "nang"]
VOWELS = set("aăâeêioôơuưy")
QUAL = set("ăâêôơư")
SIZES = [6, 8, 10, 12, 14, 18, 24]
PHASES = [0, 14, 21, 28]  # 0 and 28: mark in its own token row; 14: grouped with the body; 21: shares a patch row (3.3)
BIND_SIZES = [8, 10, 12, 14]
phases_of = lambda h: PHASES if h in BIND_SIZES else [0]
SEED = 20261130
FR_WORDS = ["fête", "tête", "bête", "rêve", "grève", "père", "mère", "frère", "zèle", "modèle", "fidèle", "après",
            "très", "près", "dès", "café", "thé", "blé", "clé", "forêt", "prêt", "prête", "même", "crème",
            "problème", "système", "thème", "scène", "pièce", "nièce", "fièvre", "lèvre", "chèvre", "pêche",
            "fenêtre", "arrêt", "idée", "musée", "lycée", "réel", "génial", "élan", "étude", "état", "étage",
            "énorme", "succès", "poème"]


def strip_tone(s):
    d = ud.normalize("NFD", s)
    return ud.normalize("NFC", "".join(ch for ch in d if ch not in TONES[1:]))


def tone_of(s):
    d = ud.normalize("NFD", s)
    t = [i for i, x in enumerate(TONES[1:], 1) if x in d]
    return t[0] if len(t) == 1 else (0 if not t else None)


def bearer(b):
    """Index of the tone-bearing vowel in toneless b, or None if ambiguous / excluded."""
    v = [i for i, ch in enumerate(b) if ch in VOWELS]
    q = [i for i in v if b[i] in QUAL]
    if b.startswith(("qu", "gi")) and len(v) > 1:
        return None
    if len(v) == 1:
        i = v[0]
    elif len(q) == 1:
        i = q[0]
    else:
        return None
    return None if b[i] in "iy" else i


def variant(b, i, t):
    return ud.normalize("NFC", b[:i] + ud.normalize("NFC", b[i] + TONES[t]) + b[i + 1:])


def families_vi():
    vocab = {}
    for p in CAPS:
        d = json.load(open(p))
        caps = [a["caption"] for a in d["annotations"]] if "annotations" in d else \
            [x for v in d.values() for x in v["captions"]]
        for c in caps:
            for w in re.findall(r"[^\W\d_]+", ud.normalize("NFC", c.lower())):
                vocab[w] = vocab.get(w, 0) + 1
    fams = {}
    for w, n in vocab.items():
        t = tone_of(w)
        if t is None:
            continue
        b = strip_tone(w)
        if re.search(r"(p|t|c|ch)$", b) or not re.fullmatch(r"[a-zđăâêôơư]+", b):
            continue
        i = bearer(b)
        if i is None:
            continue
        fams.setdefault((b, i), {})[t] = fams.setdefault((b, i), {}).get(t, 0) + n
    rows = []
    for (b, i), cnt in fams.items():
        if len(cnt) < 2:
            continue
        # the attested forms must carry the tone on the bearer we chose
        if any(strip_tone(variant(b, i, t)) != b for t in range(6)):
            continue
        stratum = "stacked" if b[i] in "ăâêô" else "horn" if b[i] in "ơư" else "plain"
        rows.append(dict(b=b, bearer=i, stratum=stratum, attested=sum(1 for t in range(6) if cnt.get(t)),
                         counts=[cnt.get(t, 0) for t in range(6)], variants=[variant(b, i, t) for t in range(6)]))
    rng = random.Random(SEED)
    pick = []
    for st, n in (("plain", 36), ("stacked", 24), ("horn", 12)):
        pool = sorted((r for r in rows if r["stratum"] == st), key=lambda r: r["b"])
        pick += rng.sample(pool, min(n, len(pool)))
    for j, r in enumerate(sorted(pick, key=lambda r: r["b"])):
        r["fold"] = j % 2
    return sorted(pick, key=lambda r: r["b"]), len(rows), sum(vocab.values())


E_FORMS = ["e", "é", "è", "ê", "ë"]


def families_fr():
    """Each listed word carries exactly one accented e; the family is the five e-forms at that slot."""
    out = []
    for w in FR_WORDS:
        slots = [i for i, ch in enumerate(w) if ch in "éèêë"]
        assert len(slots) == 1, w
        i = slots[0]
        out.append(dict(b=w[:i] + "e" + w[i + 1:], slot=i, attested=E_FORMS.index(w[i]),
                        variants=[w[:i] + e + w[i + 1:] for e in E_FORMS]))
    return out


def font_for_xheight(path, h, ref="x"):
    """Font size whose body height of `ref` ("x": x-height; "X": cap height for the capitals arm) is closest to h."""
    best = None
    for fs in range(4, 200):
        f = ImageFont.truetype(path, fs, layout_engine=ImageFont.Layout.BASIC)
        bb = f.getbbox(ref, anchor="ls")
        xh = -bb[1]
        if best is None or abs(xh - h) < abs(best[1] - h):
            best = (f, xh)
        if xh > h + 2:
            break
    return best


def render(word, font, xh, phase, canvas):
    img = Image.new("L", (canvas, canvas), 255)
    dr = ImageDraw.Draw(img)
    w = font.getlength(word)
    x0 = (int((canvas - w) / 2) // 28) * 28 + 14
    y_top = (canvas // 2 // 28) * 28 + phase
    dr.text((x0, y_top + xh), word, font=font, fill=0, anchor="ls")
    return np.asarray(img), x0, y_top


def composite(variants, t, i, font, xh, phase, canvas):
    """Registered stimulus: unmarked render outside the mark box, precomposed render of variant t inside it."""
    base, x0, yt = render(variants[0], font, xh, phase, canvas)
    if t == 0:
        return base
    nat, _, _ = render(variants[t], font, xh, phase, canvas)
    xl, xr, a0, a1, b0, b1 = mark_box(variants[0], i, font, x0, yt, xh)
    box = np.zeros_like(base, bool)
    box[a0:a1, xl:xr] = True
    box[b0:b1, xl:xr] = True
    return np.where(box, nat, base)


def mark_box(word, i, font, x0, y_top, xh):
    x_l = x0 + font.getlength(word[:i])
    x_r = x0 + font.getlength(word[:i + 1])
    pad = max(1, int(0.15 * xh))
    return (int(x_l) - pad, int(np.ceil(x_r)) + pad, y_top - int(np.ceil(0.9 * xh)) - 1, y_top + 1,
            y_top + xh - 1, y_top + xh + int(np.ceil(0.45 * xh)) + 1)


def audit(fams, key_i, canvas, out, tag, sizes=None, phases=None, ref="x"):
    res = {"canvas": canvas, "cells": 0, "fail": 0, "fail_by_font": {}, "fail_by_size": {}, "fail_by_tone": {},
           "fail_by_stratum": {}, "natural_minus_composite_outside_px": [], "composite_fail": 0, "ink": {}}
    for fname, fpath in FONTS.items():
        for h in (sizes or SIZES):
            font, xh = font_for_xheight(fpath, h, ref)
            for ph in (phases or phases_of(h)):
                for r in fams:
                    vs = r["variants"]
                    base, x0, yt = render(vs[0], font, xh, ph, canvas)
                    xl, xr, a0, a1, b0, b1 = mark_box(vs[0], r[key_i], font, x0, yt, xh)
                    inbox = np.zeros_like(base, bool)
                    inbox[a0:a1, xl:xr] = True
                    inbox[b0:b1, xl:xr] = True
                    bad = False
                    for t, v in enumerate(vs[1:], 1):
                        im, _, _ = render(v, font, xh, ph, canvas)
                        diff = im != base
                        out_px = int((diff & ~inbox).sum())
                        if out_px:
                            bad = True
                            res["natural_minus_composite_outside_px"].append(out_px)
                            res["fail_by_tone"][TONE_NAMES[t] if key_i == "bearer" else E_FORMS[t]] = \
                                res["fail_by_tone"].get(TONE_NAMES[t] if key_i == "bearer" else E_FORMS[t], 0) + 1
                            st = r.get("stratum", "fr")
                            res["fail_by_stratum"][st] = res["fail_by_stratum"].get(st, 0) + 1
                        cp = composite(vs, t, r[key_i], font, xh, ph, canvas)
                        if ((cp != base) & ~inbox).any():
                            res["composite_fail"] += 1
                        if ph == 0:
                            res["ink"].setdefault(f"{fname}|{h}|{t}", []).append(
                                float((255 - im.astype(int))[inbox].sum() - (255 - base.astype(int))[inbox].sum()))
                    res["cells"] += 1
                    if bad:
                        res["fail"] += 1
                        res["fail_by_font"][fname] = res["fail_by_font"].get(fname, 0) + 1
                        res["fail_by_size"][str(h)] = res["fail_by_size"].get(str(h), 0) + 1
    res["ink"] = {k: float(np.median(v)) for k, v in res["ink"].items()}
    v = res.pop("natural_minus_composite_outside_px")
    res["outside_px_when_natural_fails"] = {"n": len(v), "median": float(np.median(v)) if v else 0,
                                            "max": int(max(v)) if v else 0}
    return res


def main(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    vi, n_pool, n_tok = families_vi()
    fr = families_fr()
    with open(out / "families_vi.tsv", "w") as f:
        f.write("b\tbearer\tstratum\tfold\tattested\tcounts(ngang,huyen,sac,hoi,nga,nang)\tvariants\n")
        for r in vi:
            f.write(f"{r['b']}\t{r['bearer']}\t{r['stratum']}\t{r['fold']}\t{r['attested']}\t"
                    f"{','.join(map(str, r['counts']))}\t{' '.join(r['variants'])}\n")
    with open(out / "families_fr.tsv", "w") as f:
        f.write("b\tslot\tattested_form\tvariants\n")
        for r in fr:
            f.write(f"{r['b']}\t{r['slot']}\t{r['attested']}\t{' '.join(r['variants'])}\n")
    rep = {"vi_pool": n_pool, "vi_caption_tokens": n_tok, "vi_families": len(vi),
           "vi_strata": {s: sum(r["stratum"] == s for r in vi) for s in ("plain", "stacked", "horn")},
           "fr_families": len(fr)}
    rep["audit_vi_532"] = audit(vi, "bearer", 532, out, "vi")
    rep["audit_fr_532"] = audit(fr, "slot", 532, out, "fr")
    rep["audit_vi_448"] = audit(vi, "bearer", 448, out, "vi")
    caps_f = [dict(r, variants=[v.upper() for v in r["variants"]]) for r in vi]
    rep["audit_vi_caps_532"] = audit(caps_f, "bearer", 532, out, "caps", sizes=[8, 12, 18, 24], phases=[0], ref="X")
    for name, canvas, fam, ki in (("vi", 532, vi[0], "bearer"), ("vi", 448, vi[1], "bearer"),
                                  ("fr", 532, fr[0], "slot")):
        for h in (8, 14, 32):
            font, xh = font_for_xheight(FONTS["NotoSans"], h)
            strip = np.concatenate([composite(fam["variants"], t, fam[ki], font, xh, 0, canvas)
                                    [canvas // 2 - 60: canvas // 2 + 60] for t in range(len(fam["variants"]))], 0)
            Image.fromarray(strip).save(out / f"sample_{name}_{canvas}_{fam['b']}_h{h}.png")
    caps = [v.upper() for v in vi[2]["variants"]]
    font, xh = font_for_xheight(FONTS["NotoSans"], 14, "X")
    Image.fromarray(np.concatenate([composite(caps, t, vi[2]["bearer"], font, xh, 0, 532)[206:326]
                                    for t in range(6)], 0)).save(
        out / f"sample_vi_caps_{vi[2]['b']}_h14.png")
    (out / "audit.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1))
    a = rep["audit_vi_532"]
    print(json.dumps({k: v for k, v in rep.items() if not k.startswith("audit")}, ensure_ascii=False))
    for k in ("audit_vi_532", "audit_fr_532", "audit_vi_448", "audit_vi_caps_532"):
        a = rep[k]
        print(f"{k}: NATURAL renders: {a['fail']} of {a['cells']} family-font-size-phase cells differ outside the mark "
              f"box; by font {a['fail_by_font']}; by size {a['fail_by_size']}; by tone {a['fail_by_tone']}; by "
              f"stratum {a['fail_by_stratum']}; outside pixels {a['outside_px_when_natural_fails']}. COMPOSITES "
              f"differing outside the box: {a['composite_fail']}")
    for f in FONTS:
        ink = [rep["audit_vi_532"]["ink"].get(f"{f}|14|{t}") for t in range(1, 6)]
        print(f"ink inside the box at h=14, {f}, tones huyen..nang (sum of darkness): {ink}")


if __name__ == "__main__":
    if "--rebuild-families-from-captions" not in sys.argv or "--ledger" not in sys.argv:
        raise SystemExit("refused: the registered families are frozen in families_vi.tsv; stimuli are made by "
                         "make_set.py. Rebuilding from captions needs --rebuild-families-from-captions --ledger <id>.")
    main(sys.argv[1])
