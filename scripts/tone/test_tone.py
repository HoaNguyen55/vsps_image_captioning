"""Synthetic self-tests of the tone pilot code (no model, no real data, no network).

    TONE_STAGE=<staged folder with l1a/ l1b/ (pinned code)> VSPS_REPO=<repo with scripts/lb/decode_hf_vlm.py>
    HF_HUB_OFFLINE=1 python -I -B tone/test_tone.py        exit 0 iff every test passes

The staged folder supplies only the pinned l1a.py / l1b.py code (sha-checked); no staged data file is read. The
network is closed (socket connect raises) and the pinned model loader is replaced by a raising fake before any
test runs, so no test can reach the network or a real model."""
from __future__ import annotations

import hashlib
import json
import os
import random
import socket
import sys
import tempfile
import unicodedata
from pathlib import Path

sys.dont_write_bytecode = True
os.environ["HF_HUB_OFFLINE"] = "1"


def _no_net(*_a, **_k):
    raise RuntimeError("network is closed in the tone self-tests")


socket.socket.connect = _no_net  # installed before any tone or model module is imported
socket.create_connection = _no_net

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from tone import core, geom, mask, mp, plan  # noqa: E402

STAGE = Path(os.environ["TONE_STAGE"])
REPO = Path(os.environ["VSPS_REPO"])
L1A, L1B = core._load("l1a", STAGE / "l1a/l1a.py"), None
core.check_pins(STAGE, {k: v for k, v in core.PINS.items() if k.endswith(".py")})
L1B = core._load("l1b", STAGE / "l1b/l1b.py")
from tone import jobs, read  # noqa: E402

D = jobs.load_by_path("decode_hf_vlm", REPO / "scripts/lb/decode_hf_vlm.py", jobs.DECODER_SHA)


def _refuse_load(*_a, **_k):
    raise RuntimeError("a test tried to load a real model")


D.load = _refuse_load
TESTS: list = []
PASSED: list[str] = []


def test(fn):
    TESTS.append(fn)
    return fn


def check(name: str, cond) -> None:
    if not cond:
        raise AssertionError(name)
    PASSED.append(name)


def refused(name: str, fn) -> None:
    try:
        fn()
    except SystemExit:
        PASSED.append(name)
        return
    raise AssertionError(name + " (not refused)")


def rng(n_img, b=400, seed=0):
    return core.boot_matrix(n_img, b, seed)


# ------------------------------------------------------------------------------------------------ C01
@test
def t_c01():
    import numpy as np

    gold = {str(i): "bán" for i in range(200)}
    a = {q: ("bán" if int(q) < 100 else "bàn") for q in gold}
    x = {q: ("bán" if int(q) < 110 else "bàn") for q in gold}
    ids = list(gold)
    c0, cx = core.cls_of(L1A, gold, ids, a), core.cls_of(L1A, gold, ids, x)
    img = [int(q) // 2 for q in ids]
    s = core.arm_stats(L1A, c0, cx, {q: a[q] != x[q] for q in ids}, ids, img, rng(100))
    check("C01 known delta: 10 fixes of 200 = +5.0 points", s["net"] == 10 and abs(s["delta_pts"] - 5.0) < 1e-9
          and s["fixed"] == 10 and s["broken"] == 0 and s["changed"] == 10)
    one = np.ones(200)
    cst = L1A.boot_diff(one, one, np.zeros(200), one, np.array(img), rng(100))
    check("C01 a constant difference gives a zero-width interval", cst[1] == cst[2] == cst[0] == 1.0)
    num = np.array([1.0 if i % 2 == 0 else 0.0 for i in range(200)])
    m = rng(100, 50)
    pt, lo, hi = L1A.boot_ratio(num, one, np.array(img), m)
    by_img = np.bincount(np.array(img), num)
    manual = by_img[m].sum(1) / (2 * m.shape[1])
    check("C01 all questions of an image resample together (cluster sums)",
          abs(lo - np.percentile(manual, 2.5)) < 1e-12 and abs(hi - np.percentile(manual, 97.5)) < 1e-12)
    base = {"n": 4585, "net": 46, "lo_pts": 0.1, "broken": 10, "right0": 2000}
    check("C01 margin boundaries: net 46 of 4,585 (+1.003) passes, 45 fails", core.meets_margin(base)
          and not core.meets_margin({**base, "net": 45}))
    check("C01 margin: broken exactly 0.5% passes, 0.55% fails, CI lo = 0 fails",
          core.meets_margin({**base, "broken": 10}) and not core.meets_margin({**base, "broken": 11})
          and not core.meets_margin({**base, "lo_pts": 0.0}))
    check("C01 margin: exactly +1.0 point (46 of 4,600) passes", core.meets_margin({**base, "n": 4600}))
    check("C01 floor: 20% exactly passes, below fails", core.passes_floor(917, 4585) and not core.passes_floor(916, 4585))


# ------------------------------------------------------------------------------------------------ C02
@test
def t_c02():
    check("C02 digits are ineligible", not core.eligible(L1A, L1B, "12 345"))
    check("C02 a marked word is eligible", core.eligible(L1A, L1B, "bán"))
    check("C02 one syllable with variants is enough (digits beside it)", core.eligible(L1A, L1B, "số 12"))
    tones = {L1A.sig(v)[2] for v in L1B.variants("bat")}
    check("C02 a stop-final syllable gets only sac / nang", tones <= {"sac", "nang"} and tones)
    check("C02 d-stroke is never changed", all(v.startswith("đ") for v in L1B.variants("đi")) and L1B.variants("đi"))
    ls = core.legal_sets(L1A, L1B, "Bán 12 cơm")
    check("C02 legal sets per syllable with spans, digits empty", [x[2] for x in ls] == ["Bán", "12", "cơm"]
          and ls[1][3] == [] and ls[0][3])


# ------------------------------------------------------------------------------------------------ C03
@test
def t_c03():
    S = lambda a, t, d="sig": core.span_lock(L1A, a, t, d)
    check("C03 unique span inside a longer re-read", S("pho hoa", "Quán Phở Hòa mở cửa") == "phở hòa")
    check("C03 two distinct forms keep a", S("pho hoa", "phở hòa và phớ hoà") == "pho hoa")
    check("C03 missing span keeps a", S("pho hoa", "bún bò") == "pho hoa")
    check("C03 sig rule: hoà / hòa are one form; text rule: two forms",
          S("hoa", "hoà hòa") == "hoà" and S("hoa", "hoà hòa", "text") == "hoa")
    check("C03 d -> d-stroke is refused (skeleton differs)", S("di", "đi") == "di")
    refused("C03 an unregistered distinct rule is refused", lambda: S("a", "a", "nfd"))
    rnd = random.Random(0)
    pool = ["ba", "bà", "bá", "bả", "bã", "bạ", "phở", "pho", "hòa", "hoà", "hoa", "đi", "di", "xe", "12"]
    ok = True
    for _ in range(2000):
        a = " ".join(rnd.choice(pool) for _ in range(rnd.randint(1, 3)))
        t = " ".join(rnd.choice(pool) for _ in range(rnd.randint(0, 6)))
        ok &= core.skel(L1A, S(a, t, rnd.choice(core.DISTINCT))) == core.skel(L1A, a)
    check("C03 2,000 random draws keep K(final) = K(a)", ok)


# ------------------------------------------------------------------------------------------------ C04
@test
def t_c04():
    t = '```json\n[{"bbox_2d": [100, 50, 300, 90], "label": "x"}]\n```'
    check("C04 absolute resized coordinates map to original pixels",
          geom.loc_box(t, "abs_resized", "first", (1000, 2000), (500, 1000)) == (200.0, 100.0, 600.0, 180.0))
    check("C04 0-1000 normalised coordinates map to original pixels",
          geom.loc_box(t, "norm1000", "first", (1000, 2000), (500, 1000)) == (200.0, 50.0, 600.0, 90.0))
    check("C04 malformed output gives no box", geom.loc_box('{"bbox_2d": [1, 2, 3]}', "abs_resized", "first",
                                                            (10, 10), (10, 10)) is None)
    two = t + '{"bbox_2d": [1, 1, 5, 5]}'
    check("C04 two boxes: rule first takes the first, rule none gives no box",
          geom.loc_box(two, "abs_resized", "first", (1000, 2000), (500, 1000))[0] == 200.0
          and geom.loc_box(two, "abs_resized", "none", (1000, 2000), (500, 1000)) is None)
    check("C04 boxes are clipped and ordered; a zero-area box is no box",
          geom.loc_box('"bbox_2d": [900, 10, -5, 30]', "abs_resized", "first", (100, 100), (100, 1000))
          == (0.0, 10.0, 90.0, 30.0)
          and geom.loc_box('"bbox_2d": [5, 5, 5, 9]', "abs_resized", "first", (100, 100), (100, 100)) is None)
    refused("C04 an unregistered convention is refused", lambda: geom.loc_box(t, "rel", "first", (1, 1), (1, 1)))


# ------------------------------------------------------------------------------------------------ C05
@test
def t_c05():
    check("C05 padding 25% of height, 10% of width", geom.crop_rect((100, 100, 200, 140), (1000, 1000))
          == (90, 90, 210, 150))
    check("C05 a box at the image edges is clipped", geom.crop_rect((0, 0, 50, 20), (30, 45)) == (0, 0, 45, 25))
    check("C05 a degenerate box gives no crop", geom.crop_rect((10, 10, 10, 20), (100, 100)) is None)
    q = geom.resized_fn("qwen25vl_7b")
    for bh, ch, cw in ((8, 12, 40), (30, 45, 300), (5, 8, 120), (200, 300, 900)):
        hh, ww = geom.crop_scale(bh, (ch, cw), q)
        s = hh / ch
        ok = bh * q(hh, ww)[0] >= 56 * ch
        r = geom._size(q, hh - 1, max(1, round((hh - 1) * cw / ch))) if hh - 1 >= ch else None
        prev = r is not None and bh * r[0] >= 56 * ch
        check(f"C05 scale for box {bh} in crop {ch}x{cw}: 1 <= s <= 4, >= 56 px or s = 4, smallest",
              1 <= s <= 4 and (ok or hh == 4 * ch) and not prev)
    i8 = geom.resized_fn("internvl3_8b")
    check("C05 I8 (one 448 tile): s = 1 when the box is >= 56 px of the tile", geom.crop_scale(10, (15, 80), i8)
          == (15, 80))
    check("C05 a crop the processor refuses even at s = 4 is unusable (Qwen side below 28)",
          geom.crop_scale(2, (5, 5), q) is None and not geom.crop_usable((10, 10, 12, 12), (100, 100), q)
          and geom.crop_usable((100, 100, 200, 140), (1000, 1000), q))
    ident = lambda h, w: (h, w)
    check("C05 exact smallest s: box 14 in a 20 x 30 crop needs H' = 80 (56 px), s = 4",
          geom.crop_scale(14, (20, 30), ident) == (80, 120) and geom.crop_scale(14, (20, 30), lambda h, w: (2 * h, w))
          == (40, 60))
    big = lambda h, w: (h // 10, w // 10)
    check("C05 s capped at 4", geom.crop_scale(1, (10, 10), big) == (40, 40))


# ------------------------------------------------------------------------------------------------ C06
def fake_model(answer_of):
    """A fake processor/model pair that the pinned make_generate drives: the 'prompt' is the image's red value."""
    import torch

    class Enc(dict):
        def to(self, *_a):
            return self

    class Proc:
        tokenizer = type("Tk", (), {"padding_side": "left"})()
        calls: list = []

        def apply_chat_template(self, msgs, **kw):
            Proc.calls.append(([c["image"].getpixel((0, 0)) for m in msgs for c in m[0]["content"] if c["type"] == "image"],
                               [c["text"] for m in msgs for c in m[0]["content"] if c["type"] == "text"], dict(kw)))
            ids = torch.tensor([[1, 2] for _ in msgs])
            self.last = msgs
            return Enc(input_ids=ids)

        def decode(self, row, skip_special_tokens=True):
            return answer_of(row)

    class Net:
        generation_config = type("G", (), {"eos_token_id": 0, "to_diff_dict": lambda self: {"eos_token_id": 0}})()
        device, dtype = "cpu", None
        seen: list = []

        def generate(self, **kw):
            Net.seen.append(sorted(kw))
            n = kw["input_ids"].shape[0]
            return torch.cat([kw["input_ids"], torch.tensor([[5, 0]] * n)], 1)

    return Proc(), Net()


@test
def t_c06():
    from PIL import Image

    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "images").mkdir()
        items = []
        for i in range(7):
            p = t / "images" / f"{i}.png"
            Image.new("RGB", (40, 30), (10 * i, 0, 0)).save(p)
            items.append((str(i), f"images/{i}.png", core.sha(p)))
        proc, net = fake_model(lambda row: "x")
        plain = D.make_generate(proc, net, "", 48, t)
        type(proc).calls.clear()
        plain(items[:3], texts=["a", "b", "c"])
        want = list(type(proc).calls)
        type(proc).calls.clear()
        g = jobs.make_gen(D, proc, net, 48, t)
        g(items[:3], ["a", "b", "c"])
        check("C06 pass-through proxies give the pinned make_generate's exact calls", type(proc).calls == want)
        type(proc).calls.clear()
        g(items[:2], ["a", "b"], hooks=[lambda im: Image.new("RGB", (8, 8), (99, 0, 0))] * 2)
        check("C06 an image hook replaces the image before the processor sees it", type(proc).calls[0][0][0] == (99, 0, 0))
        type(proc).calls.clear()
        g(items[:1], ["a"])
        check("C06 hooks are cleared after each call", type(proc).calls[0][0][0] == (0, 0, 0))
        g2 = jobs.make_gen(D, proc, net, 48, t, {"crop_to_patches": True})
        type(proc).calls.clear()
        g2(items[:1], ["a"])
        check("C06 H1's processor kwargs reach the processor call", type(proc).calls[0][2].get("crop_to_patches") is True)

        class Ctx:
            mpath = t / "m.json"
            out = t / "out"
            l1a = L1A

            @staticmethod
            def env():
                return {"gpu": "fake", "packages": {}}

            @staticmethod
            def question(q):
                return f"q{q}"

        Ctx.mpath.write_text("{}")
        calls = []

        def gen(sl, texts, hooks=None, make_lp=None):
            calls.append([q for q, _f, _h in sl])
            return [(f"ans{q}", 2, False) for q, _f, _h in sl]

        gen.net, gen.proc = net, type("P", (), {"extra": {}})()
        orig = jobs.Ctx
        try:
            jobs.Ctx = Ctx
            Ctx.D = D
            refused("C06 a batch other than the registered one is refused",
                    lambda: jobs.decode(Ctx, gen, "qwen25vl_7b", {}, "r", items, 2, "{q}", job="J4"))
            one = jobs.decode(Ctx, gen, "qwen25vl_7b", {}, "r1", items, 4, "{q}", job="J4")
            check("C06 fixed slices of the registered batch, schema, sha sidecar, environment record",
                  calls == [["0", "1", "2", "3"], ["4", "5", "6"]] and one["n"] == 7 and
                  (Ctx.out / "J4" / "r1.preds.json.sha256").exists() and one["env"]["gpu"] == "fake"
                  and one["generation_config"] == {"eos_token_id": 0} and one["batch"] == 4)
            calls.clear()

            def gen_stop(sl, texts, hooks=None, make_lp=None):
                if sl[0][0] == "4":
                    raise KeyboardInterrupt
                return gen(sl, texts)

            gen_stop.net, gen_stop.proc = gen.net, gen.proc

            try:
                jobs.decode(Ctx, gen_stop, "qwen25vl_7b", {}, "r2", items, 4, "{q}", job="J4")
            except KeyboardInterrupt:
                pass
            calls.clear()
            two = jobs.decode(Ctx, gen, "qwen25vl_7b", {}, "r2", items, 4, "{q}", job="J4")
            check("C06 resume after a kill: finished slices not re-decoded, no duplicate ids",
                  calls == [["4", "5", "6"]] and two["ids"] == [str(i) for i in range(7)]
                  and len(set(two["ids"])) == 7)
        finally:
            jobs.Ctx = orig
    check("C06 registered batch per job", jobs.expected_batch("J4", "internvl3_8b") == 2
          and jobs.expected_batch("J7", "qwen25vl_7b") == 4 and jobs.expected_batch("J5", "internvl3_8b") == 1
          and jobs.expected_batch("J1", "gemma3_4b") == 8 and jobs.expected_batch("J4p_internvl3_8b", "internvl3_8b") == 2)


# ------------------------------------------------------------------------------------------------ C07
@test
def t_c07():
    a = "bạn ơi"
    segs = mask.segments(L1A, L1B, a)
    members = {unicodedata.normalize("NFC", x + " " + y).encode()
               for x in ["bạn"] + L1B.variants("bạn") for y in ["ơi"] + L1B.variants("ơi")}
    nab = "ạ".encode()
    check("C07 the dot-below a is 3 UTF-8 bytes e1 ba a1", nab == b"\xe1\xba\xa1")
    vocab = {i: bytes([b]) for i, b in enumerate(range(256))}
    vocab.update({300: b"\xe1\xba", 301: b"b\xe1", 302: b"n \xc6", 303: b"\xa1n", 304: b" "})
    eos = 999
    trie = mask.vocab_trie(vocab)
    done, frontier, steps = set(), [b""], 0
    while frontier and steps < 20:
        steps += 1
        nxt = []
        for data in frontier:
            st = mask.run(segs, data)
            if mask.accepting(segs, st):
                done.add(data)
            for i in mask.allowed(segs, st, trie):
                nxt.append(data + vocab[i])
        frontier = list(set(nxt))
    check("C07 the mask allows exactly the strings of L(a) (two syllables)", done == members)
    check("C07 ends only on complete members", not mask.accepting(segs, mask.run(segs, b"b\xe1\xba")))
    import torch

    lp = mask.LAMask([segs], vocab, trie, {eos}, 2)
    sc = lp(torch.tensor([[7, 7] + [vocab_id(vocab, b) for b in members_bytes(a)]]), torch.zeros(1, 1000))
    check("C07 after a complete member only EOS is allowed", torch.isfinite(sc[0]).nonzero().flatten().tolist() == [eos])
    sc0 = lp(torch.tensor([[7, 7]]), torch.zeros(1, 1000))
    ok = {i for i in torch.isfinite(sc0[0]).nonzero().flatten().tolist()}
    check("C07 at the start only tokens that begin a member are allowed (b, 'b\\xe1')", ok == {ord("b"), 301})
    b2u = mask.bytes_to_unicode()

    class Tok:
        all_special_ids = [3]
        added_tokens_decoder = {4: "x"}

        def __len__(self):
            return 5

        def convert_ids_to_tokens(self, ids):
            return [b2u[ord("b")], "".join(b2u[x] for x in "ạ".encode()), b2u[ord(" ")] + b2u[ord("a")], "<|end|>", "<x>"]

        def __call__(self, s, add_special_tokens=False):
            return {"input_ids": [0, 1]}

    tbt = mask.token_bytes(Tok())
    check("C07 token bytes from the byte-level alphabet; special and added tokens left out",
          tbt == {0: b"b", 1: "ạ".encode(), 2: b" a"})
    mask.check_round_trip(Tok(), tbt, ["bạ"])
    refused("C07 a tokenizer whose bytes do not round-trip is refused", lambda: mask.check_round_trip(Tok(), tbt, ["ba"]))
    bu = mask.bytes_to_unicode()
    check("C07 byte-level alphabet covers 256 bytes one-to-one", len(set(bu.values())) == 256)


def members_bytes(a):
    return list(unicodedata.normalize("NFC", a).encode())


def vocab_id(vocab, b):
    return next(i for i, v in vocab.items() if v == bytes([b]))


# ------------------------------------------------------------------------------------------------ C08
@test
def t_c08():
    import numpy as np
    from PIL import Image

    hw = (1500, 2000)
    rh = geom.smart_resize(*hw)
    check("C08 the test image is downscaled by the processor", rh[0] < hw[0])
    img = Image.new("RGB", (hw[1], hw[0]), (0, 0, 0))
    for dx in range(3):
        for dy in range(3):
            img.putpixel((1000 + dx, 600 + dy), (255, 255, 255))
    px, py = geom.phase_px(7, 7, hw, rh)
    sh = geom.phase_shift(img, px, py, "edge")
    check("C08 size unchanged", sh.size == img.size)

    def centre(im):
        a = np.asarray(im.resize((rh[1], rh[0]), Image.BICUBIC).convert("L"), float)
        ys, xs = np.nonzero(a > a.max() * 0.5)
        return xs.mean(), ys.mean()

    (x0, y0), (x1, y1) = centre(img), centre(sh)
    check("C08 a one-pixel dot moves by 7 +/- 1 resized pixels on both axes", abs(x1 - x0 - 7) <= 1 and abs(y1 - y0 - 7) <= 1)
    rs = geom.realised_shift(px, py, hw, rh)
    check("C08 realised shift logged within 1 px of 7", abs(rs[0] - 7) <= 1 and abs(rs[1] - 7) <= 1)
    check("C08 phase (0, 0) is the identity", geom.phase_shift(img, 0, 0, "edge") is img)
    refused("C08 an unregistered pad mode is refused", lambda: geom.phase_shift(img, 1, 1, "wrap"))


# ------------------------------------------------------------------------------------------------ C09
@test
def t_c09():
    F = lambda **p: core.pv_flags(L1A, p, "P77")
    f = F(P00="bán", P70="bán", P07="bàn", P77="bán", G28="bán", R00="bán")
    check("C09 diacritic flip: same skeleton, not all equal", f == {"DF4": 1, "AF4": 1, "F7": 0, "F28": 0, "F0": 0})
    f = F(P00="bán", P70="bún", P07="bán", P77="bún", G28="bàn", R00="bàn")
    check("C09 base flip is AF4 not DF4; F7 = P00 vs P77; F28; F0", f == {"DF4": 0, "AF4": 1, "F7": 1, "F28": 1, "F0": 1})
    check("C09 all equal: no flags", F(P00="a", P70="a", P07="a", P77="a", G28="a") == {"DF4": 0, "AF4": 0, "F7": 0,
                                                                                       "F28": 0})
    V = lambda **p: core.pv_vote(L1A, p)
    check("C09 plurality wins", V(P00="bán", P70="bàn", P07="bàn", P77="bán ") in ("bán", "bán ")
          and V(P00="bán", P70="bàn", P07="bàn", P77="bàn") == "bàn")
    check("C09 ties go to P00", V(P00="bán", P70="bàn", P07="bàn", P77="bán") == "bán"
          and V(P00="bán", P70="bàn", P07="bán", P77="bàn") == "bán"
          and V(P00="bán", P70="bàn", P07="bạn", P77="bản") == "bán")
    check("C09 a winner with another skeleton is refused (V-lock keeps P00)",
          V(P00="bán", P70="bún", P07="bún", P77="bún") == "bán")
    check("C09 border exclusion (right and bottom edges)", core.border_ok((10, 10, 70, 70), (100, 100), 28)
          and not core.border_ok((10, 10, 73, 70), (100, 100), 28) and not core.border_ok((10, 10, 70, 80), (100, 100), 28))


# ------------------------------------------------------------------------------------------------ C10
def _dhalf_table(diac_full, diac_half, base_full=10, base_half=30, n=400):
    g = {str(i): "bán" for i in range(n)}
    full, half = {}, {}
    for i in range(n):
        q = str(i)
        full[q] = "bút" if i < base_full else "bàn" if base_full <= i < base_full + diac_full else "bán"
        half[q] = "bút" if i < base_half else "bàn" if base_half <= i < base_half + diac_half else "bán"
    return g, list(g), full, half


@test
def t_c10():
    def rd(df, dh, bf=10, bh=30):
        g, pop, f, h = _dhalf_table(df, dh, bf, bh)
        return core.dhalf_read(L1A, g, pop, f, h, [int(q) % 200 for q in pop], rng(200, 300))
    # base-right in both: items >= max(bf, bh). diac counted among them.
    r = rd(70, 80)  # full diac items 10..79 -> among >= 30: 50; half diac 30..109 -> 80
    check("C10 RR_m = 80/50 = 1.6 > 1.25 does not fire", r["evaluable"] and r["diac_full"] == 50 and r["diac_half"] == 80
          and not r["fires"])
    g, pop, f, h = _dhalf_table(0, 0)
    for q in pop[30:70]:
        f[q] = "bàn"
    for q in pop[30:80]:
        h[q] = "bàn"
    r = core.dhalf_read(L1A, g, pop, f, h, [int(q) % 200 for q in pop], rng(200, 300))
    check("C10 RR_m exactly 1.25 fires (50 / 40)", r["diac_full"] == 40 and r["diac_half"] == 50 and r["fires"])
    for q in pop[80:81]:
        h[q] = "bàn"
    r = core.dhalf_read(L1A, g, pop, f, h, [int(q) % 200 for q in pop], rng(200, 300))
    check("C10 RR_m = 51 / 40 > 1.25 does not fire", r["diac_half"] == 51 and not r["fires"])
    r = rd(70, 80, bf=30, bh=30)
    check("C10 b not rising gives NOT EVALUABLE", not r["evaluable"] and r["why_not_evaluable"] == "b does not rise"
          and not r["fires"])
    r = rd(0, 20)
    check("C10 m_full = 0 is NOT EVALUABLE", not r["evaluable"] and r["why_not_evaluable"] == "m_full = 0")
    E = {"evaluable": True, "fires": True}
    N = {"evaluable": False, "fires": False}
    check("C10 KILL-F on 2 of 2 evaluable; one not firing -> no kill; < 2 evaluable -> NEEDS_PI",
          core.kill_f({"a": E, "b": E}) == "KILL_F" and core.kill_f({"a": E, "b": {**E, "fires": False}}) == "NO_KILL"
          and core.kill_f({"a": E, "b": N}) == "NEEDS_PI" and core.kill_f({"a": N, "b": N}) == "NEEDS_PI")
    check("C10 items with information factor above 0.6 are left out",
          geom.info_factor_ok("qwen25vl_7b", 2000, 3000) and not geom.info_factor_ok("qwen25vl_7b", 300, 400)
          and not geom.info_factor_ok("internvl3_8b", 300, 1000) and geom.info_factor_ok("internvl3_8b", 600, 1000))


# ------------------------------------------------------------------------------------------------ C11
@test
def t_c11():
    import numpy as np

    check("C11 box -> merger cells on a 56 x 84 px grid (2 x 3 cells)",
          mp.cells((0, 0, 28, 28), (56, 84)) == [0] and mp.cells((20, 20, 60, 40), (56, 84)) == [0, 1, 2, 3, 4, 5]
          and mp.cells((56, 28, 84, 56), (56, 84)) == [5] and mp.cells((83, 55, 200, 200), (56, 84)) == [5])
    tok = np.arange(12, dtype=float).reshape(6, 2)
    check("C11 mean and max pooling of planted values", mp.pool(tok, [1, 5]).tolist() == [6.0, 7.0, 10.0, 11.0])
    r = np.random.default_rng(0)
    y = r.integers(0, 3, 600)
    X = np.eye(3)[y] * 3 + r.normal(0, 0.3, (600, 3))
    groups = [i // 4 for i in range(600)]
    hp = {"l2": 1e-4, "iters": 300, "lr": 0.5}
    check("C11 separable features reach >= 99% (image-grouped CV)", mp.cv_accuracy(X, y, groups, 3, hp) >= 0.99)
    ys = r.permutation(y)
    acc = mp.cv_accuracy(r.normal(0, 1, (600, 3)), ys, groups, 3, hp)
    chance = max(np.bincount(ys)) / 600
    check("C11 shuffled labels reach chance +/- 3", abs(acc - 1 / 3) <= 0.03 or abs(acc - chance) <= 0.03)
    f = mp.folds(groups)
    check("C11 folds keep every image in one fold", all(len({f[i] for i in range(600) if groups[i] == g}) == 1
                                                         for g in set(groups)))
    sk = ["a", "a", "b", "b", "b", "c"]
    yy = [1, 2, 3, 3, 4, 5]
    cl = mp.control_labels(yy, sk)
    check("C11 the permutation keeps each skeleton's label multiset",
          all(sorted(c for c, s in zip(cl, sk) if s == k) == sorted(v for v, s in zip(yy, sk) if s == k) for k in "abc"))
    check("C11 tau: smallest threshold with >= 95% correct changes",
          mp.tau([0.9] * 19 + [0.95, 0.5, 0.6], [True] * 22, [True] * 20 + [False, False]) == 0.6
          and mp.tau([0.5], [True], [False]) is None)
    forms = {L1A.sig("bán"): "bán", L1A.sig("bàn"): "bàn"}
    check("C11 override: above tau changes marks only; below tau unchanged; a skeleton change refused",
          mp.override(L1A, "bán", forms, {L1A.sig("bàn"): 0.97}, 0.9) == "bàn"
          and mp.override(L1A, "bán", forms, {L1A.sig("bàn"): 0.8}, 0.9) == "bán"
          and mp.override(L1A, "bán", forms, {L1A.sig("bún"): 0.99}, 0.9) == "bán")
    check("C11 proportional split by character counts", mp.split_box((0, 0, 100, 10), ["ab", "cdef", "gh", "ij"])
          == [(0, 0, 20, 10), (20, 0, 60, 10), (60, 0, 80, 10), (80, 0, 100, 10)])
    check("C11 VinText line parser (commas in text, ### skipped)",
          mp.parse_vintext("1,2,3,2,3,4,1,4,a,b") == ([(1, 2), (3, 2), (3, 4), (1, 4)], "a,b")
          and mp.parse_vintext("1,2,3,2,3,4,1,4,###") is None)


# ------------------------------------------------------------------------------------------------ C12
@test
def t_c12():
    from collections import Counter

    whole, syl = core.train_counts(L1A, ["bàn ghế"] * 3 + ["bán ghế"] + ["bạn"] * 2 + ["bàn"])
    check("C12 counts", whole[core.sigs(L1A, "bàn ghế")] == 3 and syl[L1A.sig("ghế")] == 4)
    check("C12 whole answer first", core.pfreq(L1A, L1B, "ban ghe", whole, syl) == "bàn ghế")
    w2, s2 = Counter(), Counter({L1A.sig("bạn"): 5, L1A.sig("bàn"): 2})
    check("C12 per-syllable fallback when no whole answer matches", core.pfreq(L1A, L1B, "Ban", w2, s2) == "Bạn")
    w3 = Counter({core.sigs(L1A, "bàn"): 2, core.sigs(L1A, "bán"): 2})
    check("C12 a tie keeps a", core.pfreq(L1A, L1B, "ban", w3, Counter()) == "ban")
    w5, s5 = core.train_counts(L1A, ["bán ghế"] * 2 + ["bàn"] * 5)
    check("C12 the whole-answer match beats the per-syllable counts", core.pfreq(L1A, L1B, "ban ghe", w5, s5) == "bán ghế")
    s4 = Counter({L1A.sig("bàn"): 3, L1A.sig("bán"): 3})
    check("C12 a per-syllable tie keeps that syllable", core.pfreq(L1A, L1B, "ban", Counter(), s4) == "ban")
    check("C12 an ineligible answer is kept", core.pfreq(L1A, L1B, "123", whole, syl) == "123")


# ------------------------------------------------------------------------------------------------ C13
@test
def t_c13():
    class Mock:
        def read(self, img):
            return "Biển: Phở Hòa 24h"

    check("C13 a mock recogniser output goes through the lock",
          jobs.bocr_lock(L1A, "pho hoa", Mock().read(None), "sig") == "phở hòa")
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        ad = t / "adapter.py"
        ad.write_text("import json, sys\nt = json.load(open(sys.argv[1]))\njson.dump({'words': {p: [[[[0, 0], [5, 0], "
                      "[5, 9], [0, 9]], 'Phở']] for p in t['words']}, 'read': {k: 'Phở Hòa' for k in t['read']}}, "
                      "open(sys.argv[2], 'w'))\n")
        spec = {"python": sys.executable, "path": str(ad), "sha256": core.sha(ad)}
        res = jobs.bocr_call(spec, {"words": ["a.jpg"], "read": {"7": "c.png"}}, t / "w")
        check("C13 the adapter runs in its own python and answers every task",
              res["read"] == {"7": "Phở Hòa"} and res["words"]["a.jpg"][0][1] == "Phở")
        refused("C13 an adapter whose sha256 differs is refused",
                lambda: jobs.bocr_call({**spec, "sha256": "0" * 64}, {"words": [], "read": {}}, t / "w"))
        bad = t / "bad.py"
        bad.write_text("import json, sys\njson.dump({'words': {}, 'read': {}}, open(sys.argv[2], 'w'))\n")
        refused("C13 an adapter that leaves a task unanswered is refused",
                lambda: jobs.bocr_call({**spec, "path": str(bad), "sha256": core.sha(bad)}, {"words": [], "read": {"7": "x"}},
                                       t / "w"))
    words = [([(0, 0), (50, 0), (50, 20), (0, 20)], "Phở Hòa"), ([(0, 30), (9, 30), (9, 99), (0, 99)], "khác")]
    check("C13 height from the matched box only", jobs.matched_height(L1A, "pho hoa", words, "none") == 20)
    check("C13 no matched box gives no height", jobs.matched_height(L1A, "bun bo", words, "none") is None)
    dup = words + [([(0, 0), (1, 0), (1, 5), (0, 5)], "phở hoà")]
    check("C13 several matches: rule none gives no height, rule first the first",
          jobs.matched_height(L1A, "pho hoa", dup, "none") is None and jobs.matched_height(L1A, "pho hoa", dup, "first") == 20)


# ------------------------------------------------------------------------------------------------ C14
def S(net, n=4585, lo=0.5, broken=0, right0=2800):
    return {"net": net, "n": n, "lo_pts": lo, "broken": broken, "right0": right0, "delta_pts": 100 * net / n}


def TF(**kw):
    Q7, I8, Q3 = plan.Q7, plan.I8, plan.Q3
    base = {"kill_f": "NO_KILL", "backbones": [Q7, I8, Q3], "floor": {Q7: True, I8: True, Q3: True},
            "v1": {Q7: S(60), I8: S(80), Q3: S(50)},
            "h1": {"h1": S(5, 2800), "h1_lock": S(6, 2800), "v1_on_h1": S(70, 2800)},
            "pfreq": {Q7: S(10), I8: S(10), Q3: S(10)},
            "bocr_diff": {Q7: (0.2, 1.0), I8: (0.3, 1.5), Q3: (0.1, 1.0)}, "v4": S(50)}
    base.update(kw)
    return plan.tonefix(base)["outcome"]


@test
def t_c14():
    Q7, I8, Q3 = plan.Q7, plan.I8, plan.Q3
    check("C14 GO with a Qwen backbone at >= +1.0 is 'GO, mechanism not identified'", TF() == "GO, mechanism not identified")
    G4 = plan.G4
    check("C14 GO (plain) when only I8 and G4 meet the margin", TF(v1={Q7: S(10), I8: S(80), G4: S(70)},
                                                                  backbones=[Q7, I8, G4], floor={Q7: True, I8: True, G4: True},
                                                                  bocr_diff={Q7: (0.2, 1), I8: (0.3, 1), G4: (0.2, 1)},
                                                                  pfreq={Q7: S(1), I8: S(1), G4: S(1)}) == "GO")
    check("C14 KILL-F alone", TF(kill_f="KILL_F") == "KILL-F")
    check("C14 KILL-F binds even if V1 meets its margin everywhere", TF(kill_f="KILL_F", v1={Q7: S(99), I8: S(99), Q3: S(99)})
          == "KILL-F")
    check("C14 KILL-F with fewer than 2 evaluable -> NEEDS-PI, never GO", TF(kill_f="NEEDS_PI") == "NEEDS-PI")
    check("C14 KILL-1: margin on 1 of 3", TF(v1={Q7: S(10), I8: S(80), Q3: S(10)}) == "KILL-1")
    check("C14 KILL-1 boundary: net 46 meets, 45 does not", TF(v1={Q7: S(46), I8: S(46), Q3: S(10)}) != "KILL-1"
          and TF(v1={Q7: S(45), I8: S(46), Q3: S(10)}) == "KILL-1")
    check("C14 a floor failure removes a backbone from the decision", TF(floor={Q7: True, I8: True, Q3: False},
                                                                         v1={Q7: S(60), I8: S(80), Q3: S(0)})
          == "GO, mechanism not identified" and TF(floor={Q7: False, I8: True, Q3: True},
                                                  v1={Q7: S(60), I8: S(80), Q3: S(0)}) == "KILL-1")
    check("C14 NOT_ASSESSABLE counts neither way: 1 meets + 1 NA -> not KILL-1, NEEDS-PI",
          TF(v1={Q7: S(10), I8: S(80), Q3: plan.NA}) == "NEEDS-PI")
    check("C14 the third backbone missing (no first pass) is NOT_ASSESSABLE",
          TF(floor={Q7: True, I8: True, Q3: None}, v1={Q7: S(60), I8: S(80), Q3: plan.NA}) == "GO, mechanism not identified")
    check("C14 0 meet + 1 NA -> KILL-1", TF(v1={Q7: S(10), I8: S(10), Q3: plan.NA}) == "KILL-1")
    check("C14 KILL-2 by H1: 5 x max(H1, H1-lock) >= 4 x V1 on H1's items",
          TF(h1={"h1": S(56, 2800), "h1_lock": S(1, 2800), "v1_on_h1": S(70, 2800)}) == "KILL-2"
          and TF(h1={"h1": S(55, 2800), "h1_lock": S(1, 2800), "v1_on_h1": S(70, 2800)}) != "KILL-2")
    check("C14 KILL-2 by P-FREQ on 2 of the meeting backbones",
          TF(pfreq={Q7: S(48), I8: S(64), Q3: S(1)}) == "KILL-2" and TF(pfreq={Q7: S(48), I8: S(63), Q3: S(1)}) != "KILL-2")
    check("C14 an eraser NOT_ASSESSABLE makes GO NEEDS-PI", TF(h1=plan.NA) == "NEEDS-PI" and TF(pfreq=plan.NA) == "NEEDS-PI")
    check("C14 an eraser that fires kills even if the other is NOT_ASSESSABLE",
          TF(pfreq=plan.NA, h1={"h1": S(70, 2800), "h1_lock": S(1, 2800), "v1_on_h1": S(70, 2800)}) == "KILL-2")
    check("C14 PIVOT-OCR: CI of dV1 - dB-OCR includes 0 on 2 of 3",
          TF(bocr_diff={Q7: (-0.1, 1), I8: (0.0, 1), Q3: (0.5, 1)}) == "PIVOT-OCR (NEEDS-PI)"
          and TF(bocr_diff={Q7: (-0.1, 1), I8: (0.01, 1), Q3: (0.5, 1)}) == "GO, mechanism not identified")
    check("C14 B-OCR NOT_ASSESSABLE makes GO NEEDS-PI", TF(bocr_diff=plan.NA) == "NEEDS-PI")
    check("C14 V4 enters only if it meets the margin on Q7",
          plan.tonefix({"kill_f": "NO_KILL", "backbones": [Q7, I8, Q3], "floor": {Q7: True, I8: True, Q3: True},
                        "v1": {Q7: S(60), I8: S(80), Q3: S(50)},
                        "h1": {"h1": S(5), "h1_lock": S(6), "v1_on_h1": S(70)}, "pfreq": {Q7: S(1), I8: S(1), Q3: S(1)},
                        "bocr_diff": {Q7: (1, 2), I8: (1, 2), Q3: (1, 2)}, "v4": S(30)})["v4_enters"] is False)
    check("C14 a label key in the inputs changes no outcome", TF(labels={"T-F4": "A_CONTRADICTED"}) == TF())
    pv = {"kill_f": "NO_KILL", "run": True, "f0": {"n": 1000, "count": 5}, "f7": 100, "f28": 40, "f_ratio_hi": 0.6,
          "df4": {"lt1": (30, 100), "ge2": (10, 100)}, "vlock": S(60)}
    P = lambda **k: plan.phasevote({**pv, **k})["outcome"]
    check("C14 PV GO (indicative)", P() == "GO (indicative, one backbone)")
    check("C14 PV K4: floor 6/1000 > 0.5% kills; 5/1000 does not", P(f0={"n": 1000, "count": 6}) == "KILL"
          and P(f0={"n": 1000, "count": 5}) != "KILL")
    check("C14 PV K1 wording and boundary (F28 = 0.8 x F7 kills)",
          plan.phasevote({**pv, "f28": 80})["why"] == ["K1: phase effect not detected over all items (F28 >= 0.8 x F7)"]
          and P(f28=79) != "KILL")
    check("C14 PV K3: V-lock < +0.3 kills (13 of 4,585), 14 does not", P(vlock=S(13)) == "KILL" and P(vlock=S(14)) != "KILL")
    check("C14 PV KILL-F and HOLD", P(kill_f="KILL_F") == "KILL-F" and P(df4={"lt1": (29, 100), "ge2": (10, 100)}) == "HOLD"
          and P(f_ratio_hi=0.8) == "HOLD" and P(run=False) == "HOLD")
    check("C14 PV never GO while KILL-F is not evaluable (6.2), nor on two empty DF4 bands",
          P(kill_f="NEEDS_PI") == "HOLD" and P(df4={"lt1": (0, 100), "ge2": (0, 100)}) == "HOLD")
    m1 = {"K1": False, "holds": True}
    M = lambda **k: plan.markprobe({"run": True, "m1": m1, "m2": True, "r_a": 2.0, "mp": S(60), **k})["outcome"]
    check("C14 MP not run while VinText is blocked", plan.markprobe({"run": False})["outcome"] == "NOT RUN")
    check("C14 MP GO / K1 / K2 / K3 / HOLD", M() == "GO (indicative, one backbone)" and M(m1={"K1": True}) == "KILL"
          and M(r_a=1.29) == "KILL" and M(mp=S(13)) == "KILL" and M(m2=False) == "HOLD")


# ------------------------------------------------------------------------------------------------ C15
@test
def t_c15():
    tpl = json.loads((HERE / "run_manifest.template.json").read_text(encoding="utf-8"))
    refused("C15 the template is refused while any slot is unfilled", lambda: plan.check_manifest(tpl, ["J0"]))
    filled = json.loads(json.dumps(tpl).replace('"<slot', '"filled<'))
    plan.check_manifest(filled, ["J0", "J2", "J3", "J4", "J5", "J6", "J7", "J8", "decide"])
    PASSED.append("C15 a filled manifest passes")
    ms = plan.slots(tpl)
    check("C15 the template names the machine, B-OCR and the LOC prompt as slots",
          any(s.startswith("machine.") for s in ms) and any(s.startswith("bocr.") for s in ms)
          and "loc.prompt_text" in ms)
    refused("C15 J9 refused while VinText is not cleared", lambda: plan.check_manifest(filled, ["J9"]))
    check("C15 G4 only with G3_gemma and its four hashes", not plan.g4_cleared(tpl) and plan.third_backbone(tpl) == plan.Q3
          and plan.third_backbone({"g4": {"G3_gemma": "PI-1130a", "hashes": {k: "a" * 64 for k in "wxyz"}}}) == plan.G4
          and plan.third_backbone({"g4": {"G3_gemma": "PI-1130a", "hashes": {"w": None}}}) == plan.Q3
          and plan.third_backbone({"g4": {"G3_gemma": "PI-1130a", "hashes": {"w": "a" * 64, "x": None}}}) == plan.Q3
          and plan.third_backbone({"g4": {"G3_gemma": "", "hashes": {"w": "a" * 64}}}) == plan.Q3)
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "s").mkdir()
        (t / "s/w.safetensors").write_bytes(b"w")
        spec = {"files": {"w.safetensors": {"kind": "sha256", "hash": core.sha(t / "s/w.safetensors")}}}
        check("C15 snapshot files verified against the registry hashes", D.check_snapshot(spec, t / "s") == 1)
        (t / "s/w.safetensors").write_bytes(b"v")
        refused("C15 a changed snapshot file is refused", lambda: D.check_snapshot(spec, t / "s"))
        order = []

        class FD:
            @staticmethod
            def packages():
                return {"torch": "x"}

            @staticmethod
            def check_snapshot(m, s):
                order.append("check")
                raise SystemExit("mismatch")

            @staticmethod
            def load(*a):
                order.append("load")

        class C(jobs.Ctx):
            def __init__(self):
                self.m, self.repo, self._D = {"snapshots": {"qwen25vl_7b": str(t / "s")}}, REPO, FD

            def spec(self, model):
                return spec

        keep = jobs._pinned
        try:
            jobs._pinned = lambda p, pin: json.dumps({"venv": {"packages": {"torch": "x"}}})
            refused("C15 the snapshot check runs before any load and refuses", lambda: C().load("qwen25vl_7b"))
            check("C15 load never reached after a failed snapshot check", order == ["check"])
            jobs._pinned = lambda p, pin: json.dumps({"venv": {"packages": {"torch": "y"}}})
            refused("C15 packages that differ from the registry venv are refused", lambda: C().load("qwen25vl_7b"))
        finally:
            jobs._pinned = keep


# ------------------------------------------------------------------------------------------------ C16
@test
def t_c16():
    st = {str(i): f"a{i}" for i in range(600)}
    check("C16 0 differences pass", plan.determinism(st, dict(st), list(st))["pass"])
    re1 = dict(st)
    re1["17"] = "other"
    d = plan.determinism(st, re1, list(st))
    check("C16 1 difference fails", d["differ"] == 1 and not d["pass"])
    refused("C16 missing re-decoded items are refused", lambda: plan.determinism(st, {}, list(st)))
    jobs_ = ["J0", "J2", "J3", "J4", "RD1", "J5", "J6"]
    sp = {"J2": 1.1, "J3": 0.05, "J4": 0.76, "J5": 0.6, "J6": 2.5}
    cn = {"J2": 4585, "J3": 4585, "J4": 9170, "J5": 11451, "J6": 2820}
    p = plan.drop_order(sp, cn, 0.67, jobs_, 1410, 3792)
    check("C16 a projection under 12.0 h drops nothing", p["steps"] == [] and p["projection"]["total"] < 12)
    sp2 = {**sp, "J6": 9.0}
    p = plan.drop_order(sp2, cn, 0.67, jobs_, 1410, 3792)
    check("C16 a projection above 12.0 h cuts J6 to the seeded half first", p["steps"] == ["J6 -> seeded half"])
    sp3 = {**sp, "J5": 1.5, "J6": 9.0}
    p = plan.drop_order(sp3, cn, 0.67, jobs_, 1410, 3792)
    check("C16 then J5's third backbone moves to night 2",
          p["steps"] == ["J6 -> seeded half", "J5 third backbone -> night 2"] and p["counts"]["J5"] == 11451 - 3792)
    det = {plan.Q7: {"pass": True}, plan.I8: {"pass": False}}
    check("C16 J4' only on a backbone whose J0 check failed; J1 only with G4",
          plan.night1_jobs(det, plan.Q3) == ["J0", "J2", "J3", "J4", "J4p_internvl3_8b", "RD1", "J5", "J6"]
          and "J1" in plan.night1_jobs(det, plan.G4))
    check("C16 caps verbatim from section 7", plan.CAP_H["J0"] == 1.0 and plan.CAP_H["J3"] == 0.3
          and plan.CAP_H["J7p"] == 9.2 and plan.CAP_H["J4p_internvl3_8b"] == 1.9 and plan.NIGHT_CAP_H == 12.0)


# ------------------------------------------------------------------------------------------------ C17
@test
def t_c17():
    check("C17 a downscaled image gives 0.5", geom.info_factor("qwen25vl_7b", 2000, 3000) == (0.5, 0.5))
    check("C17 a native image gives 0.5", geom.info_factor("qwen25vl_7b", 700, 700) == (0.5, 0.5))
    f = geom.info_factor("qwen25vl_7b", 300, 400)
    check("C17 an upscaled small image gives more than 0.5", f[0] > 0.5 and f[1] > 0.5)
    check("C17 I8: 224 / 448, small sides diluted", geom.info_factor("internvl3_8b", 1000, 1000) == (0.5, 0.5)
          and geom.info_factor("internvl3_8b", 300, 1000)[0] == 224 / 300)
    for h, w in ((2000, 3000), (300, 400), (1080, 1920), (4624, 3468)):
        th, tw = geom.smart_resize(h, w)
        check(f"C17 half target = smart_resize / 2 rounded ({h}x{w})", geom.half_target("qwen25vl_7b", h, w)
              == (round(th / 2), round(tw / 2)))
    check("C17 I8 half target 224 x 224", geom.half_target("internvl3_8b", 999, 3) == (224, 224))
    sizes = [(h, w) for h in (17, 300, 701, 2000, 4624) for w in (23, 400, 999, 3468)] + [(30, 7000)]
    geom.check_smart_resize(geom.smart_resize, sizes)
    PASSED.append("C17 the reference rule passes the source check")
    wrong = lambda h, w, factor=28, min_pixels=0, max_pixels=0: (h, w)
    refused("C17 a source mismatch refuses", lambda: geom.check_smart_resize(wrong, sizes, factor=28,
                                                                              min_pixels=geom.QWEN_MINP,
                                                                              max_pixels=geom.QWEN_MAXP))
    try:
        from transformers.models.qwen2_vl import image_processing_qwen2_vl as qp
    except ImportError:
        return
    n = geom.check_smart_resize(qp.smart_resize, sizes, factor=28, min_pixels=geom.QWEN_MINP, max_pixels=geom.QWEN_MAXP)
    check("C17 equal to this environment's transformers smart_resize on synthetic sizes", n == len(sizes))


# ------------------------------------------------------------------------------------------------ C18
@test
def t_c18():
    ids = [str(i) for i in range(4585)]
    items = [(q, f"{q}.jpg", "h") for q in ids]
    check("C18 batches equal L1-a's slices id for id (decode_hf_vlm.slices)",
          [[x[0] for x in s] for s in D.slices(items, 4)] == plan.slices(ids, 4)
          and [[x[0] for x in s] for s in D.slices(items, 2)] == plan.slices(ids, 2))
    m = "default_rng(seed).choice(n, k, replace=False), sorted"
    a, b = plan.r00_slices(ids, 4, 250, 20261129, m), plan.r00_slices(ids, 4, 250, 20261129, m)
    check("C18 250 slices drawn with seed 20261129 reproduce, 1,000 items, full slices only",
          a == b and sum(map(len, a)) == 1000 and all(len(s) == 4 for s in a) and ["4584"] not in a)
    check("C18 drawn slices are L1-a slices", all(s in plan.slices(ids, 4) for s in a))
    check("C18 R00 draws over the 1,146 full slices only", a == [plan.slices(ids, 4)[i] for i in plan.draw(1146, 250,
                                                                                                         20261129, m)])
    check("C18 the draw is the registered call: first slices 14, 15, 22, 34, 35, 38 of 1,146 full slices",
          plan.draw(1146, 250, 20261129, m)[:6] == [14, 15, 22, 34, 35, 38]
          and a[0] == plan.slices(ids, 4)[14] and plan.draw(2820, 1410, 20261129, m)[:4] == [1, 2, 3, 5])
    refused("C18 an unregistered draw method is refused", lambda: plan.draw(10, 2, 1, "random.sample"))


# ------------------------------------------------------------------------------------------------ C19
@test
def t_c19():
    from collections import Counter

    prior = Counter({("ba", "sac"): 98, ("ba", "huyen"): 2, ("ma", "sac"): 50, ("ma", "nang"): 50,
                     ("ca", "none"): 70, ("ca", "sac"): 30})
    A = core.ambiguity(prior)
    check("C19 A(S) with add-one smoothing", abs(A["ba"] - (1 - 99 / 106)) < 1e-12 and abs(A["ma"] - (1 - 51 / 106)) < 1e-12)
    rows = [(A["ba"], e) for e in [1] + [0] * 9] + [(A["ca"], e) for e in [1] * 2 + [0] * 8] + \
        [(A["ma"], e) for e in [1] * 4 + [0] * 6]
    cuts = core.terciles([A["ba"], A["ca"], A["ma"]])
    check("C19 planted priors give a known R_A (0.4 / 0.1 = 4)", abs(core.r_a(rows, cuts) - 4.0) < 1e-12)
    rr = [{"img": i % 50, "u": 0.5, "probe": 1, "lm": 0} for i in range(299)] + \
        [{"img": i % 50, "u": 5, "probe": i % 2, "lm": i % 2} for i in range(400)]
    m1 = core.m1_read(rr, lambda x: x["img"], rng(50, 200))
    check("C19 a band below 300 instances is not read", m1[0]["read"] is False and m1[0]["n"] == 299 and m1[3]["read"])
    check("C19 M-1: K1 when every read band is below +2", m1["K1"] and not m1["holds"])
    rr2 = [{"img": i % 50, "u": 1.5, "probe": 1, "lm": int(i % 10 == 0)} for i in range(400)] + rr[299:]
    m2 = core.m1_read(rr2, lambda x: x["img"], rng(50, 200))
    check("C19 M-1 holds: >= +5 with CI lo > 0 in one band, < +2 in u >= 4", m2["holds"] and not m2["K1"])
    mid = [{"img": i % 47, "u": 1.5, "probe": int(i % 100 < 64), "lm": int(i % 100 < 60)} for i in range(400)]
    m3 = core.m1_read(mid + rr[299:], lambda x: x["img"], rng(50, 200))
    check("C19 M-1: a +4 band (CI lo > 0) is neither K1 (< +2 everywhere) nor a hold (>= +5)",
          not m3["K1"] and not m3["holds"] and abs(m3[1]["diff_pts"] - 4) < 1e-9 and m3[1]["lo_pts"] > 0)
    top3 = [{"img": i % 50, "u": 5, "probe": int(i % 100 < 63), "lm": int(i % 100 < 60)} for i in range(400)]
    m4 = core.m1_read(rr2[:400] + top3, lambda x: x["img"], rng(50, 200))
    check("C19 M-1 needs u >= 4 below +2 (inverted U): +3 there is no hold", not m4["holds"] and m4[3]["read"])
    check("C19 M-2", core.m2_holds(70, 60, 10) and not core.m2_holds(70, 60.1, 10) and not core.m2_holds(70, 50, 9.9))
    check("C19 bands from h_R / 14", [core.band_of(u) for u in (13.9 / 14, 1, 27.9 / 14, 2, 4)] == [0, 1, 1, 2, 3])


# ------------------------------------------------------------------------------------------------ C20
@test
def t_c20():
    check("C20 T-F4: fix rate at factor >= 1 at 0.8 x the rate below 1 contradicts A",
          core.tf4_label(50, 100, 40, 100) == "A_CONTRADICTED" and core.tf4_label(50, 100, 39, 100) == "A_NOT_CONTRADICTED"
          and core.tf4_label(1, 0, 1, 1) == "NOT_COMPUTABLE")
    check("C20 T-F5 labels", core.tf5_label(plan.Q7, 1.0, 46, 4585) == "B_CARRIES_GAIN"
          and core.tf5_label(plan.I8, 0.5, 23, 4585) == "BELOW" and core.tf5_label(plan.I8, 1.0, 46, 4585) == "INSIDE"
          and core.tf5_label(plan.Q7, 0.2, 9, 4585) == "INSIDE")
    check("C20 T-F7: V4 breaking fewer than V1 contradicts it", core.tf7_label(3, 5) == "CONTRADICTED"
          and core.tf7_label(5, 5) == "HOLDS")
    c0 = {"1": "diac", "2": "diac", "3": "base", "4": "diac"}
    check("C20 G4 downscaled-only ceiling = eligible diac on downscaled / n", core.downscaled_ceiling(c0, {"1", "2", "3"},
                                                                                                     {"1", "3", "4"}, 4) == 25)
    d = core.dose_rows([(10, "diac", True), (10, "correct", False), (30, "diac", False), (90, "base", False),
                        (14, "diac", True)])
    check("C20 dose bins are inclusive below (14 goes to 14-28)", d["14-28"] == {"n": 1, "diac_rate_base_right": 1.0,
                                                                                 "fix_rate": 1.0})
    check("C20 dose rows per h' bin", d["0-14"] == {"n": 2, "diac_rate_base_right": 0.5, "fix_rate": 1.0}
          and d["28-56"]["fix_rate"] == 0.0 and d["84-inf"]["diac_rate_base_right"] is None)


# ------------------------------------------------------------------------------------------------ reads
@test
def t_reads():
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        jobs.write_json(t / "J5" / "a.preds.json", {"predictions": {"1": "x"}})
        check("reads: a complete arm file is read", read.arm(t, "J5", "a") == {"1": "x"})
        (t / "J5" / "a.preds.json").write_text('{"predictions": {"1": "y"}}')
        check("reads: an arm whose sha sidecar differs is NOT_ASSESSABLE", read.arm(t, "J5", "a") is None)
        check("reads: a missing arm is NOT_ASSESSABLE", read.arm(t, "J6", "b") is None)
        jobs.record(t, "J4", "CAP_STOP")
        check("reads: job record status", plan.stopped_status(t, "J4") == "CAP_STOP" and plan.stopped_status(t, "J9") is None)
        (t / "RD1.json").write_text("{}")
        refused("reads: each read is written once", lambda: read._once(t / "RD1.json"))


@test
def t_night_runner():
    """run_job: each job under min(its cap, the night's GPU-h left); timeout -> CAP_STOP + STOP file; exit codes."""
    import subprocess
    import types

    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        a = types.SimpleNamespace(out=t, manifest=t / "m.json", stage=t, repo=t, n=1)
        seen = []
        keep = subprocess.run

        def fake(rc=0, timeout=False):
            def f(cmd, env, timeout_=None, **kw):
                seen.append((cmd, env.get("HF_HUB_OFFLINE"), kw.get("timeout")))
                if timeout:
                    raise subprocess.TimeoutExpired(cmd, kw.get("timeout"))
                return types.SimpleNamespace(returncode=rc)
            return lambda cmd, env, **kw: f(cmd, env, **kw)

        try:
            jobs.record(t, "J2", "DONE")  # J3, J5 and J8 need J2's LOC boxes (CC-546)
            subprocess.run = fake(0)
            check("night: a finished job is DONE, run offline through tone/run.py, under its cap",
                  jobs.run_job(a, "J3") == "DONE" and seen[-1][1] == "1" and seen[-1][0][3].endswith("run.py")
                  and abs(seen[-1][2] - 0.3 * 3600) < 1e-6)
            check("night: a DONE job is not run again", jobs.run_job(a, "J3") == "DONE" and len(seen) == 1)
            subprocess.run = fake(timeout=True)
            check("night: a timeout is CAP_STOP with a STOP file", jobs.run_job(a, "J6") == "CAP_STOP"
                  and (t / "STOP_J6").exists() and plan.stopped_status(t, "J6") == "CAP_STOP")
            (t / "gpu_seconds_n1.tsv").write_text(f"J0\t{12 * 3600 - 600}\n")
            subprocess.run = fake(0)
            jobs.run_job(a, "J5")
            check("night: the cap is min(job cap, 12.0 GPU-h left)", abs(seen[-1][2] - 600) < 5)
            (t / "gpu_seconds_n1.tsv").write_text(f"J0\t{12 * 3600}\n")
            check("night: no time left -> CAP_STOP before the job", jobs.run_job(a, "J8") == "CAP_STOP")
            a.n = 2
            jobs.run_job(a, "J7")
            check("night: night 2 has its own 12.0 GPU-h clock (night 1's hours are not charged)",
                  abs(seen[-1][2] - 4.1 * 3600) < 1e-6 and (t / "gpu_seconds_n2.tsv").exists())
            (t / "records" / "J7.json").unlink()
            a.n = 1
            (t / "gpu_seconds_n1.tsv").write_text("")
            subprocess.run = fake(jobs.RC_OOM)
            check("night: exit 5 is OOM_STOP", jobs.run_job(a, "J4") == "OOM_STOP")
            subprocess.run = fake(jobs.RC_SMOKE)
            check("night: exit 6 is SMOKE_FAIL", jobs.run_job(a, "J1") == "SMOKE_FAIL")
            subprocess.run = fake(1)
            check("night: any other exit is FAULT", jobs.run_job(a, "J7") == "FAULT" and plan.stopped_status(t, "J7") == "FAULT")
            t2 = t / "b"
            b = types.SimpleNamespace(out=t2, manifest=t / "m.json", stage=t, repo=t, n=1)
            k = len(seen)
            check("night: a job whose LOC job J2 is not DONE is SKIPPED (NOT_ASSESSABLE) and never started",
                  jobs.run_job(b, "J5") == "SKIPPED" and plan.stopped_status(t2, "J5") == "SKIPPED" and len(seen) == k)
            jobs.record(t2, "J2", "DONE")
            (t2 / "gpu_seconds_n1.tsv").write_text("J3\t600\nJ2\t900\n")
            subprocess.run = fake(0)
            jobs.run_job(b, "J3")
            check("night: a re-run job's cap counts its earlier attempts (0.3 h - 600 s)", abs(seen[-1][2] - 480) < 1e-6)
            jobs.record(t2, "J0", "LOC_FAIL")
            k = len(seen)
            check("night: a LOC_FAIL is final (the gate is never retried)",
                  jobs.run_job(b, "J0") == "LOC_FAIL" and len(seen) == k)
        finally:
            subprocess.run = keep


# ------------------------------------------------------------------------------------------------ end to end (CPU)
def filled_manifest():
    m = json.loads((HERE / "run_manifest.template.json").read_text(encoding="utf-8"))
    draw = "default_rng(seed).choice(n, k, replace=False), sorted"
    m["image_ops"] = {"crop_resample": "bicubic", "dhalf_resample": "bicubic", "phase_pad_mode": "edge",
                      "unusable_crop": "keep a, counted"}
    m["loc"].update({"coord_convention": "abs_resized", "multi_box_rule": "first", "max_new_tokens": 48})
    m["spanlock_distinct"] = "sig"
    m["draws"] = {"r00_method": draw, "j6_half_method": draw, "j6_half_k": "floor(n/2)",
                  "r00_batch1_items": "r00_method over Q7's eligible items, k = 1000"}
    m["pv"] = {"f7_pass": "P77", "border_resized_px": 28, "no_box_in_f7": "excluded",
               "u_rule": "u = r_h(Q7) * h_BOCR / 14"}
    m["bocr"].update({"crop_scale": "s = 1", "height_multi_match": "none"})
    return json.loads(json.dumps(m).replace('"<slot', '"filled<'))


@test
def t_e2e_reads():
    """Synthetic job outputs through j0_plan, R-d1' and the decision script (fake context, no real data)."""
    n = 40
    ids = [str(i) for i in range(n)]
    gold = {q: ("12" if int(q) >= 38 else "bán") for q in ids}
    a = {q: ("ban" if int(q) < 20 else "12" if int(q) >= 38 else "bán") for q in ids}
    half = {q: ("bút" if 20 <= int(q) < 30 else "bàn" if 30 <= int(q) else a[q]) for q in ids}
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "m.json").write_text(json.dumps(filled_manifest()))

        class Ctx:
            mpath, m, out, stage = t / "m.json", json.loads((t / "m.json").read_text()), t / "out", t
            l1a, l1b, third = L1A, L1B, plan.Q3
            img_of = {q: int(q) // 2 for q in ids}
            file_of = {q: f"{int(q) // 2}.jpg" for q in ids}
            sizes = {f"{i}.jpg": ((300, 400) if i == 0 else (448, 900) if i == 1 else (2000, 3000)) for i in range(n // 2)}

            def __init__(self):
                self.ids = ids

            def pil_size(self, q):
                return self.sizes[self.file_of[q]]

            def eligible(self, model):
                return [q for q in ids if core.eligible(L1A, L1B, a[q])]

        ctx = Ctx()
        W = lambda job, rid, pred: jobs.write_json(ctx.out / job / f"{rid}.preds.json", {"predictions": pred})
        jobs.write_json(ctx.out / "J0" / "j0.json", {"det": {plan.Q7: {"pass": True}, plan.I8: {"pass": True}},
                                                    "speed_s": {k: 0.5 for k in ("J2", "J3", "J6", f"J4_{plan.Q7}",
                                                                                 f"J4_{plan.I8}", f"F0_{plan.Q7}",
                                                                                 f"F0_{plan.I8}", f"J5_{plan.Q7}",
                                                                                 f"J5_{plan.I8}", f"J5_{plan.Q3}")}})
        keep = core.gold, core.stored_preds, core.TRAIN_PIN
        try:
            core.gold = lambda stage: gold
            core.stored_preds = lambda stage, model: dict(a)
            pl = jobs.j0_plan(ctx, 0.5)
            check("e2e: j0_plan writes the night-1 jobs, J7 mode and the J6 items",
                  pl["pv_mode"] == "J7" and pl["jobs"][0] == "J0" and "RD1" in pl["jobs"]
                  and pl["j5_backbones"] == [plan.Q7, plan.I8, plan.Q3])
            check("e2e: H1 items = eligible I8 items with H > 448 (H = 448 left out; ineligible left out)",
                  pl["j6_items"] == [q for q in ids if q not in ("0", "1", "2", "3", "38", "39")])
            for b in (plan.Q7, plan.I8):
                W("J4", f"j4_dhalf_{b}", half)
            jobs.record(ctx.out, "J4", "DONE")
            k = read.rd1(ctx)
            rd = json.loads((ctx.out / "RD1.json").read_text())
            check("e2e: R-d1' on 6.2's population (small image and ineligible items out), RR_m 26/18 -> NO_KILL",
                  k == "NO_KILL" and rd["backbones"][plan.Q7]["n_pop"] == n - 4 and rd["backbones"][plan.Q7]["diac_full"] == 18
                  and rd["backbones"][plan.Q7]["diac_half"] == 26 and rd["backbones"][plan.I8]["evaluable"])
            refused("e2e: R-d1' runs once", lambda: read.rd1(ctx))
            W("J2", "j2_loc", {q: '"bbox_2d": [100, 100, 300, 160]' for q in ids})
            for b in (plan.Q7, plan.I8, plan.Q3):
                W("J5", f"j5_v1_{b}", {q: (f"đây là Bán {int(q)}" if int(q) < 20 else "13") for q in ids
                                       if int(q) < 20 or int(q) >= 38})
            W("J6", "j6_h1", {q: "ban" for q in ids})
            W("J8", "j8_v4", {q: "bán" for q in ids if int(q) < 10})
            for nm in ("P70", "P07", "P77", "G28"):
                W("J7", f"j7_{nm}", a)
            W("R00", "j7_R00", {q: a[q] for q in ids[:8]})
            words = {f: [[[[0, 0], [9, 0], [9, 30], [0, 30]], "ban"]] for f in ctx.sizes}
            jobs.write_json(ctx.out / "J3" / "j3_bocr.json", {"words": words, "crops": {q: "ban" for q in ids}})
            for j in ("J2", "J3", "J5", "J6", "J7", "J8"):
                jobs.record(ctx.out, j, "DONE")
            tr = t / "train.json"
            tr.write_text(json.dumps({"annotations": [{"answers": ["bàn"]}] * 3}))
            core.TRAIN_PIN = core.sha(tr)
            refused("e2e: the decision refuses before night 2 has finished", lambda: read.decide(ctx, tr))
            jobs.write_json(ctx.out / "night2_end.json", {"utc": "x"})
            d = read.decide(ctx, tr)
            check("e2e: TONE-FIX GO, mechanism not identified (V1 +50 points on all three; no eraser; KILL-F no)",
                  d["TONE-FIX"]["outcome"] == "GO, mechanism not identified" and d["v1"][plan.Q7]["net"] == 20
                  and d["pfreq"][plan.Q7]["net"] == -18 and d["h1"]["h1"]["net"] == -18
                  and d["h1"]["v1_on_h1"]["net"] == 16 and d["bocr_diff"][plan.Q7][0] > 0)
            check("e2e: PV with every phase equal to P00 -> K1 kill, worded as registered",
                  d["PHASE-VOTE"]["outcome"] == "KILL" and "phase effect not detected over all items"
                  in d["PHASE-VOTE"]["why"][0])
            check("e2e: MARK-PROBE NOT RUN; labels present; crop counts", d["MARK-PROBE"]["outcome"] == "NOT RUN"
                  and "T-F5 qwen25vl_7b" in d["labels"] and d["crop_counts"][plan.Q7]["re_read"] == 22
                  and d["v1"][plan.Q7]["broken"] == 0 and d["u1_descriptive"][plan.Q7]["broken"] == 0)
            refused("e2e: the decision is written once", lambda: read.decide(ctx, tr))
            (ctx.out / "decision.json").unlink()
            jobs.record(ctx.out, "J6", "CAP_STOP")
            d = read.decide(ctx, tr)
            check("e2e: a capped H1 job is not read -> eraser NOT_ASSESSABLE -> NEEDS-PI",
                  d["h1"] == plan.NA and d["TONE-FIX"]["outcome"] == "NEEDS-PI")
            (ctx.out / "decision.json").unlink()
            jobs.record(ctx.out, "J2", "CAP_STOP")
            d = read.decide(ctx, tr)
            check("e2e: no LOC boxes (J2 not DONE) -> PV not assessable -> HOLD", d["PHASE-VOTE"]["outcome"] == "HOLD")
            (ctx.out / "decision.json").unlink()
            ctx.m = {**ctx.m, "spanlock_distinct": "text"}
            refused("e2e: a manifest changed outside mp after the first night is refused", lambda: read.decide(ctx, tr))
        finally:
            core.gold, core.stored_preds, core.TRAIN_PIN = keep


@test
def t_loc_convention():
    """CC-546 B29: the synthetic LOC check passes a box in the resized frame and fails 0-1000 or original pixels."""
    import types

    p = "Locate {q}"
    ctx = types.SimpleNamespace(ids=["1"], item=lambda q: (q, "x.jpg", "s"),
                                m={"bocr_smoke": {"smoke_font": "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"},
                                   "loc": {"prompt_text": p, "prompt_sha256": hashlib.sha256(p.encode()).hexdigest(),
                                           "coord_convention": "abs_resized", "multi_box_rule": "first"}})
    seen = {}

    def lg_of(kx, ky):
        def lg(sl, texts, hooks=None):
            img = hooks[0](None)
            seen["size"] = img.size
            from PIL import ImageDraw, ImageFont
            tb = ImageDraw.Draw(img).textbbox(jobs.LOC_SYN_XY, jobs.LOC_SYN_WORD,
                                              font=ImageFont.truetype(ctx.m["bocr_smoke"]["smoke_font"], 120))
            return [('"bbox_2d": [%d, %d, %d, %d]' % (tb[0] * kx, tb[1] * ky, tb[2] * kx, tb[3] * ky), 20, False)]
        return lg

    ok = jobs.loc_convention_check(ctx, lg_of(1428 / 2800, 700 / 1400))
    n1000 = jobs.loc_convention_check(ctx, lg_of(1000 / 2800, 1000 / 1400))
    orig = jobs.loc_convention_check(ctx, lg_of(1, 1))
    check("LOC convention: resized-frame box passes (IoU >= 0.9) on the 2800 x 1400 canvas",
          seen["size"] == (2800, 1400) and ok["iou"] >= 0.9)
    check("LOC convention: 0-1000 or original-pixel boxes fail (IoU < 0.5)", (n1000["iou"] or 0) < 0.5 and (orig["iou"] or 0) < 0.5)


def main() -> None:
    for fn in TESTS:
        fn()
    print("\n".join("PASS " + n for n in PASSED))
    print(f"tone self-tests ok: {len(PASSED)} checks in {len(TESTS)} groups")


if __name__ == "__main__":
    main()
