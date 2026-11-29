"""COCO-80 mention matchers, vendored from the group's frozen scorer so the package runs alone on a fresh host.

Vietnamese: matcher v2 of scripts/score_coco_probe.py (sha d11db7e1): LEX_V2 rewrites of the lowercased caption, then
coco80_vi.json longest-term-first with each matched span consumed, tone placement normalised as rescap/chair.py
norm_tone (sha e47d249a). English: Rohrbach's synonyms (chair_synonyms.txt) with s/es plurals, multi-word phrases
first and consumed (score_coco_probe.en_classes). The one addition: vi_mentions also returns which lexicon terms
matched each class, for the head-syllable sensitivity row. tests/test_xling.py repeats the source's own self-check.
"""
from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
PINS = {"coco80_vi.json": "926e08571ef6e80a7f8aae8f2b73753d6c5c54c431a750ba2b67bfaae71b540b",
        "chair_synonyms.txt": "b685537b36fe21b791c87151b96a991ceb582edff19f3da204dcc7a7905502f2"}
_LETTER = r"a-zA-ZÀ-ỹ"
CLASSIFIERS = {"người", "con", "cái", "chiếc", "bức", "tấm", "ngôi", "toà", "quả", "trái", "cây", "đôi", "chùm",
               "cuốn", "tờ", "món", "chú", "bộ"}  # rescap/vi/lexicon.py CLASSIFIERS keys (sha fbc945f2)
_TONE = dict(zip("òa óa ỏa õa ọa òe óe ỏe õe ọe ùy úy ủy ũy ụy".split(),
                 "oà oá oả oã oạ oè oé oẻ oẽ oẹ uỳ uý uỷ uỹ uỵ".split()))
_TONE_RE = re.compile("(" + "|".join(_TONE) + r")(?![^\W\d_])")
LEX_V2 = [(r"\b(bóng|ghi) bàn\b", r"\1 _"), (r"\bbàn thắng\b", "_ thắng"), (r"\bgấu bống\b", "gấu bông"),
          (r"\bchó bông\b", "gấu bông"), (r"\bmàn hình máy tính\b", "màn hình tivi"),
          (r"\b(cầu thủ|vận động viên|vđv|thủ môn|trọng tài|khán giả|người chơi)\b", "người")]
#: listed syllables of the registered sensitivity row (PILOT_PREREG.md section 4): the polysemous heads of ledger Q08
HEADS = ("bàn", "cây", "bánh", "xe", "con")


def _read(name: str) -> str:
    raw = (DATA / name).read_bytes()
    if hashlib.sha256(raw).hexdigest() != PINS[name]:
        raise SystemExit(f"FAULT {name}: sha256 differs from the frozen pin")
    return raw.decode("utf-8")


def norm_tone(text: str) -> str:
    return _TONE_RE.sub(lambda m: _TONE[m.group(1)], unicodedata.normalize("NFC", text))


def load_synonyms() -> dict[str, str]:
    mapping: dict[str, str] = {}
    for line in _read("chair_synonyms.txt").splitlines():
        parts = [p.strip().lower() for p in line.split(",") if p.strip()]
        for p in parts:
            for suffix in ("", "s", "es"):
                mapping[p + suffix] = parts[0]
    return mapping


def load_vi_terms() -> list[tuple[str, str]]:
    def head(term: str) -> str:
        first, _, rest = term.partition(" ")
        return rest if rest and first in CLASSIFIERS else term

    pairs = [(norm_tone(t.lower()), cls) for cls, terms in json.loads(_read("coco80_vi.json")).items()
             if not cls.startswith("_") for t in terms if isinstance(t, str) and not t.startswith("_rui_ro")]
    return sorted(pairs, key=lambda x: (-len(head(x[0])), -len(x[0])))


def vi_mentions(caption: str, terms) -> dict[str, set[str]]:
    """{COCO class: lexicon terms that matched it} under matcher v2, each matched span consumed."""
    text = caption.lower()
    for pattern, repl in LEX_V2:
        text = re.sub(pattern, repl, text)
    text = " " + norm_tone(text) + " "
    found: dict[str, set[str]] = {}
    for term, cls in terms:
        spans = [m.span() for m in re.finditer(re.escape(term), text)
                 if not re.match(f"[{_LETTER}]", text[m.start() - 1]) and not re.match(f"[{_LETTER}]", text[m.end()])]
        for a, b in spans:
            text = text[:a] + "\0" * (b - a) + text[b:]
        if spans:
            found.setdefault(cls, set()).add(term)
    return found


def en_classes(caption: str, syn: dict[str, str]) -> set[str]:
    text = " " + re.sub(f"[^{_LETTER}]", " ", caption.lower()) + " "
    found: set[str] = set()
    for phrase, cls in syn.items():
        if " " in phrase and f" {phrase} " in text:
            found.add(cls)
            text = re.sub(rf"(?<= ){re.escape(phrase)}(?= )", " ", text)
    for tok in text.split():
        if tok in syn:
            found.add(syn[tok])
    return found


def check_classes(coco_names: set[str] | None = None) -> set[str]:
    """The Vietnamese lexicon, the English synonym heads and (if given) the COCO category names are one set of 80."""
    vi = {c for c in json.loads(_read("coco80_vi.json")) if not c.startswith("_")}
    en = set(load_synonyms().values())
    if len(vi) != 80 or vi != en or (coco_names is not None and coco_names != vi):
        raise SystemExit("FAULT the class names of coco80_vi.json, chair_synonyms.txt and the COCO categories differ")
    return vi


def head_listed(terms: set[str]) -> bool:
    """Sensitivity filter: a class mention is removed if ANY term that matched it contains a listed syllable anywhere
    (so `cái bàn`, `xe con` and `chậu cây` are removed as well as `bàn`, `con chó` and `bánh pizza`)."""
    return any(w in HEADS for t in terms for w in t.split())
