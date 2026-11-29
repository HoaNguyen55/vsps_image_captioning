"""K3 and the language-check failure share (prereg §5 descriptive row, §9 K3), with the character set registered by
ERRATUM_O31_8 E8-1 (ruling CC-535): the MT4 G6 rule, written out.

A caption fails iff it holds at least one character in CJK or at least one character outside SCRIPT (Python 3 re, the
code points as E8-1 writes them; the two expressions equal CJK_RE and OUT_OF_SCRIPT_RE of scripts/clean_supervision.py
01f17200, which the tests check by AST without importing the file). Each caption is read as the decode stores it in
its preds.json, with no other normalisation. For a system and a set, the share is failing captions over the number of
images of the set's registered list (558 KTVIC test, 231 UIT-ViIC test), in per cent; an empty caption does not fail,
and the empty count and the per-character share (failing characters over all characters) are reported beside it. A
student arm (S1, S2, A-1) whose share is greater than 2.0 on any development set stops; S0 is reported, never stopped.
"""
from __future__ import annotations

import ast
import hashlib
import re

from . import repo

K3_MAX = 2.0  # percent; "greater than" (strict)
STUDENTS = ("S1", "S2", "A-1")
LIST_N = {"ktvic": 558, "uit": 231}
CJK = re.compile(r"[\u2e80-\u303f\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af\uf900-\ufaff\uff00-\uffef]")
OUT_OF_SCRIPT = re.compile(r"[^\u0000-\u024f\u0300-\u036f\u1e00-\u1eff\u2000-\u206f]")
MT4_G6 = ("scripts/clean_supervision.py", "01f172002a607ba9ee55bccb332439f10650832cae1f64a9b74b35c48cd9c231",
          ("CJK_RE", "OUT_OF_SCRIPT_RE"))


def file_patterns() -> list[str]:
    """The two pattern strings of the pinned MT4 G6 file, read by AST (never imported); for the equality check."""
    rel, want, names = MT4_G6
    src = (repo() / rel).read_bytes()
    if hashlib.sha256(src).hexdigest() != want:
        raise SystemExit(f"FAULT {rel} differs from its pin")
    found = {}
    for node in ast.parse(src).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and getattr(node.targets[0], "id", None) in names:
            call = node.value
            if not (isinstance(call, ast.Call) and getattr(call.func, "attr", None) == "compile" and len(call.args) == 1
                    and not call.keywords):
                raise SystemExit(f"FAULT {node.targets[0].id} is not a plain re.compile of a literal")
            found[node.targets[0].id] = ast.literal_eval(call.args[0])
    if set(found) != set(names):
        raise SystemExit(f"FAULT {rel} lacks {sorted(set(names) - set(found))}")
    return [found[n] for n in names]


def bad_chars(caption: str) -> int:
    return sum(1 for ch in caption if CJK.match(ch) or OUT_OF_SCRIPT.match(ch))


def fails(caption: str) -> bool:
    return bool(CJK.search(caption) or OUT_OF_SCRIPT.search(caption))


def k3(captions: dict[str, dict[str, str]], set_name: str) -> dict:
    """captions = {system: {image id: caption}} of one development set's registered list (every image present)."""
    n = LIST_N[set_name]
    out = {}
    for s, caps in captions.items():
        if len(caps) != n:
            raise SystemExit(f"REFUSED K3 reads all {n} captions of the {set_name} list for {s}")
        bad = sum(fails(c) for c in caps.values())
        chars = sum(len(c) for c in caps.values())
        share = 100 * bad / n
        out[s] = {"n": n, "failing": bad, "share_pct": share, "empty": sum(c == "" for c in caps.values()),
                  "char_share_pct": 100 * sum(bad_chars(c) for c in caps.values()) / chars if chars else None,
                  "stops": s in STUDENTS and share > K3_MAX}
    return {"rule": "K3 (ERRATUM_O31_8 E8-1)", "set": set_name, "per_system": out,
            "stopped": sorted(s for s, v in out.items() if v["stops"])}
