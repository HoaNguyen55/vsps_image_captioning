#!/usr/bin/env python3
"""Paper A, XM3600-600 object gold: the annotator's own agreement on the 150 base repeats (part 3). Stdlib only.

Plan v1.1 §4: "Within annotator. Agreement of the 150 repeats with the first answer."
§5: "The part-1 answer is the label; the part-3 answer is used only for within-annotator agreement."
Same rule as the committed a_cert.py score_core (quality.repeat_agreement): last line per question; each part-3
answer against the part-1 target of the same (image, class); exact match over Y, N, U, A; no interval.
CC-369 W11: part-1 answers come from the scored copy; part 3 from the final copy, which must extend it.
CC-369 W1: beside it, how many part-2 and part-3 questions were answered before and after the relay (counts only).
"""
import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path

SEED = 20261111
PARTS = {1: 2233, 2: 2100, 3: 150}
ROLES = {1: {"target", "ctrl_present", "ctrl_absent", "foil_absent"}, 2: {"target"}, 3: {"repeat"}}
N_TARGET1 = 1790
LABELS = ("Y", "N", "U", "A")
# scored copy (OPS-1112ch), final copy (OPS-1114ac), key (plan section 8; a_cert.py KEY_SHA); one fixed output path
PINS = ("ba362466ebd9c50918076dcf5865fbac9c5cd6482288f4251fa1f76e0f2718b4",
        "d338896f4c0c4bf6edd038b927ca4e0bab4149fd311f420508c1903f90c6a473",
        "a2cef89475675b66867577d399d7050ccf2925abc7a0b04f9572718a85a1c73a")
OUT = Path.home() / "vsps_out/a_repeat_run/A_REPEAT_AGREEMENT.json"


class Fault(Exception):
    pass


def need(ok, code):
    if not ok:
        raise Fault(code)


def no_dup(pairs):
    need(len({k for k, _ in pairs}) == len(pairs), "F_JSON_DUPLICATE_NAME")
    return dict(pairs)


def parse(text):
    return json.loads(text, object_pairs_hook=no_dup)


def read_pinned(path, sha):
    raw = Path(path).read_bytes()
    need(hashlib.sha256(raw).hexdigest() == sha, "F_SHA_MISMATCH")
    return raw


def read_key(raw):
    """-> {qid: (part, role, (image, class))}; the other key fields are dropped at once."""
    key = {}
    for q, k in parse(raw.decode("utf-8")).items():
        part, role, pair = k["part"], k["role"], (k["image"], k["class"])
        need(type(part) is int and part in PARTS and role in ROLES[part], "F_KEY_PART_OR_ROLE")
        need(all(isinstance(x, str) and x for x in pair), "F_KEY_PAIR")
        want = hashlib.sha256(f"{SEED}|{part}|{pair[0]}|{pair[1]}".encode()).hexdigest()[:12]
        need(q == want, "F_KEY_QID")  # builder formula; also makes (part, image, class) unique
        key[q] = (part, role, pair)
    for part, n in PARTS.items():
        need(sum(p == part for p, _, _ in key.values()) == n, "F_KEY_COUNT")
    need(sum((p, r) == (1, "target") for p, r, _ in key.values()) == N_TARGET1, "F_KEY_TARGET_COUNT")
    return key


def rows(raw, key):
    """(qid, label) in file order; one malformed, foreign or second-rater row refuses the whole file."""
    need(raw.endswith(b"\n"), "F_LABELS_LAST_LINE")
    out = []
    for ln in raw.decode("utf-8")[:-1].split("\n"):
        r = parse(ln)
        need(isinstance(r, dict) and set(r) == {"qid", "label", "annotator", "t_server", "ms_on_screen"},
             "F_LABEL_FIELDS")
        need(r["annotator"] == "PI", "F_ANNOTATOR")
        need(r["label"] in LABELS, "F_LABEL_VALUE")
        need(r["qid"] in key, "F_LABEL_QID")
        out.append((r["qid"], r["label"]))
    return out


def compute(raw1, raw2, key):
    need(raw2.startswith(raw1), "F_FINAL_DOES_NOT_EXTEND_SCORED")
    r1, r2 = rows(raw1, key), rows(raw2, key)
    need(all(key[q][0] != 3 for q, _ in r1), "F_PART3_IN_SCORED_COPY")  # A_CERT_RESULT: 0 of 150 on the same bytes
    first, last = dict(r1), dict(r2)  # last line of a question is its answer
    at = {q: i for i, (q, _) in enumerate(r2)}  # line of the answer; the scored copy is the relay index (OPS-1113q)
    split = {f"part{p}": {"answered_at_relay": sum(key[q][0] == p for q in first),
                          "last_line_before_relay": sum(key[q][0] == p and i < len(r1) for q, i in at.items()),
                          "last_line_after_relay": sum(key[q][0] == p and i >= len(r1) for q, i in at.items())}
             for p in (2, 3)}  # CC-369 W1: counts of questions, no answer enters
    target = {pair: q for q, (p, role, pair) in key.items() if (p, role) == (1, "target")}
    agree = 0
    for q, (part, _, pair) in key.items():
        if part != 3:
            continue
        need(pair in target, "F_REPEAT_WITHOUT_TARGET")
        need(q in last, "F_REPEAT_UNANSWERED")
        need(target[pair] in first, "F_FIRST_UNANSWERED")
        agree += last[q] == first[target[pair]]
    n = PARTS[3]
    late = sum(key[q][0] == 1 for q, _ in r2[len(r1):])
    return {"n_repeat": n, "agree": agree, "repeat_agreement": agree / n,
            "part1_lines_after_scored_copy_ignored": late, "relay_split_cc369_w1": split}


def write_new(out, obj):
    """Write once, all or nothing: the hard link fails if the result exists."""
    raw = (json.dumps(obj, indent=1, sort_keys=True) + "\n").encode()
    tmp = out.with_name(f".tmp_repeat_{os.getpid()}")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o444)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(raw)
            f.flush()
            os.fsync(f.fileno())
        os.link(tmp, out)
    finally:
        os.unlink(tmp)
    return hashlib.sha256(raw).hexdigest()


def run(a):
    out = Path(a.out)
    need(not os.path.lexists(out), "F_OUTPUT_EXISTS")
    need(not any(p.startswith("vsps_labels") for p in out.resolve().parts), "F_OUTPUT_IN_LABEL_TREE")
    need(out.absolute() == OUT, "F_OUTPUT_NOT_PINNED")
    need((a.labels_part1_sha, a.labels_final_sha, a.key_sha) == PINS, "F_SHA_NOT_PINNED")
    for p in (a.labels_part1, a.labels_final):  # name check before opening; the annotator field is the real check
        need(re.fullmatch(r"labels_PI\.[0-9A-Za-z]+\.jsonl", Path(p).name), "F_LABEL_FILE_NAME")
    key = read_key(read_pinned(a.key, a.key_sha))
    raw1 = read_pinned(a.labels_part1, a.labels_part1_sha)
    raw2 = read_pinned(a.labels_final, a.labels_final_sha)
    res = {"schema": "vsps.a_repeat_agreement.v1", "label": "single annotator", "verdict": None,
           "definition": "base part 3: share of the 150 repeats whose last answer equals the part-1 answer "
                         "(exact match over Y, N, U, A); reported whatever its value; gates nothing",
           **compute(raw1, raw2, key),
           "provenance": {"labels_part1_sha256": a.labels_part1_sha, "labels_final_sha256": a.labels_final_sha,
                          "key_sha256": a.key_sha, "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}}
    return write_new(out, res)


def main(argv):
    ap = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("labels-part1", "labels-part1-sha", "labels-final", "labels-final-sha", "key", "key-sha", "out"):
        ap.add_argument("--" + name, required=True)
    a = ap.parse_args(argv)
    try:
        digest = run(a)
    except Fault as e:
        print("FAULT", e)  # a fixed code, never data
        return 2
    except Exception as e:  # the message may hold a question id or a path: class name only
        print("FAULT", type(e).__name__)
        return 2
    print("WROTE", digest)  # the figure is not printed: the result needs its own read
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
