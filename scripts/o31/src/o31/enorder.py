"""English COCO-80 classes in order of first mention (CODE_NEEDS C11; E-B4 English rows, M4 (b)).

score_coco_probe.en_classes, unchanged in its rules (lower-case, non-letters to spaces, multi-word synonyms first and
consumed, then single tokens, CHAIR synonym map), with each consumed span blanked to the same length so positions
survive; a class's position is its first matched span. The set must equal en_classes (checked, as extract.mentions).
"""
from __future__ import annotations

import re

from . import repo


def en_ordered(caption: str, check: bool = True) -> list[str]:
    repo()
    import score_coco_probe as sc

    syn = sc.load_synonyms()
    text = " " + re.sub(f"[^{sc._LETTER}]", " ", caption.lower()) + " "
    first: dict[str, int] = {}
    for phrase, cls in syn.items():
        if " " in phrase and f" {phrase} " in text:
            for m in re.finditer(rf"(?<= ){re.escape(phrase)}(?= )", text):
                first[cls] = min(first.get(cls, m.start()), m.start())
            text = re.sub(rf"(?<= ){re.escape(phrase)}(?= )", lambda m: " " * len(m.group()), text)
    for m in re.finditer(r"\S+", text):
        if m.group() in syn:
            cls = syn[m.group()]
            first[cls] = min(first.get(cls, m.start()), m.start())
    out = [c for c, _p in sorted(first.items(), key=lambda kv: (kv[1], kv[0]))]
    if check and set(out) != sc.en_classes(caption, syn):
        raise SystemExit("FAULT ordered English classes disagree with score_coco_probe.en_classes")
    return out
