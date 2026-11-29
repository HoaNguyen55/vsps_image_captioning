"""C07 (V4): a token mask that confines decoding to L(a), the product over the syllables of a of their legal sets
(own form + L1-b variants, no 256 cap), with every non-syllable character of a fixed. Works on token BYTES, so a
token may carry part of a multi-byte character (the 3 bytes e1 ba a1 of a dot-below a); EOS is allowed only when the
bytes so far are a complete member. L(a) is never enumerated: the per-syllable automaton is walked jointly with a
byte trie of the vocabulary."""
from __future__ import annotations

import unicodedata


def segments(l1a, l1b, a: str) -> list[list[bytes]]:
    """a -> [[alternatives as UTF-8 bytes], ...]: fixed text between syllables is a one-member segment."""
    base = unicodedata.normalize("NFC", a)
    out, pos = [], 0
    for m in l1a.TOK.finditer(base):
        if m.start() > pos:
            out.append([base[pos:m.start()].encode()])
        out.append([m.group().encode()] + [unicodedata.normalize("NFC", v).encode() for v in l1b.variants(m.group())])
        pos = m.end()
    if pos < len(base):
        out.append([base[pos:].encode()])
    return out


def step(segs: list[list[bytes]], states: frozenset, byte: int) -> frozenset:
    """One byte from a set of states (segment index, bytes consumed in it)."""
    nxt = set()
    for i, pre in states:
        if i >= len(segs):
            continue
        p = pre + bytes([byte])
        for alt in segs[i]:
            if alt == p:
                nxt.add((i + 1, b""))
            elif alt.startswith(p):
                nxt.add((i, p))
    return frozenset(nxt)


def run(segs, data: bytes) -> frozenset:
    st = frozenset({(0, b"")})
    for b in data:
        st = step(segs, st, b)
        if not st:
            break
    return st


def accepting(segs, states) -> bool:
    return (len(segs), b"") in states


def vocab_trie(tok_bytes: dict[int, bytes]) -> dict:
    root: dict = {}
    for i, b in tok_bytes.items():
        if not b:
            continue
        node = root
        for x in b:
            node = node.setdefault(x, {})
        node.setdefault(None, []).append(i)
    return root


def allowed(segs, states, trie: dict) -> list[int]:
    """Token ids whose bytes keep the output a prefix of some member of L(a)."""
    out: list[int] = []
    stack = [(trie, states)]
    while stack:
        node, st = stack.pop()
        for x, child in node.items():
            if x is None:
                continue
            ns = step(segs, st, x)
            if ns:
                out.extend(child.get(None, ()))
                stack.append((child, ns))
    return out


def bytes_to_unicode() -> dict[int, str]:
    """The byte-level BPE alphabet (GPT-2 / Qwen2 tokenizers)."""
    bs = list(range(ord("!"), ord("~") + 1)) + list(range(ord("¡"), ord("¬") + 1)) + list(range(ord("®"), ord("ÿ") + 1))
    cs = bs[:]
    n = 0
    for b in range(256):
        if b not in bs:
            bs.append(b)
            cs.append(256 + n)
            n += 1
    return dict(zip(bs, map(chr, cs)))


def token_bytes(tokenizer) -> dict[int, bytes]:
    """{id: bytes} for every non-special token of a byte-level BPE tokenizer; tokens outside the byte alphabet are
    left out (they can never be emitted under the mask)."""
    u2b = {u: b for b, u in bytes_to_unicode().items()}
    special = set(tokenizer.all_special_ids) | set(getattr(tokenizer, "added_tokens_decoder", {}) or {})
    out = {}
    for i, t in enumerate(tokenizer.convert_ids_to_tokens(list(range(len(tokenizer))))):
        if i in special or t is None or any(c not in u2b for c in t):
            continue
        out[i] = bytes(u2b[c] for c in t)
    return out


def check_round_trip(tokenizer, tb: dict[int, bytes], texts: list[str]) -> None:
    """Refuse unless the token bytes of tokenizer.encode(s) concatenate to s's UTF-8 bytes (host check, J0)."""
    for s in texts:
        ids = tokenizer(s, add_special_tokens=False)["input_ids"]
        if b"".join(tb.get(i, b"\x00?") for i in ids) != s.encode():
            raise SystemExit("V4 token bytes do not round-trip through the pinned tokenizer")


class LAMask:
    """transformers LogitsProcessor: row b may emit only tokens allowed from the bytes generated so far; EOS only in
    an accepting state. prompt_len = the (left-padded) prompt length."""

    def __init__(self, segs_per_row, tb: dict[int, bytes], trie: dict, eos: set[int], prompt_len: int):
        self.segs, self.tb, self.trie, self.eos, self.p = segs_per_row, tb, trie, eos, prompt_len

    def __call__(self, input_ids, scores):
        import torch

        out = torch.full_like(scores, float("-inf"))
        for b, segs in enumerate(self.segs):
            data = b"".join(self.tb.get(int(t), b"") for t in input_ids[b, self.p:].tolist())
            st = run(segs, data)
            ok = allowed(segs, st, self.trie) + (sorted(self.eos) if accepting(segs, st) else [])
            if ok:
                idx = torch.tensor(ok, device=scores.device)
                out[b, idx] = scores[b, idx]
        return out
