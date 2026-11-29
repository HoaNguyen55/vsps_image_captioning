"""M4 (a) count claims (CODE_NEEDS C19 with ERRATUM_O31_7 CD-11, C58), unit = claim, on the extractor's normalised
text. Ported from pkg4; CD-11 adds the rule that a numeral makes at most one claim.

A claim is a numeral token immediately before a matched COCO-80 mention, or separated from it by exactly one
classifier token; every consumed mention span counts (extract.mentions keeps only the first span of a class, so the
spans are found here with the same terms, order, consumption and normalisation, and the class set is checked against
extract.ordered_classes). Numerals: hai .. muoi and digit strings 2 to 99 (canonical form); "mot" is excluded.
Gold: the class's iscrowd = 0 instances; a claim is unscorable if the class has any iscrowd = 1 instance.
CD-11: a token is a whitespace-separated piece of the normalised text; a digit string is a numeral iff it matches
[1-9][0-9]? with value 2 to 99; a token with attached punctuation is not a numeral; every matched span counts; a numeral
attaches to the first matched span that begins right after it or after exactly one classifier token, and to no other
(so "hai người đàn ông" makes one person claim).
"""
from __future__ import annotations

import re

from . import extract, repo

NUMERALS = ("hai", "ba", "bốn", "năm", "sáu", "bảy", "tám", "chín", "mười")
CLASSIFIERS = ("con", "cái", "chiếc", "người", "quả", "trái", "cây", "bức", "tấm", "cuốn", "quyển", "chú", "đứa",
               "bông", "ngôi", "tòa", "toà", "miếng", "lát")
_DIGITS = re.compile(r"[1-9][0-9]?")


def _norm():
    repo()
    from rescap.chair import norm_tone
    from score_coco_probe import LEX_V2

    return norm_tone, LEX_V2


def normalised(caption: str) -> str:
    """extract.mentions' text: lower-case, LEX_V2 rewrites, norm_tone, one space on each side."""
    norm_tone, lex = _norm()
    text = caption.lower()
    for pattern, repl in lex:
        text = re.sub(pattern, repl, text)
    return " " + norm_tone(text) + " "


def spans(caption: str) -> tuple[str, list[tuple[int, str]]]:
    """(normalised text, [(start, class)] for every consumed mention span, in text order)."""
    text = normalised(caption)
    work, out = text, []
    for term, cls in extract.load_terms():
        found = [m.span() for m in re.finditer(re.escape(term), work)
                 if not re.match(f"[{extract._LETTER}]", work[m.start() - 1])
                 and not re.match(f"[{extract._LETTER}]", work[m.end()])]
        for a, b in found:
            work = work[:a] + "\0" * (b - a) + work[b:]
            out.append((a, cls))
    out.sort()
    if {c for _a, c in out} != set(extract.ordered_classes(caption)):
        raise SystemExit("FAULT count-claim spans disagree with extract.mentions")
    return text, out


def number(tok: str) -> int | None:
    norm_tone, _ = _norm()
    words = {norm_tone(w): i for i, w in enumerate(NUMERALS, start=2)}
    if tok in words:
        return words[tok]
    return int(tok) if _DIGITS.fullmatch(tok) and int(tok) >= 2 else None


def claims(caption: str) -> list[dict]:
    """[{cls, n}] in text order."""
    norm_tone, _ = _norm()
    cl = {norm_tone(c) for c in CLASSIFIERS}
    text, sp = spans(caption)
    out, used = [], set()
    for a, cls in sp:
        before = text[:a].split()
        k = len(before) - 1  # the numeral's token index
        n = number(before[-1]) if before else None
        if n is None and len(before) >= 2 and before[-1] in cl:
            k, n = len(before) - 2, number(before[-2])
        if n is not None and k not in used:
            used.add(k)
            out.append({"cls": cls, "n": n})
    return out


def score(caps: dict[str, str], instances: dict[str, list[dict]]) -> dict:
    """caps: image -> caption; instances: image -> [{cls, iscrowd}]. Error rate = wrong / scorable."""
    tot = {"claims": 0, "scorable": 0, "unscorable": 0, "wrong": 0}
    for i, c in caps.items():
        for cl in claims(c):
            tot["claims"] += 1
            inst = [x for x in instances.get(i, []) if x["cls"] == cl["cls"]]
            if any(x["iscrowd"] for x in inst):
                tot["unscorable"] += 1
                continue
            tot["scorable"] += 1
            tot["wrong"] += cl["n"] != len(inst)
    return {**tot, "error_rate": tot["wrong"] / tot["scorable"] if tot["scorable"] else None,
            "wrong_per_caption": tot["wrong"] / len(caps) if caps else None, "n_captions": len(caps)}
