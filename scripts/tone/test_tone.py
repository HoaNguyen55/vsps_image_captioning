"""Synthetic self-tests of the tone pilot code (no model, no real data, no network).

    TONE_STAGE=<staged folder with l1a/ l1b/ (pinned code)> VSPS_REPO=<repo with scripts/lb/decode_hf_vlm.py>
    HF_HUB_OFFLINE=1 python -I -B tone/test_tone.py        exit 0 iff every test passes

The staged folder supplies only the pinned l1a.py / l1b.py code (sha-checked); no staged data file is read. The
network is closed (socket connect raises) and the pinned model loader is replaced by a raising fake before any
test runs, so no test can reach the network or a real model."""
from __future__ import annotations

import hashlib
import json
import math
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
    check("C05 a crop with a side below 28 even at s = 4 is unusable (O-09 pilot rule)",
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
        g3 = jobs.make_gen(D, proc, net, 48, t, jobs.f0_extra(plan.I8))
        type(proc).calls.clear()
        g3(items[:1], ["a"])
        check("CC-551 I8 at F0 settings asks for one tile at call time (crop_to_patches False reaches the call)",
              type(proc).calls[0][2].get("crop_to_patches") is False and jobs.f0_extra(plan.Q7) == {}
              and jobs.f0_extra(plan.G4) == {})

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


PLAIN = (dict, list, tuple, str, int, float, bool, type(None))


def _not_plain(x, at="$"):
    """Path of the first value whose exact type is not a plain JSON type (keys included), or None."""
    if type(x) not in PLAIN:
        return f"{at}: {type(x).__module__}.{type(x).__name__}"
    if type(x) is dict:
        for k, v in x.items():
            bad = (f"{at} key {k!r}" if type(k) is not str else None) or _not_plain(v, f"{at}.{k}")
            if bad:
                return bad
    if type(x) in (list, tuple):
        for i, v in enumerate(x):
            bad = _not_plain(v, f"{at}[{i}]")
            if bad:
                return bad
    return None


@test
def t_cc555():
    """CC-555: R-d1' crashed at json.dumps on a numpy bool (RR_m <= RR_b with RR_b a numpy float, reached only when
    the full condition has base errors). The read is fed the host path's inputs and written by write_json."""
    import numpy as np

    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as td:
        t = Path(td)
        g, pop, f, h = _dhalf_table(70, 80, 10, 30)  # base errors in full (b_full > 0): RR_b is a number
        r = core.dhalf_read(L1A, g, pop, f, h, [int(q) % 200 for q in pop], rng(200, 300))
        check("CC-555 dhalf_read with b_full > 0 gives plain Python types (RR_b and its comparison included)",
              r["RR_b"] == 3.0 and r["RR_m_le_RR_b_descriptive"] is True and _not_plain(r) is None)
        res = {"schema": "vsps.tone_rd1.v1", "kill_f": core.kill_f({"a": r, "b": r}), "backbones": {"a": r, "b": r}}
        jobs.write_json(t / "RD1.json", res)
        check("CC-555 that R-d1' body is written by write_json and reads back equal",
              json.loads((t / "RD1.json").read_text(encoding="utf-8")) == res)
        r0 = np.array([1.0, 0, 1, 1]), np.array([1.0, 1, 1, 0])
        s = core.arm_stats(L1A, {q: "correct" if v else "diac" for q, v in zip("abcd", r0[0])},
                           {q: "correct" if v else "diac" for q, v in zip("abcd", r0[1])}, {}, list("abcd"),
                           [0, 1, 2, 3], rng(4, 50))
        check("CC-555 arm_stats gives plain Python types", _not_plain(s) is None and s["em"] == 0.75)
        body = {"b": np.bool_(True), "i": np.int64(7), "f": np.float32(0.5), "g": np.float64(0.1)}
        jobs.write_json(t / "np.json", body)
        back = json.loads((t / "np.json").read_text(encoding="utf-8"))
        check("CC-555 write_json writes numpy scalars as their exact values",
              back == {"b": True, "i": 7, "f": 0.5, "g": 0.1} and type(back["b"]) is bool and type(back["i"]) is int)
        def raises(fn):
            try:
                fn()
            except TypeError:
                return True
            return False
        check("CC-555 write_json still raises on an array and on any other object, and leaves no file",
              raises(lambda: jobs.write_json(t / "a.json", {"x": np.zeros(2)}))
              and raises(lambda: jobs.write_json(t / "o.json", {"x": {1}}))
              and not any(t.glob("a.json*")) and not any(t.glob("o.json*")))


@test
def t_w8_units():
    """CC-546 W8: judge mutants J12 and J19."""
    g, pop, f, h = _dhalf_table(70, 80, 10, 11)
    r = core.dhalf_read(L1A, g, pop, f, h, [int(q) % 200 for q in pop], rng(200, 300))
    check("W8 (d1') evaluable needs the CI lower bound > 0, not the point estimate (b +1 item, lo = 0)",
          r["b_diff"] > 0 and not r["b_diff_lo"] > 0 and not r["evaluable"])
    fl = core.pv_flags(L1A, {"P00": "bán", "P70": "bán", "P07": "bán", "P77": "bàn", "G28": "bán"}, "P77")
    check("W8 F28 compares P00 with G28 (not with the 7-px pass)", fl["F7"] == 1 and fl["F28"] == 0)
    jobs.free_cuda()
    PASSED.append("W9 the CUDA cache release after a failed smoke runs without a GPU (call site in job_j0: by reading)")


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


# ------------------------------------------------------------------------------------------------ B-OCR adapters (CC-546 W2)
class FakeOCR:
    """Stands in for paddleocr.PaddleOCR / TextDetection and vietocr's Predictor: records its arguments."""
    made: list = []
    inputs: list = []

    def __init__(self, *a, **kw):
        self.a, self.kw = a, kw
        FakeOCR.made.append(self)

    def predict(self, x):
        FakeOCR.inputs.append(x)
        return [{"rec_polys": [[[0, 0], [9, 0], [9, 5], [0, 5]], [[0, 20], [9, 20], [9, 30], [0, 30]]],
                 "rec_texts": ["Phở ", "bò"], "dt_polys": [[[40, 51], [60, 51], [60, 70], [40, 70]],
                                                                 [[0, 2], [30, 2], [30, 9], [0, 9]],
                                                                 [[5, 5], [5, 5], [5, 5], [5, 5]],
                                                                 [[0, 50], [30, 50], [30, 70], [0, 70]]]}]

    def predict_batch(self, imgs):
        return [f"w{im.size[0]}" for im in imgs]


def load_adapter(name: str):
    """bocr/<name>/adapter.py by path, with the fake OCR packages installed first (no OCR package is imported)."""
    import importlib.util
    import types

    fake = types.ModuleType("paddleocr")
    fake.PaddleOCR = fake.TextDetection = FakeOCR
    vt = types.ModuleType("vietocr.tool.predictor")
    vt.Predictor = FakeOCR
    sys.modules.update({"paddleocr": fake, "vietocr": types.ModuleType("vietocr"),
                        "vietocr.tool": types.ModuleType("vietocr.tool"), "vietocr.tool.predictor": vt})
    spec = importlib.util.spec_from_file_location(f"t_bocr_{name}", HERE / "bocr" / name / "adapter.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def weights_dir(t: Path, names) -> Path:
    w = t / "venv" / "bocr_weights"
    for n in names:
        (w / n).parent.mkdir(parents=True, exist_ok=True)
        (w / n).write_bytes(n.encode())
    (w / "SHA256SUMS").write_text("".join(f"{core.sha(w / n)}  {n}\n" for n in names), encoding="utf-8")
    return w


@test
def t_bocr_adapters():
    pa, va = load_adapter("paddleocr_vi"), load_adapter("vietocr")
    fw = jobs.load_by_path("t_fetch_weights", HERE / "bocr" / "fetch_weights.py", core.sha(HERE / "bocr" / "fetch_weights.py"))
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        w = weights_dir(t, pa.WEIGHT_FILES)
        pins = {n: core.sha(w / n) for n in pa.WEIGHT_FILES}
        check("B-OCR weights: SHA256SUMS listing exactly the files, all matching, passes (returns its sha256)",
              pa.check_weights(w, pa.WEIGHT_FILES, pins) == core.sha(w / "SHA256SUMS"))
        refused("B-OCR weights: a pin that differs from SHA256SUMS is refused",
                lambda: pa.check_weights(w, pa.WEIGHT_FILES, {**pins, pa.WEIGHT_FILES[1]: "0" * 64}))
        refused("B-OCR weights: a missing or extra file name is refused",
                lambda: pa.check_weights(w, pa.WEIGHT_FILES[:-1], {}))
        (w / pa.WEIGHT_FILES[0]).write_bytes(b"changed")
        refused("B-OCR weights: a changed file is refused", lambda: pa.check_weights(w, pa.WEIGHT_FILES, {}))
        (w / "SHA256SUMS").unlink()
        refused("B-OCR weights: no SHA256SUMS (weights not fetched) is refused, nothing is downloaded",
                lambda: pa.check_weights(w, pa.WEIGHT_FILES, {}))
        FakeOCR.made.clear()
        pa.load(w)
        kw = FakeOCR.made[-1].kw
        check("B-OCR PaddleOCR: local model dirs of PP-OCRv6 medium det + rec, GPU 0, no orientation or unwarping models",
              kw["text_detection_model_dir"] == str(w / pa.DET) and kw["text_recognition_model_dir"] == str(w / pa.REC)
              and kw["text_detection_model_name"] == "PP-OCRv6_medium_det" and kw["device"] == "gpu:0"
              and kw["text_recognition_model_name"] == "PP-OCRv6_medium_rec" and kw["use_textline_orientation"] is False
              and kw["use_doc_orientation_classify"] is False and kw["use_doc_unwarping"] is False
              and kw["text_det_limit_type"] == "min" and kw["text_det_limit_side_len"] == 64)
        from PIL import Image

        im = Image.new("RGB", (16, 8), (255, 0, 0))  # red: BGR puts 255 last
        exif = Image.Exif()
        exif[0x0112] = 6  # EXIF orientation "rotate 90": PIL keeps the stored frame, as the decoders do
        im.save(t / "a.jpg", exif=exif.tobytes(), quality=100)
        im.save(t / "c.png")
        A, C = str(t / "a.jpg"), str(t / "c.png")
        FakeOCR.inputs.clear()
        res = pa.answer({"words": [A], "read": {"7": C}}, lambda p: pa.lines(FakeOCR(), p))
        check("B-OCR PaddleOCR: words = every box with its quad and NFC text; read joins box texts by one space, in order",
              res == {"words": {A: [[[[0, 0], [9, 0], [9, 5], [0, 5]], "Phở "], [[[0, 20], [9, 20], [9, 30], [0, 30]], "bò"]]},
                      "read": {"7": "Phở bò"}})
        x = FakeOCR.inputs[0]
        check("B-OCR adapter: PaddleX gets a PIL-decoded BGR array in the stored frame (no EXIF rotation), not the path",
              not isinstance(x, str) and x.shape == (8, 16, 3) and x[4, 8].tolist()[2] > 200 and x[4, 8].tolist()[0] < 60)
        check("B-OCR PaddleOCR: box order as PaddleX SortQuadBoxes (top to bottom; within 10 px, left to right)",
              [q[0] for q in pa.sort_quads([[[50, 0]] * 4, [[0, 30]] * 4, [[0, 4]] * 4])] == [[0, 4], [50, 0], [0, 30]])
        w = weights_dir(t / "e2e", pa.WEIGHT_FILES)
        (t / "TASKS.json").write_text(json.dumps({"words": [A], "read": {"7": C}}), encoding="utf-8")
        argv = ["adapter.py", str(t / "TASKS.json"), str(t / "OUT.json")]
        pa.venv_dir = lambda: w.parent
        os.environ["HF_HUB_OFFLINE"] = "0"
        refused("B-OCR adapter: refused without HF_HUB_OFFLINE=1",
                lambda: pa.serve(argv, pa.WEIGHT_FILES, {}, lambda _w: FakeOCR(), pa.lines))
        os.environ["HF_HUB_OFFLINE"] = "1"
        seen_at_load = {}

        def load_fn(_w):
            try:
                socket.create_connection(("192.0.2.1", 80))
            except OSError as e:
                seen_at_load["net"] = "B-OCR adapter" in str(e)
            seen_at_load["env"] = (os.environ.get("PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK"),
                                   os.environ.get("PADDLE_PDX_CACHE_HOME") == str(w.parent / "bocr_cache"))
            return FakeOCR()

        try:
            pa.serve(argv, pa.WEIGHT_FILES, {}, load_fn, pa.lines)
            closed = False
            try:
                socket.create_connection(("192.0.2.1", 80))
            except OSError as e:
                closed = "B-OCR adapter" in str(e)
        finally:
            socket.socket.connect = socket.socket.connect_ex = socket.create_connection = _no_net
        out = json.loads((t / "OUT.json").read_text(encoding="utf-8"))
        check("B-OCR adapter: TASKS.json in, OUT.json answers every task; the network is closed before any OCR import",
              set(out["words"]) == {A} and set(out["read"]) == {"7"} and closed
              and seen_at_load == {"net": True, "env": ("True", True)})
        for f, body in (("base.yml", "vocab: 'aăâbcdđ'\ndevice: cuda:0\npredictor:\n  beamsearch: false\n"
                                     "weights: https://x/y.pth\ncnn:\n  pretrained: true\n"),
                        ("vgg-transformer.yml", "backbone: vgg19_bn\ncnn:\n  pretrained: true\n  hidden: 256\n"
                                                "weights: https://x/z.pth\n")):
            (w / "vietocr").mkdir(exist_ok=True)
            (w / "vietocr" / f).write_text(body, encoding="utf-8")
        c = va.config(w)
        check("B-OCR VietOCR: configs from local files, VGG built without pretrained download, local weights, CPU",
              c["cnn"] == {"pretrained": False, "hidden": 256} and c["weights"] == str(w / "vietocr/vgg_transformer.pth")
              and c["device"] == "cpu" and c["backbone"] == "vgg19_bn" and c["vocab"] == "aăâbcdđ"
              and not c["predictor"]["beamsearch"])
        from PIL import Image

        Image.new("RGB", (64, 64), (255, 0, 0)).save(t / "img.png")
        got = va.lines((FakeOCR(), FakeOCR()), str(t / "img.png"))
        x = FakeOCR.inputs[-1]
        check("B-OCR VietOCR: the detector gets the PIL image as a BGR array", not isinstance(x, str)
              and x.shape == (64, 64, 3) and x[0, 0].tolist() == [0, 0, 255])
        check("B-OCR VietOCR: candidate 1's detector boxes, sorted; VietOCR reads each clipped box; an empty box reads ''",
              got == [[[[0, 2], [30, 2], [30, 9], [0, 9]], "w30"], [[[5, 5], [5, 5], [5, 5], [5, 5]], ""],
                      [[[0, 50], [30, 50], [30, 70], [0, 70]], "w30"], [[[40, 51], [60, 51], [60, 70], [40, 70]], "w20"]])
    check("B-OCR VietOCR: detector = candidate 1's adapter at its pinned sha; weights = detector + VietOCR files",
          va.P.DET == "PP-OCRv6_medium_det" and va.DET_ADAPTER_SHA == core.sha(HERE / "bocr/paddleocr_vi/adapter.py")
          and set(va.WEIGHT_FILES) == {f"PP-OCRv6_medium_det/{f}" for f in pa.MODEL_FILES}
          | {"vietocr/base.yml", "vietocr/vgg-transformer.yml", "vietocr/vgg_transformer.pth"})
    va.DET_ADAPTER_SHA = "0" * 64
    refused("B-OCR VietOCR: a detector adapter that differs from its pin is refused", va.det_adapter)
    plan_names = {c: {n for n, *_r in fw.PLAN[c]} for c in fw.PLAN}
    pinned = {n: d for c in fw.PLAN for n, _u, _s, k, d in fw.PLAN[c] if k == "sha256"}
    check("B-OCR fetch: each candidate's fetched files are exactly its adapter's, with the same sha256 pins",
          plan_names == {"paddleocr_vi": set(pa.WEIGHT_FILES), "vietocr": set(va.WEIGHT_FILES)}
          and all(pinned[n] == d for n, d in {**pa.LFS_PINS, **va.CFG_PINS}.items()))
    import io

    class Resp(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *_a):
            return False

    body = b"weights"
    fw.urllib.request.urlopen = lambda req, timeout: Resp(body)
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        h = fw.fetch("m/w.bin", "https://h/w.bin", 7, "sha256", hashlib.sha256(body).hexdigest(), t)
        check("B-OCR fetch: a file matching its size and digest is written once checked",
              h == hashlib.sha256(body).hexdigest() and (t / "m/w.bin").read_bytes() == body)
        refused("B-OCR fetch: a digest that differs from its pin is refused",
                lambda: fw.fetch("m/x.bin", "https://h/x", 7, "blob", "0" * 40, t))
        refused("B-OCR fetch: a size that differs from its pin is refused",
                lambda: fw.fetch("m/y.bin", "https://h/y", 8, None, None, t))
        check("B-OCR fetch: nothing is written for a refused file", not (t / "m/x.bin").exists())
    check("B-OCR fetch: git blob sha1 for non-LFS files (empty blob e69de29b), sha256 for LFS",
          fw.digest("blob", b"") == "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391"
          and fw.digest("sha256", b"") == hashlib.sha256(b"").hexdigest())
    reqs = {c: [x for x in (HERE / "bocr" / c / "requirements.txt").read_text(encoding="utf-8").splitlines()
                if x and x[0].isalnum()] for c in ("paddleocr_vi", "vietocr")}
    check("B-OCR requirements: every package pinned == with hashes; the candidates' own versions",
          all(" \\" in x and "==" in x for r in reqs.values() for x in r)
          and {"paddlepaddle-gpu==3.3.1 \\", "paddleocr==3.7.0 \\", "paddlex==3.7.2 \\"} <= set(reqs["paddleocr_vi"])
          and {"vietocr==0.3.13 \\", "torch==2.7.1+cpu \\", "paddlepaddle-gpu==3.3.1 \\"} <= set(reqs["vietocr"]))


@test
def t_bocr_smoke_order():
    """B05 through jobs.bocr_smoke: every candidate in the manifest's order is tried and recorded; nothing chooses."""
    m = json.loads(json.dumps(json.loads((HERE / "run_manifest.template.json").read_text(encoding="utf-8")))
                   .replace('"<slot', '"filled<'))
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        specs = []
        for name, text in (("paddleocr_vi", "Pho bo tai dac biet"), ("vietocr", "Phở bò tái đặc biệt")):
            ad = t / f"{name}.py"
            ad.write_text("import json, sys\nt = json.load(open(sys.argv[1]))\njson.dump({'words': {}, 'read': "
                          f"{{k: {text!r} for k in t['read']}}}}, open(sys.argv[2], 'w'))\n", encoding="utf-8")
            specs.append({"name": name, "python": sys.executable, "path": str(ad), "sha256": core.sha(ad)})
        specs.append({"name": "vintext_abcnet_d", "python": "not used", "path": "not used", "sha256": "not used"})
        m["bocr_smoke"] = {"candidates": specs, "smoke_font": "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                           "smoke_text": "Phở bò tái đặc biệt"}
        jobs.bocr_smoke(m, t / "o")
        r = json.loads((t / "o/records/bocr_smoke.json").read_text(encoding="utf-8"))
    check("B-OCR smoke: B05 order recorded; a misread, an exact read and a candidate not used",
          r["order"] == ["paddleocr_vi", "vietocr", "vintext_abcnet_d"]
          and [(x["runs"], x.get("read_equals_line")) for x in r["results"]] == [(True, False), (True, True), (False, None)])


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
    ok2 = {plan.Q7: {"pass": True}, plan.I8: {"pass": True}}
    check("C16 I8's J4' always, right after J0 (CC-551); Q7's J4' only if its J0 check failed; J1 only with G4",
          plan.night1_jobs(det, plan.Q3) == ["J0", "J4p_internvl3_8b", "J2", "J3", "J4", "RD1", "J5", "J6"]
          and plan.night1_jobs(ok2, plan.Q3) == ["J0", "J4p_internvl3_8b", "J2", "J3", "J4", "RD1", "J5", "J6"]
          and plan.night1_jobs({**ok2, plan.Q7: {"pass": False}}, plan.G4)
          == ["J0", "J4p_internvl3_8b", "J1", "J2", "J3", "J4", "J4p_qwen25vl_7b", "RD1", "J5", "J6"])
    check("C16 caps verbatim from section 7", plan.CAP_H["J0"] == 1.0 and plan.CAP_H["J3"] == 0.3
          and plan.CAP_H["J7p"] == 9.2 and plan.CAP_H["J4p_internvl3_8b"] == 1.9 and plan.NIGHT_CAP_H == 12.0)


@test
def t_c551_grid():
    """CC-551: J0's grid check through the processor wrapper: I8 one patch at F0 settings, 13 under H1."""
    import types

    class P:
        def __init__(self, n):
            self.n = n

        def apply_chat_template(self, *a, **kw):
            return {"pixel_values": types.SimpleNamespace(shape=(self.n, 3, 448, 448))}

    G = lambda n, extra: types.SimpleNamespace(proc=types.SimpleNamespace(_p=P(n), extra=dict(extra)))
    img = types.SimpleNamespace(height=4624, width=3468)
    jobs.grid_check(G(1, jobs.f0_extra(plan.I8)), plan.I8, img)
    jobs.grid_check(G(13, jobs.H1_EXTRA), plan.I8, img)
    check("CC-551 grid check: I8 one patch with crop_to_patches False, 13 under H1", True)
    refused("CC-551 grid check: 13 patches at F0 settings refuse (the night-1 fault)",
            lambda: jobs.grid_check(G(13, jobs.f0_extra(plan.I8)), plan.I8, img))
    refused("CC-551 grid check: one patch under H1 refuses", lambda: jobs.grid_check(G(1, jobs.H1_EXTRA), plan.I8, img))
    try:
        import transformers
    except ImportError:
        return
    if transformers.__version__ != PIN_TRANSFORMERS:
        print(f"SKIP CC-551 transformers {transformers.__version__} is not the pin {PIN_TRANSFORMERS} (laptop venv)")
        return
    from transformers.models.internvl.processing_internvl import InternVLProcessorKwargs as K

    check("CC-551 the pinned InternVLProcessor tiles by default at call time (the explicit False is load-bearing)",
          K._defaults["images_kwargs"].get("crop_to_patches") is True)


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
        import transformers
        from transformers.models.qwen2_vl import image_processing_qwen2_vl as qp
    except ImportError:
        return
    if transformers.__version__ != PIN_TRANSFORMERS:
        print(f"SKIP C17 transformers {transformers.__version__} is not the pin {PIN_TRANSFORMERS} (laptop venv)")
        return  # the host's pip freeze pins it (host_selftest.sh); J0 repeats the check on the staged sizes
    n = geom.check_smart_resize(qp.smart_resize, sizes, factor=28, min_pixels=geom.QWEN_MINP, max_pixels=geom.QWEN_MAXP)
    check("C17 equal to this environment's transformers smart_resize on synthetic sizes", n == len(sizes))


PIN_TRANSFORMERS = next(x.split("==")[1].split()[0] for x in (HERE / "requirements.txt").read_text().splitlines()
                        if x.startswith("transformers=="))


def _smart_resize_4576(height, width, factor=28, min_pixels=56 * 56, max_pixels=14 * 14 * 4 * 1280):
    """Stand-in: transformers 4.57.6 models/qwen2_vl/image_processing_qwen2_vl.py l.54-80 (wheel sha256 4c9e9de1,
    file sha256 7820a0fc), body transcribed verbatim (CC-550); 4.57.6 has no side-below-factor refusal."""
    if max(height, width) / min(height, width) > 200:
        raise ValueError(
            f"absolute aspect ratio must be smaller than 200, got {max(height, width) / min(height, width)}"
        )
    h_bar = round(height / factor) * factor
    w_bar = round(width / factor) * factor
    if h_bar * w_bar > max_pixels:
        beta = math.sqrt((height * width) / max_pixels)
        h_bar = max(factor, math.floor(height / beta / factor) * factor)
        w_bar = max(factor, math.floor(width / beta / factor) * factor)
    elif h_bar * w_bar < min_pixels:
        beta = math.sqrt(min_pixels / (height * width))
        h_bar = math.ceil(height * beta / factor) * factor
        w_bar = math.ceil(width * beta / factor) * factor
    return h_bar, w_bar


@test
def t_c17_pinned_source():
    """CC-550: geom.smart_resize equals 4.57.6's source on every size the pilot can produce, sides 1-27 included;
    O-09's pilot rule refuses a side below the loaded factor on the crop paths only; J0's processor_rule accepts a
    processor that follows 4.57.6 and refuses one that keeps 4.51.3's side minimum."""
    import types

    import numpy as np

    small = [(h, w) for h in range(1, 61) for w in (1, 5, 23, 27, 28, 29, 44, 300, 1000, 5000)]
    sizes = small + [(w, h) for h, w in small] + [(h, w) for h in (44, 300, 701, 2000, 4624) for w in (70, 999, 3468)]
    for f, mn, mx in ((28, geom.QWEN_MINP, geom.QWEN_MAXP), (32, geom.QWEN_MINP, geom.QWEN_MAXP), (28, 3136, 12845056)):
        n = geom.check_smart_resize(_smart_resize_4576, sizes, factor=f, min_pixels=mn, max_pixels=mx)
        check(f"C17 smart_resize equals the 4.57.6 source on {n} sizes (factor {f}, min {mn}, max {mx})",
              n == len(sizes))
    check("C17 a side below 28 is not refused by smart_resize (4.57.6)",
          geom.smart_resize(17, 23) == _smart_resize_4576(17, 23, 28, geom.QWEN_MINP, geom.QWEN_MAXP))
    q, q3 = geom.resized_fn("qwen25vl_7b"), geom.resized_fn("qwen3vl_8b", {"factor": 32, "min_pixels": geom.QWEN_MINP,
                                                                            "max_pixels": geom.QWEN_MAXP})
    check("O-09 pilot rule: a side below the factor is refused before the processor (Q7 28, Q3 32)",
          geom._size(q, 27, 100) is None and geom._size(q, 100, 27) is None and geom._size(q3, 31, 100) is None
          and q(28, 100) == geom.smart_resize(28, 100) and q3(32, 100) == geom.smart_resize(32, 100, 32))
    check("O-09 pilot rule off for the processor's own rule (pilot=False) and for I8 / G4",
          geom.resized_fn("qwen25vl_7b", pilot=False)(27, 100) == _smart_resize_4576(27, 100, 28, geom.QWEN_MINP,
                                                                                       geom.QWEN_MAXP)
          and geom.resized_fn("internvl3_8b")(5, 5) == (448, 448) and geom.resized_fn("gemma3_4b")(5, 5) == (896, 896))

    def gen_of(fn):
        class IP:
            patch_size, merge_size, min_pixels, max_pixels = 14, 2, geom.QWEN_MINP, geom.QWEN_MAXP

            def __call__(self, images, return_tensors=None, **_k):
                h, w = fn(images[0].height, images[0].width, 28, self.min_pixels, self.max_pixels)
                return {"image_grid_thw": np.array([[1, h // 14, w // 14]])}
        return types.SimpleNamespace(proc=types.SimpleNamespace(_p=types.SimpleNamespace(image_processor=IP()), extra={}))

    def old_451(h, w, factor, mn, mx):
        if h < factor or w < factor:
            raise ValueError("4.51.3 side minimum")
        return _smart_resize_4576(h, w, factor, mn, mx)

    check("J0 processor_rule accepts a processor that follows 4.57.6 on PROBE_SIZES (27 x 100, 20 x 300 included)",
          jobs.processor_rule(gen_of(_smart_resize_4576), plan.Q7) == {"factor": 28, "min_pixels": geom.QWEN_MINP,
                                                                       "max_pixels": geom.QWEN_MAXP, "patch": 14})
    refused("J0 processor_rule refuses a processor with 4.51.3's side minimum",
            lambda: jobs.processor_rule(gen_of(old_451), plan.Q7))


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
    r8 = core.tf5_range(4.93)
    check("C20 T-F5 labels", core.tf5_label(plan.Q7, 1.0, 46, 4585) == "B_CARRIES_GAIN"
          and core.tf5_label(plan.I8, 0.5, 23, 4585, r8) == "BELOW" and core.tf5_label(plan.I8, 1.0, 46, 4585, r8)
          == "INSIDE" and core.tf5_label(plan.Q7, 0.2, 9, 4585) == "INSIDE"
          and core.tf5_label(plan.I8, 1.0, 46, 4585) == "NO_PREDICTION")
    check("CC-551 T-F5 range = ceiling x (0.3 x 0.5, 0.7 x 0.8): the registered ranges come back",
          r8 == (0.74, 2.76) and core.tf5_range(0.85) == (0.13, 0.48) and core.tf5_range(0.89) == (0.13, 0.50))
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
def t_cc548():
    """CC-548: J3's cap from J0's measured speed (R4); the B-OCR adapter dies with its job process (R5)."""
    import signal
    import subprocess
    import time
    import types

    def p(h3, tot):
        return {"jobs": {"J3": h3}, "total": tot}

    def alive(pid):
        try:
            return Path(f"/proc/{pid}/status").read_text().split("State:")[1].split()[0] not in ("Z", "X")
        except (FileNotFoundError, IndexError):
            return False

    check("CC-548 J3 cap: 1.5 x J0's projected J3 hours", abs(plan.j3_cap_h(p(1.0, 9.0)) - 1.5) < 1e-9)
    check("CC-548 J3 cap: never above the night's slack after the other jobs", abs(plan.j3_cap_h(p(1.0, 11.8)) - 1.2) < 1e-9)
    check("CC-548 J3 cap: never below the registered 0.3 h",
          plan.j3_cap_h(p(0.1, 9.0)) == 0.3 and plan.j3_cap_h(p(1.0, 12.9)) == 0.3)
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        a = types.SimpleNamespace(out=t, manifest=t / "m.json", stage=t, repo=t, n=1)
        jobs.record(t, "J2", "DONE")
        jobs.write_json(t / "plan.json", {"drop": {"projection": p(1.0, 9.0)}})
        seen, keep = [], subprocess.run
        subprocess.run = lambda cmd, env, **kw: seen.append(kw.get("timeout")) or types.SimpleNamespace(returncode=0)
        try:
            jobs.run_job(a, "J3")
        finally:
            subprocess.run = keep
        check("CC-548 run_job gives J3 the cap of plan.json's projection", abs(seen[-1] - 1.5 * 3600) < 1e-6)
        ad = t / "sleeper.py"
        ad.write_text("import os, sys, time\nopen(sys.argv[1] + '.pid', 'w').write(str(os.getpid()))\ntime.sleep(60)\n")
        spec = {"python": sys.executable, "path": str(ad), "sha256": core.sha(ad)}
        code = ("import json, sys; from pathlib import Path; sys.path.insert(0, sys.argv[1]); from tone import jobs; "
                "jobs.bocr_call(json.loads(sys.argv[2]), {'words': [], 'read': {}}, Path(sys.argv[3]))")
        job = subprocess.Popen([sys.executable, "-I", "-B", "-c", code, str(HERE.parent), json.dumps(spec), str(t / "w")])
        pidf = t / "w" / "bocr_tasks.json.pid"
        for _ in range(300):
            if pidf.exists() and pidf.read_text():
                break
            time.sleep(0.1)
        pid = int(pidf.read_text())
        job.send_signal(signal.SIGKILL)
        job.wait()
        for _ in range(50):
            if not alive(pid):
                break
            time.sleep(0.1)
        gone = not alive(pid)
        if not gone:
            os.kill(pid, signal.SIGKILL)
        check("CC-548 the B-OCR adapter dies when its job process is killed (cap stop)", gone)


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
            jobs.record(t, jobs.J4P_I8, "DONE")  # J6 needs I8's F0' (CC-551)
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
            k = len(seen)
            check("CC-551 H1 (J6) without I8's F0' DONE is SKIPPED and never started",
                  jobs.run_job(b, "J6") == "SKIPPED" and plan.stopped_status(t2, "J6") == "SKIPPED" and len(seen) == k)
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


@test
def t_night_loop():
    """CC-546 W8: night() itself (B07-B10, J22) with fake jobs: lock, decide slots at night 1, plan once, end mark,
    the break on KILL-F, and night 2 (also after KILL-F)."""
    import types

    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        m = filled_manifest()
        (t / "m.json").write_text(json.dumps(m), encoding="utf-8")
        calls, plans = [], []
        rd1_result = {"v": "NO_KILL"}

        class FakeCtx:
            def __init__(self, manifest, stage, repo, out):
                self.out, self.third = out, plan.Q3

            def env(self):
                return {"gpu": m["machine"]["gpu_name"], "packages": {}, "cuda": "x"}

        def fake_run_job(a, job, backbone=None):
            calls.append((a.n, job))
            if plan.stopped_status(a.out, job) is None:
                jobs.record(a.out, job, "DONE")
            return plan.stopped_status(a.out, job)

        def fake_plan(ctx, j0_h):
            plans.append(j0_h)
            p = {"jobs": ["J0", "J2", "J3", "J4", "RD1", "J5", "J6"], "j5_night2": [], "pv_mode": "J7p"}
            jobs.write_json(ctx.out / "plan.json", p)
            return p

        def fake_rd1(ctx):
            jobs.write_json(ctx.out / "RD1.json", {"kill_f": rd1_result["v"]})
            return rd1_result["v"]

        keep = jobs.Ctx, jobs.run_job, jobs.j0_plan, read.rd1
        jobs.Ctx, jobs.run_job, jobs.j0_plan, read.rd1 = FakeCtx, fake_run_job, fake_plan, fake_rd1
        try:
            A = lambda out, n: types.SimpleNamespace(out=out, manifest=t / "m.json", stage=t, repo=t, n=n)
            o = t / "o1"
            open_m = json.loads(json.dumps(m))
            open_m["train_answers"]["path"] = "<slot: staged train answers>"
            (t / "open.json").write_text(json.dumps(open_m), encoding="utf-8")
            refused("night loop: night 1 refuses while a decide-time slot is open, before any job",
                    lambda: jobs.night(types.SimpleNamespace(out=t / "o0", manifest=t / "open.json", stage=t, repo=t, n=1)))
            check("night loop: nothing ran on the refused night", calls == [])
            jobs.night(A(o, 1))
            check("night loop: night 1 locks the manifest, runs J0, I8's F0' (CC-551), then the plan in order (RD1 "
                  "read in place), ends with night1_end.json", (o / "manifest_lock.json").exists()
                  and (o / "night1_start.json").exists() and (o / "night1_end.json").exists()
                  and calls == [(1, j) for j in ("J0", "J4p_internvl3_8b", "J2", "J3", "J4", "J5", "J6")]
                  and len(plans) == 1)
            calls.clear()
            jobs.night(A(o, 1))
            check("night loop: a resumed night reads plan.json and RD1.json, never re-plans", len(plans) == 1
                  and calls == [(1, j) for j in ("J0", "J2", "J3", "J4", "J5", "J6")])
            calls.clear()
            jobs.night(A(o, 2))
            check("night loop: night 2 runs the planned phase-vote mode and J8, then writes night2_end.json",
                  calls == [(2, "J7p"), (2, "J8")] and (o / "night2_end.json").exists())
            jobs.write_json(o / "plan.json", {**json.loads((o / "plan.json").read_text()), "j5_night2": [plan.Q3]})
            (o / "night2_end.json").unlink()
            for j in ("J7p", "J8"):
                (o / "records" / f"{j}.json").unlink()
            calls.clear()
            jobs.night(A(o, 2))
            check("night loop: J5's third backbone moved to night 2 runs there as J5+n2, after the phase vote and J8",
                  calls == [(2, "J7p"), (2, "J8"), (2, "J5+n2")])
            k = t / "o2"
            rd1_result["v"] = "KILL_F"
            calls.clear()
            jobs.night(A(k, 1))
            check("night loop: KILL-F ends night 1 at RD1 (J5 and J6 never start), night1_end.json written",
                  calls == [(1, j) for j in ("J0", "J4p_internvl3_8b", "J2", "J3", "J4")]
                  and (k / "night1_end.json").exists())
            calls.clear()
            jobs.night(A(k, 2))
            check("night loop: night 2 after KILL-F runs no job (J9 not cleared) and still writes night2_end.json",
                  calls == [] and (k / "night2_end.json").exists())
            f = t / "o3"
            jobs.record(f, "J0", "DONE")
            jobs.write_json(f / "plan.json", {"jobs": ["J0", "J2", "J3"], "j5_night2": [], "pv_mode": "J7"})
            jobs.record(f, "J2", "FAULT")
            refused("night loop: a FAULT stops the night", lambda: jobs.night(A(f, 1)))
            check("night loop: a stopped night writes no end mark", not (f / "night1_end.json").exists())
            (t / "m.json").write_text(json.dumps({**m, "spanlock_distinct": "text"}), encoding="utf-8")
            refused("night loop: a manifest changed outside mp between nights is refused", lambda: jobs.night(A(o, 2)))
            (t / "m.json").write_text(json.dumps({**m, "machine": {**m["machine"], "gpu_name": "another"}}),
                                      encoding="utf-8")
            refused("night loop: another GPU than the manifest's is refused", lambda: jobs.night(A(t / "o4", 1)))
        finally:
            jobs.Ctx, jobs.run_job, jobs.j0_plan, read.rd1 = keep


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

            def stored(self, model):  # the real method (CC-551: I8 from its F0')
                return jobs.Ctx.stored(self, model)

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
            core.stored_preds = lambda stage, model: dict(a) if model != plan.I8 else {q: "zzz" for q in ids}
            p0 = jobs.j0_plan(ctx, 0.5)
            check("CC-551 without I8's F0' DONE: no I8 in J5, no H1 items, and its first pass is refused",
                  p0["j5_backbones"] == [plan.Q7, plan.Q3] and p0["j6_items"] == [])
            refused("CC-551 Ctx.stored(I8) refuses before J4' I8 is DONE", lambda: ctx.stored(plan.I8))
            (ctx.out / "plan.json").unlink()
            W(jobs.J4P_I8, f"j4p_f0prime_{plan.I8}", a)
            jobs.record(ctx.out, jobs.J4P_I8, "DONE")
            pl = jobs.j0_plan(ctx, 0.5)
            check("e2e: j0_plan writes the night-1 jobs, J7 mode and the J6 items",
                  pl["pv_mode"] == "J7" and pl["jobs"][0] == "J0" and "RD1" in pl["jobs"]
                  and pl["j5_backbones"] == [plan.Q7, plan.I8, plan.Q3])
            check("e2e: H1 items = eligible I8 items with H > 448 (H = 448 left out; ineligible left out)",
                  pl["j6_items"] == [q for q in ids if q not in ("0", "1", "2", "3", "38", "39")])
            j0 = json.loads((ctx.out / "J0" / "j0.json").read_text(encoding="utf-8"))
            jobs.write_json(ctx.out / "J0" / "j0.json", {**j0, "det": {**j0["det"], plan.Q7: {"pass": False}}})
            pf = jobs.j0_plan(ctx, 0.5)
            check("e2e: a failed Q7 determinism check selects J7' for night 2 and adds J4' for Q7",
                  pf["pv_mode"] == "J7p" and f"J4p_{plan.Q7}" in pf["jobs"] and pf["jobs"][1] == f"J4p_{plan.I8}")
            jobs.write_json(ctx.out / "J0" / "j0.json", j0)
            jobs.j0_plan(ctx, 0.5)
            for b in (plan.Q7, plan.I8):
                W("J4", f"j4_dhalf_{b}", half)
            jobs.record(ctx.out, "J4", "DONE")
            k = read.rd1(ctx)
            rd = json.loads((ctx.out / "RD1.json").read_text())
            check("e2e: R-d1' on 6.2's population (small image and ineligible items out), RR_m 26/18 -> NO_KILL",
                  k == "NO_KILL" and rd["backbones"][plan.Q7]["n_pop"] == n - 4 and rd["backbones"][plan.Q7]["diac_full"] == 18
                  and rd["backbones"][plan.Q7]["diac_half"] == 26 and rd["backbones"][plan.I8]["evaluable"])
            check("CC-551 R-d1' pairs I8 with its F0' (not the tiled L1-a file), even when J0's I8 check passes",
                  rd["backbones"][plan.I8]["full_source"] == "F0' (J4')" and rd["backbones"][plan.I8]["n_pop"] == n - 4
                  and rd["backbones"][plan.I8]["diac_full"] == 18)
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
            check("CC-555 decision.json body holds plain Python types only (no numpy scalar or array)",
                  _not_plain(d) is None)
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
            check("CC-551 decide: I8's T-F5 range comes from its F0'", "T-F5 I8 range from F0' (ceiling points, range)"
                  in d["labels"] and d["v1"][plan.I8]["net"] == 20)
            (ctx.out / "decision.json").unlink()
            jobs.record(ctx.out, jobs.J4P_I8, "CAP_STOP")
            d8 = read.decide(ctx, tr)
            check("CC-551 decide: a stopped J4' I8 makes I8's V1 NOT_ASSESSABLE (the tiled file is never read)",
                  d8["v1"][plan.I8] == plan.NA)
            (ctx.out / "decision.json").unlink()
            jobs.record(ctx.out, jobs.J4P_I8, "DONE")
            jobs.write_json(ctx.out / "decision.json", d)
            rh = geom.smart_resize(2000, 3000)
            W("J2", "j2_loc", {q: ('"bbox_2d": [100, 100, %d, 160]' % (rh[1] - 5) if q in ("4", "5")
                                   else '"bbox_2d": [100, 100, 300, 160]') for q in ids})
            dec = {q: ("13" if int(q) >= 38 else a[q]) for q in ids}  # J7' decodes P00; it differs on 38, 39
            for nm in ("P00", "P70", "P07", "P77", "G28", "R00"):
                W("J7p", f"j7p_{nm}", dec)
            jobs.record(ctx.out, "J7p", "DONE")
            rr = read.R(ctx)
            el = {q for q in ids if core.eligible(L1A, L1B, a[q])}
            pv = read.phasevote_inputs(ctx, rr, {"pv_mode": "J7p"}, "NO_KILL", dict(a), el, None)
            check("e2e: PV border rule: the two boxes within 28 resized px of the right edge leave the F7 / F28 set",
                  pv["n_away"] == len(el) - 2 and pv["n_border_or_no_box"] == 2)
            check("e2e: PV votes only on eligible items (ineligible items keep a; V-lock broken 0)",
                  pv["vlock"]["broken"] == 0 and pv["vlock"]["changed"] == 0)
            W("J2", "j2_loc", {q: '"bbox_2d": [100, 100, 300, 160]' for q in ids})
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
            v1q = json.loads((ctx.out / "J5" / f"j5_v1_{plan.Q7}.preds.json").read_text(encoding="utf-8"))["predictions"]
            W("J5", f"j5_v1_{plan.Q7}", {**v1q, "10": "bàn bán", "11": "bàn bán"})
            d = read.decide(ctx, tr)
            check("e2e: V1 reads through SPAN-LOCK (two distinct forms keep a); the unlocked read is descriptive only",
                  d["v1"][plan.Q7]["net"] == 18 and d["u1_descriptive"][plan.Q7]["net"] == 20)
            (ctx.out / "decision.json").unlink()
            (ctx.out / "RD1.json").rename(ctx.out / "RD1.kept")
            d = read.decide(ctx, tr)
            check("e2e: no RD1.json -> KILL-F NEEDS_PI -> TONE-FIX NEEDS-PI", d["kill_f"] == "NEEDS_PI"
                  and d["TONE-FIX"]["outcome"] == "NEEDS-PI")
            (ctx.out / "decision.json").unlink()
            jobs.record(ctx.out, "J4", "CAP_STOP")
            read.rd1(ctx)
            rd = json.loads((ctx.out / "RD1.json").read_text())
            check("e2e: a capped D-HALF job is not read: both backbones NOT_ASSESSABLE, KILL-F NEEDS_PI",
                  rd["kill_f"] == "NEEDS_PI" and all("not_assessable" in rd["backbones"][b] for b in (plan.Q7, plan.I8)))
            ctx.third = plan.G4
            d = read.decide(ctx, tr)
            check("CC-552 decide with G4 third and no J1 (SMOKE_FAIL): G4's V1 NOT_ASSESSABLE, no G4 label, no raise",
                  d["third_backbone"] == plan.G4 and d["v1"][plan.G4] == plan.NA and d["floor"][plan.G4] is None
                  and not any("G4" in k for k in d["labels"]))
            ctx.third = plan.Q3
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


@test
def t_cc552_j0():
    """CC-552: in job_j0 a failed smoke never leads to a speed run, an F0 re-decode or LOC's checks, an OOM in a J0
    speed run after a passed smoke marks that job type, and j0_plan projects no J1 / J5 for a backbone that cannot
    run (fake backbones: every Q7 / I8 call fails; G4's first call passes and its second is out of memory)."""
    import types

    import torch
    from PIL import Image

    calls = {}

    def make_gen(D, proc, net, n_new, folder, extra=None):
        def gen(sl, prompts, hooks=None, make_lp=None):
            k = calls[proc.model] = calls.get(proc.model, 0) + 1
            if proc.model == plan.G4 and k == 1:
                return [["a"] for _ in sl]
            if proc.model == plan.G4 and k == 2:
                raise torch.cuda.OutOfMemoryError("fake")
            raise ValueError("fake: this backbone cannot decode")
        gen.proc = types.SimpleNamespace(extra=extra or {}, _p=types.SimpleNamespace(
            image_processor=types.SimpleNamespace(resample=int(geom.pil_resample("bicubic")))))
        return gen

    def never(what):
        def f(*a, **k):
            raise AssertionError(f"{what} ran after a failed smoke")
        return f

    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "images").mkdir()
        Image.new("RGB", (30, 40)).save(t / "images" / "big.png")
        m = filled_manifest()
        ids = ["1", "2"]

        class Ctx:
            out, stage, third, D, l1a, l1b, sizes = t / "out", t, plan.G4, None, L1A, L1B, {"big.png": (40, 30)}

            def __init__(self):
                self.m, self.ids, self.file_of = m, ids, {q: "big.png" for q in ids}

            def item(self, q):
                return q, "images/big.png", "h"

            def items(self, qs):
                return [self.item(q) for q in qs]

            def question(self, q):
                return "x"

            def pil_size(self, q):
                return self.sizes[self.file_of[q]]

            def model(self, b):
                return {}, types.SimpleNamespace(model=b, tokenizer=None), types.SimpleNamespace(
                    generation_config=types.SimpleNamespace(eos_token_id=1))

            def stored(self, b):
                return {q: "a" for q in ids}

            def eligible(self, b):
                return list(ids)

        ctx = Ctx()
        q7 = {"factor": geom.QWEN_FACTOR, "min_pixels": geom.QWEN_MINP, "max_pixels": geom.QWEN_MAXP, "patch": 14}
        names = ("make_gen", "processor_checks", "processor_rule", "grid_check", "bocr_call", "bocr_tasks",
                 "loc_convention_check", "decode", "loc_prompt")
        keep = {k: getattr(jobs, k) for k in names}
        keep_mask = mask.token_bytes, mask.check_round_trip, mask.vocab_trie
        try:
            jobs.make_gen, jobs.processor_checks, jobs.grid_check = make_gen, lambda c: {}, lambda *a: None
            jobs.processor_rule = lambda gen, b: dict(q7) if b == plan.Q7 else {}
            jobs.bocr_tasks, jobs.bocr_call = lambda *a: ({}, {}), never("B-OCR (fake failure)")
            jobs.loc_convention_check, jobs.decode = never("LOC's convention check"), never("the F0 re-decode")
            jobs.loc_prompt = lambda c: "{q}"
            mask.token_bytes = mask.check_round_trip = mask.vocab_trie = lambda *a: None
            jobs.job_j0(ctx)
        finally:
            for k, v in keep.items():
                setattr(jobs, k, v)
            mask.token_bytes, mask.check_round_trip, mask.vocab_trie = keep_mask
        rec = json.loads((ctx.out / "J0" / "j0.json").read_text(encoding="utf-8"))
        check("CC-552 J0 ends after failed smokes on every Q7 / I8 job type and G4's J5 (no raise), with no speed "
              "for any job type whose smoke failed", rec["speed_s"] == {}
              and all(rec["smoke"][k].startswith("FAIL") for k in (f"J4_{plan.Q7}", f"J5_{plan.I8}", "J2", "J6",
                                                                     f"J5_{plan.G4}", "J3")))
        check("CC-552 an OOM in G4's J1 speed run after its passed smoke marks J1 (SMOKE_FAIL at run, NOT_ASSESSABLE)",
              rec["smoke"]["J1"] == "OOM in J0 speed" and calls[plan.G4] == 3)
        check("CC-552 no F0 re-decode after a failed J4' smoke: det pass False, marked not run, on Q7 and I8",
              all(rec["det"][b] == {"n": 0, "differ": None, "pass": False, "not_run": "J4p smoke failed"}
                  for b in (plan.Q7, plan.I8)) and "loc_convention" not in rec and rec["n_boxes50"] == 0)
        jobs.write_json(ctx.out / "J0" / "j0.json", {**rec, "det": {b: {"pass": True} for b in (plan.Q7, plan.I8)},
                                                    "speed_s": {f"J4_{plan.Q7}": 0.5, "J3": 0.1, f"F0_{plan.Q7}": 0.5,
                                                                f"J5_{plan.Q7}": 0.6, f"J5_{plan.G4}": 0.6}})
        p = jobs.j0_plan(ctx, 0.4)
        check("CC-552 j0_plan: G4 without a J1 speed projects no J1 and no J5 items; a missing J2 / J4 speed projects "
              "0 h", p["drop"]["counts"]["J5"] == len(ids) and p["drop"]["projection"]["jobs"]["J1"] == 0
              and p["drop"]["projection"]["jobs"]["J2"] == 0 and p["drop"]["projection"]["jobs"]["J4"] == 0
              and "J1" in p["jobs"] and p["j5_backbones"] == [plan.Q7, plan.G4])


def main() -> None:
    for fn in TESTS:
        fn()
    print("\n".join("PASS " + n for n in PASSED))
    print(f"tone self-tests ok: {len(PASSED)} checks in {len(TESTS)} groups")


if __name__ == "__main__":
    main()
