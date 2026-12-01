"""Enumerate, render, hash and audit every registered stimulus of PREREG_TONE_LADDER_v4.md (section 3); CPU, no model.

Run (from this folder, the renderer venv):
    python -I -B make_set.py <out_dir> --list-parts
    python -I -B make_set.py <out_dir> --part <name> [--write-images]    (one part; resumable, each part < 10 min)
    python -I -B make_set.py <out_dir> --merge                           (MANIFEST.tsv, AUDIT.json, lists/)
Reads only families_vi.tsv (frozen, sha256 dfd530ec...), the fonts in fonts/ and the hunspell en_US word list; opens
no caption or image file. Refuses when FREETYPE_PROPERTIES is set (render_ladder). One MANIFEST row per image:
id, arm, family, tone, font, h, phase, canvas, dose, context, font size, body px, the footprint-window anchor token
(win_r0, win_c0) and extent (win_nr, win_nc), the mark-box centre offset inside its token column (box_cx_off, px),
seam flag, s_sep (token rows), s_psep (patch rows), s_self, and the sha256 of the raw uint8 array.
"""
import hashlib
import json
import os
import random
import subprocess
import sys
import unicodedata as ud
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, features

sys.path.insert(0, str(Path(__file__).resolve().parent))
import render_ladder as RL  # noqa: E402  (refuses FREETYPE_PROPERTIES at import)

HERE = Path(__file__).resolve().parent
SIZES, PHASES_OF = RL.SIZES, RL.phases_of
FONTS = RL.FONTS
G = 28                                                  # token cell of all three backbones (px)
CANVAS = {"Q7": 532, "I8": 448, "ID3": 364}
MDOSE_SIZES, MDOSE_C = [14, 18, 24], ["0.5", "0.25", "0.12"]
ID3_SIZES, ID3_MDOSE = [10, 14, 24], ["0.25", "0.12"]   # ID3 mark-ink dose at h = 14
CAPS_SIZES = [8, 12, 18, 24]
CTX_SIZES = [14, 24]
CONTEXTS = ["cái", "con", "người", "nhà", "bánh", "cơm", "xe", "cây", "nước", "đường", "cửa", "hàng", "quán",
            "trường", "chợ", "phố", "sông", "núi", "ăn", "đi", "làm", "học", "mua", "bán"]
EN_DIC = Path("/usr/share/hunspell/en_US.dic")
SEED_EN, SEED_CTX = 20261202, 20261203


def sha(a):
    return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()


def fsha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def load_vi():
    rows = []
    for line in open(HERE / "families_vi.tsv", encoding="utf-8").read().splitlines()[1:]:
        b, bearer, stratum, fold, att, counts, variants = line.split("\t")
        rows.append(dict(b=b, bearer=int(bearer), stratum=stratum, fold=int(fold), variants=variants.split(" ")))
    return rows


SMOKE_ONSETS = ["b", "d", "h", "l", "m", "n", "s", "t", "v", "x", "đ"]
SMOKE_NUCLEI = {"plain": "aeiouy", "stacked": "ăâêô", "horn": "ơư"}
SMOKE_CODAS = ["", "m", "n", "ng"]


def smoke_families(frozen):
    """v5 SMOKE-ARM families (section 3.3), synthetic and legal by rule, never read as a result: onset (no spelling
    alternation) + one nucleus vowel + coda in {none, m, n, ng} (no stop coda, so all six tones are legal; ă and â need
    a coda); that pass the bearer rule of 3.1; excluding the frozen 72; per stratum the first 8 in Unicode order (24 families, folds alternate)."""
    out = []
    for st, nuclei in SMOKE_NUCLEI.items():
        forms = sorted({o + v + c for o in SMOKE_ONSETS for v in nuclei for c in SMOKE_CODAS
                        if not (v in "ăâ" and c == "") and o + v + c not in frozen})
        ok = [b for b in forms if RL.bearer(b) is not None and b[RL.bearer(b)] in nuclei]   # the 3.1 bearer rule
        for b in ok[:8]:
            i = RL.bearer(b)
            out.append(dict(b=b, bearer=i, stratum=st, fold=len(out) % 2, variants=[RL.variant(b, i, t) for t in range(6)]))
    assert len(out) == 24 and len({r["b"] for r in out}) == 24
    return out


def en_words():
    pool = sorted({ln.split("/")[0] for ln in EN_DIC.read_text(encoding="utf-8", errors="ignore").splitlines()[1:]
                   if ln.split("/")[0].isascii() and ln.split("/")[0].isalpha() and ln.split("/")[0].islower()
                   and 4 <= len(ln.split("/")[0]) <= 7})
    return sorted(random.Random(SEED_EN).sample(pool, 48))


def boxmask(shape, bx):
    xl, xr, a0, a1, b0, b1 = bx
    m = np.zeros(shape, bool)
    m[max(a0, 0):a1, max(xl, 0):xr] = True
    m[b0:b1, max(xl, 0):xr] = True
    return m


def dilate(m, r):
    out = m.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            out |= np.roll(np.roll(m, dy, 0), dx, 1)
    return out


def window(mask):
    """Footprint-window anchor and extent (token units) of a boolean region: rows and columns of the 28-px tokens it
    touches. The registered window per cell is r_max x c_max anchored at (win_r0, win_c0) (section 1.3(d))."""
    ys, xs = np.nonzero(mask)
    r0, c0 = int(ys.min() // G), int(xs.min() // G)
    return r0, c0, int(ys.max() // G) - r0 + 1, int(xs.max() // G) - c0 + 1


def seps(img, base, bx, y_top, xh):
    """s_sep / s_psep: share of mark-difference pixels in a token (28) / patch (14) row that holds no body pixel of the
    tone-bearing vowel; s_self: share outside the modal token row of the difference (section 3.3)."""
    d = img != base
    if not d.any():
        return 0.0, 0.0, 0.0
    xl, xr = bx[0], bx[1]
    body = np.zeros_like(d)
    body[y_top:y_top + xh, max(xl, 0):xr] = base[y_top:y_top + xh, max(xl, 0):xr] < 128
    ys = np.nonzero(d)[0]
    by = np.nonzero(body.any(1))[0]
    out = []
    for g in (G, 14):
        rows = set((by // g).tolist())
        out.append(float(np.mean([y // g not in rows for y in ys])))
    rr = ys // G
    vals, cnt = np.unique(rr, return_counts=True)
    out.append(float(np.mean(rr != vals[cnt.argmax()])))
    return tuple(out)


def mdose(img, base, c):
    """V-04 mark-ink dose: pixel = base + c (composite - base); identical to base wherever the composite is."""
    return np.clip(np.rint(base.astype(float) + float(c) * (img.astype(float) - base.astype(float))), 0, 255
                   ).astype(np.uint8)


def render_ctx(context, word, font, xh, canvas, x_end):
    """Two-syllable image: the target at the fixed position of render() at phase 0; the context word ends at x_end,
    which is at least 28 px left of the target and left of every token of the target's footprint window (V-13)."""
    img = Image.new("L", (canvas, canvas), 255)
    dr = ImageDraw.Draw(img)
    w = font.getlength(word)
    x0 = (int((canvas - w) / 2) // G) * G + 14
    y_top = (canvas // 2 // G) * G
    if context:
        dr.text((x_end, y_top + xh), context, font=font, fill=0, anchor="rs")
    dr.text((x0, y_top + xh), word, font=font, fill=0, anchor="ls")
    return np.asarray(img), x0, y_top


class Part:
    def __init__(self, name, out, write_images):
        self.name, self.out, self.wi = name, out, write_images
        self.rows, self.audit = [], {"dmin": {}, "dmin_zero": 0, "n_sextets": 0, "outside_region_px": 0,
                                     "win": {}, "seam": {}, "clip_px": {}, "ctx_ink_in_window": 0, "ink": {}}
        self.fc = {}

    def font(self, fn, h, ref="x"):
        if (fn, h, ref) not in self.fc:
            self.fc[(fn, h, ref)] = RL.font_for_xheight(FONTS[fn], h, ref)
        return self.fc[(fn, h, ref)]

    def add(self, arm, fam, t, fn, h, ph, canvas, c, ctx, arr, fsize, xh, win, cxo, seam, sp):
        iid = f"{arm}|{fam}|{t}|{fn}|{h}|{ph}|{canvas}|{c}|{ctx}"
        self.rows.append("\t".join(map(str, [iid, arm, fam, t, fn, h, ph, canvas, c, ctx, fsize, xh, *win, cxo, seam,
                                              f"{sp[0]:.3f}", f"{sp[1]:.3f}", f"{sp[2]:.3f}", sha(arr)])))
        if self.wi:
            (self.out / "img").mkdir(exist_ok=True)
            Image.fromarray(arr).save(self.out / "img" / (hashlib.sha256(iid.encode()).hexdigest()[:24] + ".png"))

    def sextet(self, arm, r, key, fn, h, ph, canvas, c="1.0", ref="x", ctx=""):
        f, xh = self.font(fn, h, ref)
        vs = r["variants"] if ref == "x" else [v.upper() for v in r["variants"]]
        i = r[key]
        if ctx:
            base0, x0, yt = render_ctx("", vs[0], f, xh, canvas, 0)
            bx = RL.mark_box(vs[0], i, f, x0, yt, xh)
            win0 = window(boxmask(base0.shape, bx))
            x_end = min(x0 - G, win0[1] * G) - 1
            base, _, _ = render_ctx(ctx, vs[0], f, xh, canvas, x_end)
            ctx_only, _, _ = render_ctx(ctx, "", f, xh, canvas, x_end)
            wm = np.zeros(base.shape, bool)
            wm[win0[0] * G:(win0[0] + win0[2]) * G, win0[1] * G:(win0[1] + win0[3]) * G] = True
            self.audit["ctx_ink_in_window"] += int(((ctx_only < 255) & wm).sum())
        else:
            base, x0, yt = RL.render(vs[0], f, xh, ph, canvas)
            bx = RL.mark_box(vs[0], i, f, x0, yt, xh)
        bm = boxmask(base.shape, bx)
        ring = dilate(bm, 1) & ~bm
        region = bm
        win = window(region)
        cxo = round(((bx[0] + bx[1]) / 2) % G, 1)
        imgs = []
        for t in range(len(vs)):
            if t == 0:
                nat = a = base
            else:
                nat = (render_ctx(ctx, vs[t], f, xh, canvas, x_end)[0] if ctx else RL.render(vs[t], f, xh, ph, canvas)[0])
                a = np.where(bm, nat, base)
            seam = int(t > 0 and bool((nat[ring] != base[ring]).any()))
            sp = seps(a, base, bx, yt, xh)
            if c != "1.0" and "MDOSE" in arm:
                a = mdose(a, base, c)
            imgs.append(a)
            self.audit["seam"][f"{arm}|{fn}|{h}|{t}"] = self.audit["seam"].get(f"{arm}|{fn}|{h}|{t}", 0) + seam
            self.add(arm, r["b"], t, fn, h, ph, canvas, c, ctx, a, f.size, xh, win, cxo, seam, sp)
        flat = [x.astype(int) for x in imgs]
        dmin = min(int((flat[p] != flat[q]).sum()) for p in range(len(flat)) for q in range(p + 1, len(flat)))
        self.audit["outside_region_px"] += sum(int(((flat[p] != flat[0]) & ~region).sum()) for p in range(1, len(flat)))
        key_ = f"{arm}|{canvas}|{h}|{ph}"
        self.audit["n_sextets"] += 1
        self.audit["dmin"].setdefault(key_, []).append(dmin)
        self.audit["dmin_zero"] += int(dmin == 0)
        w = self.audit["win"].setdefault(key_, [0, 0])
        self.audit["win"][key_] = [max(w[0], win[2]), max(w[1], win[3])]
        if arm in ("VI", "FR") and ph == 0 and canvas == 532:
            for t in range(1, len(vs)):
                ink = float((255 - imgs[t].astype(int))[bm].sum() - (255 - base.astype(int))[bm].sum())
                self.audit["ink"].setdefault(f"{arm}|{r['b']}|{fn}|{h}|{t}", ink)

    def clip(self, arm, r, key, fn, h, ph, canvas, ref="x"):
        """Natural-render ink (> 32 levels darker than the unmarked render) above the x-height line or below the
        baseline but outside the mark box: ink the composite would clip. Must be 0 in every arm and canvas (C01)."""
        f, xh = self.font(fn, h, ref)
        vs = r["variants"] if ref == "x" else [v.upper() for v in r["variants"]]
        base, x0, yt = RL.render(vs[0], f, xh, ph, canvas)
        bm = boxmask(base.shape, RL.mark_box(vs[0], r[key], f, x0, yt, xh))
        band = np.zeros_like(bm)
        band[:yt + 1] = True
        band[yt + xh - 1:] = True
        n = 0
        for v in vs[1:]:
            nat, _, _ = RL.render(v, f, xh, ph, canvas)
            n += int(((base.astype(int) - nat.astype(int) > 32) & band & ~bm).sum())
        k = f"{arm}|{canvas}"
        self.audit["clip_px"][k] = self.audit["clip_px"].get(k, 0) + n

    def save(self):
        (self.out / "parts").mkdir(parents=True, exist_ok=True)
        tmp = self.out / "parts" / (self.name + ".tsv.tmp")
        tmp.write_text("\n".join(self.rows) + ("\n" if self.rows else ""), encoding="utf-8")
        a = dict(self.audit)
        a["dmin"] = {k: [int(min(v)), float(np.median(v)), len(v)] for k, v in a["dmin"].items()}
        (self.out / "parts" / (self.name + ".audit.json")).write_text(json.dumps(a, ensure_ascii=False))
        os.replace(tmp, self.out / "parts" / (self.name + ".tsv"))


def plan():
    """Part name -> list of (method, args). The order of parts and of rows inside a part is fixed."""
    vi = load_vi()
    fr = RL.families_fr()
    sm = smoke_families({r["b"] for r in vi})
    ctx_rng = random.Random(SEED_CTX)
    ctx_pairs = {r["b"]: ctx_rng.sample(CONTEXTS, 2) for r in vi}
    P = {}
    for cn, cv in (("Q7", 532), ("I8", 448)):
        for fn in FONTS:
            P[f"VI_{cn}_{fn}"] = [("sextet", ("VI", r, "bearer", fn, h, ph, cv)) for r in vi for h in SIZES
                                  for ph in PHASES_OF(h)]
            P[f"MDOSE_{cn}_{fn}"] = [("sextet", ("VI-MDOSE", r, "bearer", fn, h, 0, cv, c)) for r in vi
                                     for h in MDOSE_SIZES for c in MDOSE_C]
        P[f"CAPS_CTX_{cn}"] = ([("sextet", ("VI-CAPS", r, "bearer", "NotoSans", h, 0, cv, "1.0", "X")) for r in vi
                                for h in CAPS_SIZES] +
                               [("sextet", ("VI-CTX", r, "bearer", "NotoSans", h, 0, cv, "1.0", "x", cx)) for r in vi
                                for h in CTX_SIZES for cx in ctx_pairs[r["b"]]])
        P[f"FR_{cn}"] = [("sextet", ("FR", r, "slot", fn, h, 0, cv)) for r in fr for fn in FONTS for h in SIZES]
        P[f"EN_{cn}"] = [("en", (w, fn, h, cv)) for w in en_words() for fn in FONTS for h in SIZES]
        # SMOKE-ARM v5 (section 3.3): 24 smoke families, so the real minimum of 24 families is reachable; VI at the
        # smallest size, all four phases at h = 8, and h = 24; every other arm at one cell; three French families;
        # three English words under their own arm label SMOKE-EN.
        P[f"SMOKE_{cn}"] = ([("sextet", ("SMOKE-VI", r, "bearer", fn, h, ph, cv)) for r in sm for fn in FONTS
                             for h, ph in ((SIZES[0], 0), (8, 0), (8, 14), (8, 21), (8, 28), (24, 0))] +
                            [("sextet", ("SMOKE-VI-MDOSE", r, "bearer", fn, MDOSE_SIZES[0], 0, cv, MDOSE_C[-1]))
                             for r in sm for fn in FONTS] +
                            [("sextet", ("SMOKE-VI-CAPS", r, "bearer", "NotoSans", CAPS_SIZES[0], 0, cv, "1.0", "X"))
                             for r in sm] +
                            [("sextet", ("SMOKE-VI-CTX", r, "bearer", "NotoSans", CTX_SIZES[0], 0, cv, "1.0", "x", cx))
                             for r in sm for cx in CONTEXTS[:2]] +
                            [("sextet", ("SMOKE-FR", r, "slot", fn, SIZES[0], 0, cv)) for r in fr[:3] for fn in FONTS])
        P[f"SMOKE_EN_{cn}"] = [("en", (w, fn, SIZES[0], cv)) for w in en_words()[:3] for fn in FONTS]
    P["ID3"] = ([("sextet", ("VI-ID3", r, "bearer", fn, h, 0, 364)) for r in vi for fn in FONTS for h in ID3_SIZES] +
                [("sextet", ("VI-ID3-MDOSE", r, "bearer", fn, 14, 0, 364, c)) for r in vi for fn in FONTS
                 for c in ID3_MDOSE])
    P["SMOKE_ID3"] = ([("sextet", ("SMOKE-VI-ID3", r, "bearer", fn, h, 0, 364)) for r in sm for fn in FONTS
                       for h in (ID3_SIZES[0], ID3_SIZES[-1])] +
                [("sextet", ("SMOKE-VI-ID3-MDOSE", r, "bearer", fn, 14, 0, 364, ID3_MDOSE[-1])) for r in sm
                 for fn in FONTS])
    for cv in (532, 448):
        P[f"CLIP_{cv}"] = [("clip", ("VI", r, "bearer", fn, h, ph, cv)) for r in vi for fn in FONTS
                           for h in SIZES for ph in PHASES_OF(h)]
    P["CLIP_OTHER"] = ([("clip", ("VI", r, "bearer", fn, h, 0, 364)) for r in vi for fn in FONTS for h in ID3_SIZES] +
                 [("clip", ("VI-CAPS", r, "bearer", "NotoSans", h, 0, cv, "X")) for cv in (532, 448) for r in vi
                  for h in CAPS_SIZES] +
                 [("clip", ("FR", r, "slot", fn, h, 0, cv)) for cv in (532, 448) for r in fr for fn in FONTS
                  for h in SIZES])
    lists = {"EN_WORDS": en_words(), "FR_WORDS": RL.FR_WORDS, "FR_FOLDS": [f"{w}\t{j % 2}" for j, w in
                                                                         enumerate(RL.FR_WORDS)],
             "CONTEXTS": CONTEXTS, "CTX_PAIRS": [f"{b}:{a},{c}" for b, (a, c) in ctx_pairs.items()],
             "SMOKE_FAMILIES": [f"{r['b']}\t{r['stratum']}\t{' '.join(r['variants'])}" for r in sm]}
    return P, lists


def run_part(out, name, write_images):
    P, _ = plan()
    part = Part(name, out, write_images)
    for meth, args in P[name]:
        if meth == "sextet":
            part.sextet(*args)
        elif meth == "clip":
            part.clip(*args)
        else:
            w, fn, h, cv = args
            f, xh = part.font(fn, h)
            a, _, _ = RL.render(w, f, xh, 0, cv)
            part.add("SMOKE-EN" if name.startswith("SMOKE_EN") else "EN", w, 0, fn, h, 0, cv, "1.0", "", a, f.size, xh, (-1, -1, 0, 0), -1, 0, (0, 0, 0))
    part.save()
    print(name, len(part.rows), "rows")


def pkg(name):
    try:
        return subprocess.run(["dpkg-query", "-W", "-f=${Version}", name], capture_output=True, text=True,
                              timeout=10).stdout.strip() or "unknown"
    except Exception:          # no dpkg on this machine: the version is recorded as unknown, the sha still binds
        return "unknown"


def freeze_sha():
    """sha256 of the renderer environment's pip freeze (recorded in the MANIFEST header)."""
    try:
        txt = subprocess.run([sys.executable, "-m", "pip", "freeze"], capture_output=True, text=True,
                             timeout=60).stdout
    except Exception:          # pip absent: recorded as unknown; the package versions above still bind
        return "unknown"
    return hashlib.sha256(txt.encode()).hexdigest()


def merge(out):
    P, lists = plan()
    (out / "lists").mkdir(parents=True, exist_ok=True)
    list_sha = {}
    for k, v in lists.items():
        txt = "\n".join(ud.normalize("NFC", x) for x in v) + "\n"
        (out / "lists" / f"{k}.txt").write_text(txt, encoding="utf-8")
        list_sha[k] = hashlib.sha256(txt.encode()).hexdigest()
    rows, A = [], {"dmin": {}, "dmin_zero": 0, "n_sextets": 0, "outside_region_px": 0, "win": {}, "seam": {},
                   "clip_px": {}, "ctx_ink_in_window": 0, "ink": {}}
    for name in P:
        t = (out / "parts" / (name + ".tsv")).read_text(encoding="utf-8")
        rows += [x for x in t.splitlines() if x]
        a = json.loads((out / "parts" / (name + ".audit.json")).read_text())
        for k in ("dmin_zero", "n_sextets", "outside_region_px", "ctx_ink_in_window"):
            A[k] += a[k]
        for k in ("dmin", "win", "seam", "clip_px", "ink"):
            for kk, vv in a[k].items():
                if k == "win" and kk in A["win"]:
                    A["win"][kk] = [max(A["win"][kk][0], vv[0]), max(A["win"][kk][1], vv[1])]
                elif k in ("seam", "clip_px") and kk in A[k]:
                    A[k][kk] += vv
                else:
                    A[k][kk] = vv
    import PIL
    libs = sorted(os.path.basename(x) for x in (Path(PIL.__file__).parent.parent / "pillow.libs").glob("*")
                  if "freetype" in x.name or "jpeg" in x.name)
    hdr = ("#pillow\t" + PIL.__version__ + "\tfreetype\t" + str(features.version("freetype2")) + "\tlibjpeg\t"
           + str(features.version("jpg")) + "\tbundled\t" + ",".join(libs) + "\tFREETYPE_PROPERTIES\tunset"
           + "\tfonts\t" + ",".join(f"{k}:{fsha(v)}" for k, v in FONTS.items())
           + "\tfont_packages\tfonts-noto-core " + pkg("fonts-noto-core") + ",fonts-dejavu-core " + pkg("fonts-dejavu-core")
           + "\thunspell_en_US\t" + fsha(EN_DIC) + " (hunspell-en-us " + pkg("hunspell-en-us") + ")"
           + "\tpython\t" + sys.version.split()[0] + "\tnumpy\t" + np.__version__
           + "\tpip_freeze_sha256\t" + freeze_sha())
    cols = ("id\tarm\tfamily\ttone\tfont\th\tphase\tcanvas\tdose\tcontext\tfont_size\tbody_px\twin_r0\twin_c0\twin_nr"
            "\twin_nc\tbox_cx_off\tseam\ts_sep\ts_psep\ts_self\tarray_sha256")
    (out / "MANIFEST.tsv").write_text(hdr + "\n" + cols + "\n" + "\n".join(rows) + "\n", encoding="utf-8")
    arms = {}
    for x in rows:
        a = x.split("\t")[1]
        arms[a] = arms.get(a, 0) + 1
    seam_by = {}
    for k, v in A["seam"].items():
        arm, fn, h, t = k.split("|")
        seam_by[f"{arm}|{fn}"] = seam_by.get(f"{arm}|{fn}", 0) + v
    s2 = {}
    for fam in ("che", "ghe", "hem", "kem", "ven", "xe"):
        for fn in FONTS:
            for h in SIZES:
                for t, e, tf in ((1, "è", 2), (2, "é", 1)):          # huyen ~ e-grave, sac ~ e-acute (E_FORMS order)
                    vi_ink = A["ink"].get(f"VI|{fam}|{fn}|{h}|{t}")
                    fr_ink = [v for k, v in A["ink"].items() if k.startswith("FR|") and k.endswith(f"|{fn}|{h}|{tf}")]
                    if vi_ink is not None and fr_ink:
                        s2.setdefault(f"{e}|{fn}|{h}", []).append(vi_ink / float(np.median(fr_ink)))
    summary = {"images": len(rows), "sextets": A["n_sextets"], "sextets_with_identical_pair": A["dmin_zero"],
               "min_dmin": min(v[0] for v in A["dmin"].values()),
               "pixels_differing_outside_the_do_m_region": A["outside_region_px"],
               "context_ink_in_target_window_px": A["ctx_ink_in_window"], "clip_px_by_arm_canvas": A["clip_px"],
               "seam_images_by_arm_font": seam_by, "arms": arms,
               "window_rmax_cmax_by_arm_canvas_h_phase": A["win"],
               "s2_exact_ink_ratio_vi_over_fr_median": {k: float(np.median(v)) for k, v in s2.items()},
               "list_sha256": list_sha, "dmin_by_arm_canvas_h_phase": A["dmin"]}
    (out / "AUDIT.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    keys = ("images", "sextets", "sextets_with_identical_pair", "min_dmin", "pixels_differing_outside_the_do_m_region",
            "context_ink_in_target_window_px", "clip_px_by_arm_canvas", "arms")
    print(json.dumps({k: summary[k] for k in keys}, ensure_ascii=False))
    assert summary["sextets_with_identical_pair"] == 0 and summary["pixels_differing_outside_the_do_m_region"] == 0
    assert summary["context_ink_in_target_window_px"] == 0 and all(v == 0 for v in A["clip_px"].values())
    print("audits that can fail: PASS")


if __name__ == "__main__":
    out = Path(sys.argv[1])
    if "--list-parts" in sys.argv:
        P, _ = plan()
        print("\n".join(f"{k}\t{len(v)}" for k, v in P.items()))
    elif "--part" in sys.argv:
        run_part(out, sys.argv[sys.argv.index("--part") + 1], "--write-images" in sys.argv)
    elif "--merge" in sys.argv:
        merge(out)
