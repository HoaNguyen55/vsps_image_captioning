"""ERRATUM_O31_7 E7-11 (CODE_NEEDS_E7 C42): negation and hedge cues near COCO-80 mentions. Descriptive, counts only.

Cues (NFC, lower-cased, whole syllables of the extractor's normalised text): negation "không có", "không thấy",
"không phải", "không hề", "không còn", "chẳng có"; hedge "có thể", "có lẽ", "dường như", "hình như", "có vẻ",
"trông như", "trông giống", "giống như"; "có thể" directly followed by "thấy" or "nhìn" is not a cue; no
single-syllable cue. Within one E-B1 sentence, split into whitespace syllables, a mention is cued iff a cue's last
syllable precedes the mention's first syllable with at most four syllables between them.

The normalised text is extract.mentions' own (lower case, LEX_V2 rewrites, norm_tone), so cue and mention positions are
counted on the same string; mention_spans matches exactly as extract.mentions does (same terms, order, boundaries and
consumption; extract.py is a registered file and stays unchanged) and is agreement-checked against it on every call.
"""
from __future__ import annotations

import re
import unicodedata

from . import extract, repo

NEGATION = ("không có", "không thấy", "không phải", "không hề", "không còn", "chẳng có")
HEDGE = ("có thể", "có lẽ", "dường như", "hình như", "có vẻ", "trông như", "trông giống", "giống như")
NOT_AFTER = {"có thể": ("thấy", "nhìn")}
WINDOW = 4  # syllables between a cue's last syllable and the mention's first


def mention_spans(sentence: str) -> list[tuple[str, int]]:
    """[(class, start)] of every consumed span in extract.mentions' matching of the NFC sentence; start is the offset in
    normalised(sentence). The classes and each class's first start must equal extract.mentions'."""
    text = " " + normalised(sentence) + " "
    got = []
    for term, cls in extract.load_terms():
        spans = [m.span() for m in re.finditer(re.escape(term), text) if not re.match(f"[{extract._LETTER}]",
                 text[m.start() - 1]) and not re.match(f"[{extract._LETTER}]", text[m.end()])]
        for a, b in spans:
            text = text[:a] + "\0" * (b - a) + text[b:]
            got.append((cls, a - 1))
    first: dict = {}
    for c, a in got:
        first[c] = min(a, first.get(c, a))
    ref = {m["cls"]: m["start"] - 1 for m in extract.mentions(unicodedata.normalize("NFC", sentence))}
    if first != ref:
        raise SystemExit("FAULT cue spans disagree with extract.mentions")
    return sorted(got, key=lambda ca: (ca[1], ca[0]))


def normalised(text: str) -> str:
    """extract.mentions' normalisation of one sentence (lower case, LEX_V2 rewrites, norm_tone), on NFC input."""
    repo()
    from rescap.chair import norm_tone
    from score_coco_probe import LEX_V2

    t = unicodedata.normalize("NFC", text).lower()
    for pattern, repl in LEX_V2:
        t = re.sub(pattern, repl, t)
    return norm_tone(t)


def _cue_list() -> list[tuple[str, ...]]:
    return [tuple(normalised(c).split()) for c in NEGATION + HEDGE]


def cue_ends(syl: list[str]) -> list[int]:
    """Indices of the last syllable of every cue occurrence."""
    norm = [s.strip(".,;:!?…\"'()“”") for s in syl]
    ends = []
    for cue in _cue_list():
        n = len(cue)
        for i in range(len(norm) - n + 1):
            if tuple(norm[i:i + n]) != cue:
                continue
            after = norm[i + n] if i + n < len(norm) else None
            if after in NOT_AFTER.get(" ".join(cue), ()):
                continue
            ends.append(i + n - 1)
    return ends


def cued_mentions(sentence: str) -> list[dict]:
    """[{cls, cued}] for every matched mention span of one sentence."""
    text = normalised(sentence)
    syl = text.split()
    starts, pos = [], 0
    for s in syl:  # character offset of each syllable in the normalised text
        pos = text.index(s, pos)
        starts.append(pos)
        pos += len(s)
    ends = cue_ends(syl)
    out = []
    for cls, a in mention_spans(sentence):
        first = max(k for k, s in enumerate(starts) if s <= a)
        out.append({"cls": cls, "cued": any(e < first and first - e - 1 <= WINDOW for e in ends)})
    return out


def caption_cues(caption: str) -> list[dict]:
    from .controls import sentences

    return [m for s in sentences(caption) for m in cued_mentions(s)]


def rows(captions: dict[str, str], gold: dict[str, set]) -> dict:
    """Per system on one set: shares of cued mentions among hallucinated and correct ones (distinct classes per
    caption, a class cued if any of its spans is cued), and h and CHAIR_i with the cued mentions removed."""
    hal = hal_c = cor = cor_c = fp_left = m_left = 0
    for i, cap in captions.items():
        cued: dict = {}
        for m in caption_cues(cap):
            cued[m["cls"]] = cued.get(m["cls"], False) or m["cued"]
        for c, is_cued in cued.items():
            if c in gold[i]:
                cor, cor_c = cor + 1, cor_c + is_cued
            else:
                hal, hal_c = hal + 1, hal_c + is_cued
            if not is_cued:
                m_left += 1
                fp_left += c not in gold[i]
    n = len(captions)
    return {"n": n, "hallucinated": hal, "hallucinated_cued": hal_c, "correct": cor, "correct_cued": cor_c,
            "share_cued_hallucinated": hal_c / hal if hal else float("nan"),
            "share_cued_correct": cor_c / cor if cor else float("nan"),
            "h_without_cued": fp_left / n if n else float("nan"),
            "CHAIR_i_without_cued": 100 * fp_left / m_left if m_left else float("nan")}
