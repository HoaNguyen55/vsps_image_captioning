"""Tone pilot geometry (no model): C04 LOC parser and mapping, C05 crop and patch-relative scale, C08 phase shift by
pad-and-crop, C17 D-HALF targets, 6.2's information factor and the smart_resize check.

smart_resize below is the pinned transformers 4.57.6 Qwen2-VL rule (models/qwen2_vl/image_processing_qwen2_vl.py
l.54-80, file sha256 7820a0fc): no side minimum (4.51.3 refused a side below the factor; 4.57.6 does not, CC-550). It
is used only after check_smart_resize() has found it equal to the pinned processor's own function on every header
size (C17), and the loaded processor's image grid is compared with it again in J0 (jobs.processor_checks).
pilot_size is O-09's pilot rule (CC-546, restated by CC-550): a crop size with a side below the factor is not sent to
the processor; it applies to the crop paths only (resized_fn, pilot=True)."""
from __future__ import annotations

import math
import re

QWEN_MINP, QWEN_MAXP, QWEN_FACTOR = 262144, 1048576, 28
I8_TILE, G4_VIEW = 448, 896
PAD_V, PAD_H = 0.25, 0.10  # crop padding: 25% of box height above and below, 10% of box width left and right
MIN_BOX_PX, S_MAX = 56, 4  # crop scale: box height after the backbone's processor resize >= 56 px, 1 <= s <= 4
INFO_CUT = (3, 5)  # 6.2: information factor <= 0.6 on both sides


def pilot_size(h, w, factor=QWEN_FACTOR, min_pixels=QWEN_MINP, max_pixels=QWEN_MAXP):
    """O-09 pilot rule before the processor call: a side below factor is refused here (crop_scale then tries a larger
    s; none up to s = 4 -> unusable crop, the item keeps a, counted); otherwise the processor's own smart_resize."""
    if h < factor or w < factor:
        raise ValueError(f"pilot rule O-09: height {h} or width {w} below factor {factor}")
    return smart_resize(h, w, factor, min_pixels, max_pixels)


def smart_resize(h, w, factor=QWEN_FACTOR, min_pixels=QWEN_MINP, max_pixels=QWEN_MAXP):
    if max(h, w) / min(h, w) > 200:
        raise ValueError("absolute aspect ratio must be smaller than 200")
    hb, wb = round(h / factor) * factor, round(w / factor) * factor
    if hb * wb > max_pixels:
        beta = math.sqrt(h * w / max_pixels)
        hb, wb = max(factor, math.floor(h / beta / factor) * factor), max(factor, math.floor(w / beta / factor) * factor)
    elif hb * wb < min_pixels:
        beta = math.sqrt(min_pixels / (h * w))
        hb, wb = math.ceil(h * beta / factor) * factor, math.ceil(w * beta / factor) * factor
    return hb, wb


def check_smart_resize(ref, sizes, **kw) -> int:
    """C17: refuse unless ref(h, w, **kw) == smart_resize(h, w, **kw) on every size (ref = the pinned processor's
    smart_resize, imported on the host)."""
    def out(f, h, w):
        try:
            return tuple(f(h, w, **kw))
        except ValueError:
            return "refused"

    bad = [(h, w) for h, w in sizes if out(ref, h, w) != out(smart_resize, h, w)]
    if bad:
        raise SystemExit(f"smart_resize differs from the pinned processor source on {len(bad)} sizes, e.g. {bad[:3]}")
    return len(sizes)


def target(model: str, h: int, w: int) -> tuple[int, int]:
    """F0's processor target (resized H, W): Qwen smart_resize at L1-a's budget; I8 one 448 x 448 tile."""
    if model == "qwen25vl_7b":
        return smart_resize(h, w)
    if model == "internvl3_8b":
        return I8_TILE, I8_TILE
    raise SystemExit(f"D-HALF has no target rule for {model}")


def half_target(model: str, h: int, w: int) -> tuple[int, int]:
    """D-HALF input size: half of F0's processor target per side, rounded (exact: Qwen targets are multiples of 28)."""
    th, tw = target(model, h, w)
    return round(th / 2), round(tw / 2)


def info_factor_ok(model: str, h: int, w: int) -> bool:
    """6.2's read population: min(native, half target) / min(native, target) <= 0.6 on both sides (integers)."""
    (th, tw), (hh, hw) = target(model, h, w), half_target(model, h, w)
    return all(INFO_CUT[1] * min(n, x) <= INFO_CUT[0] * min(n, t) for n, x, t in ((h, hh, th), (w, hw, tw)))


def info_factor(model: str, h: int, w: int) -> tuple[float, float]:
    (th, tw), (hh, hw) = target(model, h, w), half_target(model, h, w)
    return min(h, hh) / min(h, th), min(w, hw) / min(w, tw)


# ------------------------------------------------------------------------------------------------ C04
_BOX = re.compile(r'"bbox_2d"\s*:\s*\[\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*,'
                  r'\s*(-?\d+(?:\.\d+)?)\s*\]')
CONVENTIONS = ("abs_resized", "norm1000")
MULTI = ("first", "none")


def parse_boxes(text: str) -> list[tuple[float, float, float, float]]:
    return [tuple(float(x) for x in m.groups()) for m in _BOX.finditer(text)]


def loc_box(text: str, convention: str, multi: str, hw: tuple[int, int], resized_hw: tuple[int, int]):
    """One box in original pixels (x1, y1, x2, y2), clipped, or None (no box). convention: abs_resized = absolute
    pixels of the processor's resized frame; norm1000 = 0-1000 normalised. multi: rule for two or more boxes."""
    if convention not in CONVENTIONS or multi not in MULTI:
        raise SystemExit(f"LOC convention {convention!r} / multi-box rule {multi!r} not registered")
    bx = parse_boxes(text)
    if not bx or (len(bx) > 1 and multi == "none"):
        return None
    x1, y1, x2, y2 = bx[0]
    h, w = hw
    sy, sx = (h / resized_hw[0], w / resized_hw[1]) if convention == "abs_resized" else (h / 1000, w / 1000)
    x1, x2 = sorted((min(max(x1 * sx, 0), w), min(max(x2 * sx, 0), w)))
    y1, y2 = sorted((min(max(y1 * sy, 0), h), min(max(y2 * sy, 0), h)))
    if x2 - x1 <= 0 or y2 - y1 <= 0:
        return None
    return x1, y1, x2, y2


# ------------------------------------------------------------------------------------------------ C05
def crop_rect(box, hw: tuple[int, int]):
    """Padded, clipped integer crop (left, top, right, bottom) of an original-pixel box; None for a degenerate box."""
    x1, y1, x2, y2 = box
    bh, bw = y2 - y1, x2 - x1
    h, w = hw
    l, t = max(0, math.floor(x1 - PAD_H * bw)), max(0, math.floor(y1 - PAD_V * bh))
    r, b = min(w, math.ceil(x2 + PAD_H * bw)), min(h, math.ceil(y2 + PAD_V * bh))
    return (l, t, r, b) if r > l and b > t else None


def _size(resized_hw, h, w):
    try:
        return resized_hw(h, w)
    except ValueError:  # the size rule refuses (aspect above 200; crop paths: O-09, a side below the factor)
        return None


def crop_scale(box_h: float, crop_hw: tuple[int, int], resized_hw) -> tuple[int, int] | None:
    """Smallest s in [1, 4] (over integer crop heights H' = s * crop_h) such that the box height after the backbone's
    processor resize of the scaled crop is >= 56 px; s = 4 if none. resized_hw(H', W') -> processor output size.
    Returns the scaled crop size (H', W'), or None if resized_hw refuses even the s = 4 crop (O-09)."""
    ch, cw = crop_hw
    for hh in range(ch, S_MAX * ch + 1):
        ww = max(1, round(hh * cw / ch))
        r = _size(resized_hw, hh, ww)
        if r is not None and box_h * r[0] >= MIN_BOX_PX * ch:
            return hh, ww
    last = S_MAX * ch, max(1, round(S_MAX * cw))
    return last if _size(resized_hw, *last) is not None else None


def crop_usable(box, hw: tuple[int, int], resized_hw) -> bool:
    """A crop exists and its scaled size passes resized_hw (crop paths: with O-09's pilot rule)."""
    rect = None if box is None else crop_rect(box, hw)
    return rect is not None and crop_scale(box[3] - box[1], (rect[3] - rect[1], rect[2] - rect[0]), resized_hw) is not None


def resized_fn(model: str, proc_cfg: dict | None = None, pilot: bool = True):
    """Processor output size per backbone: Qwen family smart_resize with (factor, min, max) from the loaded
    processor (proc_cfg; L1-a's budget by default); I8 one 448 tile; G4 one 896 view (aspect not kept).
    pilot=True (crop paths) adds O-09's pilot rule (pilot_size); pilot=False is the processor's own rule, which J0
    compares with the loaded processor (jobs.processor_rule)."""
    if model in ("qwen25vl_7b", "qwen3vl_8b"):
        c = proc_cfg or {"factor": QWEN_FACTOR, "min_pixels": QWEN_MINP, "max_pixels": QWEN_MAXP}
        f = pilot_size if pilot else smart_resize
        return lambda h, w: f(h, w, c["factor"], c["min_pixels"], c["max_pixels"])
    if model == "internvl3_8b":
        return lambda h, w: (I8_TILE, I8_TILE)
    if model == "gemma3_4b":
        return lambda h, w: (G4_VIEW, G4_VIEW)
    raise SystemExit(f"no processor size rule for {model}")


RESAMPLE = ("bicubic", "bilinear", "lanczos", "nearest")


def pil_resample(name: str):
    from PIL import Image

    if name not in RESAMPLE:
        raise SystemExit(f"resample {name!r} not registered")
    return {"bicubic": Image.BICUBIC, "bilinear": Image.BILINEAR, "lanczos": Image.LANCZOS,
            "nearest": Image.NEAREST}[name]


def make_crop(img, box, resized, resample: str, scale: bool = True):
    """PIL crop of LOC's box, upscaled by the patch-relative rule (scale=False: s = 1). None if degenerate."""
    rect = crop_rect(box, (img.height, img.width))
    if rect is None:
        return None
    c = img.crop(rect)
    if not scale:
        return c
    sc = crop_scale(box[3] - box[1], (c.height, c.width), resized)
    if sc is None:
        return None
    hh, ww = sc
    return c if (hh, ww) == (c.height, c.width) else c.resize((ww, hh), pil_resample(resample))


# ------------------------------------------------------------------------------------------------ C08
PAD_MODES = ("edge", "constant_0", "reflect")
PHASES = {"P00": (0, 0), "P70": (7, 0), "P07": (0, 7), "P77": (7, 7), "G28": (28, 28), "R00": (0, 0)}  # (dx, dy)


def phase_px(dx: int, dy: int, hw: tuple[int, int], resized_hw: tuple[int, int]) -> tuple[int, int]:
    """Original-pixel shift (px, py) for a resized-pixel shift (dx, dy): round(d / k), k = resized / original."""
    return round(dx * hw[1] / resized_hw[1]), round(dy * hw[0] / resized_hw[0])


def phase_shift(img, px: int, py: int, mode: str):
    """Pad left by px and top by py original pixels, crop the same amounts from the right and bottom (size kept)."""
    import numpy as np
    from PIL import Image

    if mode not in PAD_MODES:
        raise SystemExit(f"pad mode {mode!r} not registered")
    if not px and not py:
        return img
    a = np.asarray(img)
    pad = ((py, 0), (px, 0)) + ((0, 0),) * (a.ndim - 2)
    b = np.pad(a, pad, mode="constant", constant_values=0) if mode == "constant_0" else np.pad(a, pad, mode=mode)
    return Image.fromarray(b[:a.shape[0], :a.shape[1]])


def realised_shift(px: int, py: int, hw: tuple[int, int], resized_hw: tuple[int, int]) -> tuple[float, float]:
    return px * resized_hw[1] / hw[1], py * resized_hw[0] / hw[0]

