"""Anchor check on the staged files (not synthetic): the code must reproduce the registration's own counts.
    python -I -B tone/run.py anchors --stage S        exit 0 iff every anchor matches
Prints counts only."""
from __future__ import annotations

import argparse
import os
from pathlib import Path

from . import core, geom

ANCHORS = {  # PILOT_PREREG_TONE.md sections 3, 6.2, 7 and ruling CC-542
    "eligible qwen25vl_7b": 3796, "eligible qwen3vl_8b": 3792, "eligible internvl3_8b": 3863,
    "6.2 population qwen25vl_7b": 3272, "6.2 population internvl3_8b": 3248,
    "first-pass EM permille qwen25vl_7b": 622, "first-pass EM permille qwen3vl_8b": 670,
    "first-pass EM permille internvl3_8b": 579,
    "I8 questions with vertical factor >= 1": 1240, "I8 questions native (H = 448)": 9, "J5 items": 11451,
}


def compute(stage: Path) -> dict:
    l1a, l1b = core.registered(stage)
    ids, _img, file_of = core.dev_ids(stage)
    g = core.gold(stage)
    size = core.header_sizes(stage)
    got = {}
    for b in (core.Q7, core.Q3, core.I8):
        a = core.stored_preds(stage, b)
        el = [q for q in ids if core.eligible(l1a, l1b, a[q])]
        got[f"eligible {b}"] = len(el)
        right = sum(l1a.classify(g[q], a[q])["cls"] == "correct" for q in ids)
        got[f"first-pass EM permille {b}"] = round(1000 * right / len(ids))
        if b in (core.Q7, core.I8):
            got[f"6.2 population {b}"] = sum(min(size[file_of[q]]) > 0 and geom.info_factor_ok(b, *size[file_of[q]])
                                             for q in el)
    hs = [size[file_of[q]][0] for q in ids if min(size[file_of[q]]) > 0]
    got["I8 questions with vertical factor >= 1"] = sum(h <= geom.I8_TILE for h in hs)
    got["I8 questions native (H = 448)"] = sum(h == geom.I8_TILE for h in hs)
    got["J5 items"] = sum(got[f"eligible {b}"] for b in (core.Q7, core.Q3, core.I8))
    return got


def main() -> None:
    if os.environ.get("HF_HUB_OFFLINE") != "1":
        raise SystemExit("HF_HUB_OFFLINE=1 is required in every process")
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", type=Path, required=True)
    got = compute(ap.parse_args().stage)
    bad = {k: (got[k], v) for k, v in ANCHORS.items() if got[k] != v}
    for k, v in ANCHORS.items():
        print(f"{'OK  ' if got[k] == v else 'DIFF'} {k}: {got[k]} (registered {v})")
    raise SystemExit(1 if bad else 0)


if __name__ == "__main__":
    main()
