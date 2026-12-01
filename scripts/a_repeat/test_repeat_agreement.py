#!/usr/bin/env python3
"""python3 -I -B test_repeat_agreement.py : synthetic checks, then every mutant must fail them. No real file is read."""
import contextlib
import hashlib
import io
import json
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = (HERE / "repeat_agreement.py").read_text(encoding="utf-8")
sys.dont_write_bytecode = True


def load(src, path):
    ns = {"__name__": "under_test", "__file__": str(path)}
    path.write_text(src, encoding="utf-8")
    exec(compile(src, str(path), "exec"), ns)
    ns["REAL"] = ns["PINS"], ns["OUT"]  # the worlds replace both
    return ns


def qid(p, n):
    return hashlib.sha256(f"20261111|{p}|i{n}|c{n}".encode()).hexdigest()[:12]


def world():
    """Pairs 0..1789 are targets (repeats: 0..149); 1790..2232 controls; 3000..5099 part 2."""
    key = {}
    for p, n, role in ([(1, n, "target") for n in range(1790)]
                       + [(1, n, ("ctrl_present", "ctrl_absent", "foil_absent")[n % 3]) for n in range(1790, 2233)]
                       + [(2, n, "target") for n in range(3000, 5100)] + [(3, n, "repeat") for n in range(150)]):
        key[qid(p, n)] = {"image": f"i{n}", "class": f"c{n}", "part": p, "role": role, "bucket": "x", "named_by": []}
    one = {n: "Y" for n in range(2233)}
    three = {n: "Y" for n in range(150)}
    one.update({0: "N", 1: "U", 2: "U", 3: "A", 4: "Y", 5: "N", 6: "A"})
    three.update({0: "Y", 1: "U", 2: "Y", 3: "A", 4: "N", 5: "N", 6: "U"})
    # pairs 0, 2, 4, 6 differ: 146. Pair 7: part 1 re-answered N -> Y (agrees on the last line).
    # Pair 8: repeat re-answered Y -> N (differs on the last line): 145 of 150.
    l1 = [(qid(1, 7), "N")] + [(qid(1, n), a) for n, a in one.items()]
    l2 = ([(qid(2, n), "Y") for n in range(3000, 5100)] + [(qid(3, n), a) for n, a in three.items()]
          + [(qid(3, 8), "N"), (qid(1, 9), "N"), (qid(1, 10), "U"), (qid(1, 2000), "N")])  # 3 late part-1 lines
    return key, l1, l2


EXPECT = (145, 150, 145 / 150, 3)  # by hand, above


def row(q, a, who="PI", **kw):
    return json.dumps({"qid": q, "label": a, "annotator": who, "t_server": "t", "ms_on_screen": 1, **kw})


def lines(rs):
    return "".join((r if isinstance(r, str) else row(*r)) + "\n" for r in rs).encode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def checks(m, d):
    """-> list of failed check names."""
    key, l1, l2 = world()
    bad, count = [], [0]

    def go(k=key, a=l1, b=l2, raw=None, names=("labels_PI.a.jsonl", "labels_PI.b.jsonl"), **kw):
        count[0] += 1
        c = d / f"w{count[0]}"
        c.mkdir()
        kb = raw if raw is not None else json.dumps(k).encode()
        ab = a if isinstance(a, bytes) else lines(a)
        bb = b if isinstance(b, bytes) else ab + lines(b)
        out = c / kw.get("outname", "out.json")
        if kw.get("pre"):
            out.write_bytes(b"old")
        if out.parent != c:
            out.parent.mkdir()
        files = [c / names[0], c / names[1], c / "k.json"]
        for p, x in zip(files, (ab, bb, kb)):
            p.write_bytes(x)
        shas = [sha(ab), sha(bb), sha(kb)]
        for i in range(3):
            if kw.get("badsha") == i:
                shas[i] = "0" * 64
        if kw.get("link"):
            (c / "vsps_labels_x").mkdir()
            (c / "lnk").symlink_to(c / "vsps_labels_x")
            out = c / "lnk" / "out.json"
        if kw.get("gone"):
            files[1].unlink()
        m["PINS"], m["OUT"] = tuple(shas), out
        if kw.get("swap"):
            m["PINS"] = ("0" * 64, *shas[1:])
        if kw.get("other_out"):
            m["OUT"] = c / "other.json"
        if kw.get("same_final"):
            m["PINS"] = (shas[0], sha(ab + b"x"), shas[2])
        so, se = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(so), contextlib.redirect_stderr(se):
            try:
                rc = m["main"](["--labels-part1", str(files[0]), "--labels-part1-sha", shas[0], "--labels-final",
                                str(files[1]), "--labels-final-sha", shas[1], "--key", str(files[2]), "--key-sha",
                                shas[2], "--out", str(out)])
            except BaseException:
                rc = "raised"
        left = [p for p in c.rglob(".tmp_repeat_*")]
        return rc, so.getvalue() + se.getvalue(), out, left

    def ck(name, ok):
        if not ok:
            bad.append(name)

    def refuse(name, code, **kw):
        rc, txt, out, left = go(**kw)
        same = out.read_bytes() == b"old" if kw.get("pre") else not out.exists()
        ck(name, rc == 2 and txt == f"FAULT {code}\n" and same and not left)

    rc, txt, out, left = go()
    ok = rc == 0 and out.exists() and not left
    ck("valid_run", ok)
    if ok:
        raw = out.read_bytes()
        r = json.loads(raw)
        ck("figure_by_hand", (r["agree"], r["n_repeat"], r["repeat_agreement"], r["part1_lines_after_scored_copy_ignored"]) == EXPECT)
        ck("relay_split", r["relay_split_cc369_w1"] == {
            "part2": {"answered_at_relay": 0, "last_line_before_relay": 0, "last_line_after_relay": 2100},
            "part3": {"answered_at_relay": 0, "last_line_before_relay": 0, "last_line_after_relay": 150}})
        ck("plain_types", type(r["agree"]) is int and type(r["n_repeat"]) is int and type(r["repeat_agreement"]) is float)
        ck("only_registered_fields", set(r) == {"schema", "label", "verdict", "definition", "agree", "n_repeat",
           "repeat_agreement", "part1_lines_after_scored_copy_ignored", "relay_split_cc369_w1", "provenance"} and r["verdict"] is None
           and r["label"] == "single annotator")
        ck("provenance", r["provenance"] == {"labels_part1_sha256": sha(lines(l1)), "labels_final_sha256":
           sha(lines(l1) + lines(l2)), "key_sha256": sha(json.dumps(key).encode()),
           "script_sha256": sha(Path(m["__file__"]).read_bytes())})
        ck("prints_only_sha", txt == f"WROTE {sha(raw)}\n")
        ck("no_qid_or_pair_in_output", not any(q.encode() in raw for q in key))
        ck("read_only_mode", out.stat().st_mode & 0o222 == 0)
    early = [(qid(2, n), "Y") for n in range(3000, 3600)]  # 600 part-2 answers before the relay, 1 changed after it
    rc, txt, out, left = go(a=l1 + early, b=l2[2100:] + [(qid(2, n), "N") for n in range(3599, 5100)])
    ck("relay_split_early", rc == 0 and json.loads(out.read_bytes())["relay_split_cc369_w1"].get("part2") == {
        "answered_at_relay": 600, "last_line_before_relay": 599, "last_line_after_relay": 1501}
        and json.loads(out.read_bytes())["agree"] == EXPECT[0])
    for name, flip, want in (("all_agree", lambda x: x, 150), ("none_agree", lambda x: "U", 0)):
        rc, txt, out, left = go(a=[(qid(1, n), "Y") for n in range(2233)], b=[(qid(3, n), flip("Y")) for n in range(150)])
        ck(name, rc == 0 and json.loads(out.read_bytes())["agree"] == want)
    ck("real_pins", m["REAL"][0] == (
        "ba362466ebd9c50918076dcf5865fbac9c5cd6482288f4251fa1f76e0f2718b4",
        "d338896f4c0c4bf6edd038b927ca4e0bab4149fd311f420508c1903f90c6a473",
        "a2cef89475675b66867577d399d7050ccf2925abc7a0b04f9572718a85a1c73a")
       and m["REAL"][1] == Path.home() / "vsps_out/a_repeat_run/A_REPEAT_AGREEMENT.json")
    refuse("refuses_unpinned_sha", "F_SHA_NOT_PINNED", swap=True)
    refuse("sha_pins_before_any_parse", "F_SHA_NOT_PINNED", swap=True, raw=b"{broken")
    refuse("refuses_scored_copy_as_final", "F_SHA_NOT_PINNED", b=lines(l1), same_final=True)
    refuse("refuses_second_output_path", "F_OUTPUT_NOT_PINNED", other_out=True)
    refuse("refuses_part3_in_scored_copy", "F_PART3_IN_SCORED_COPY", a=l1 + [(qid(3, 0), "Y")])
    refuse("refuses_symlink_into_label_tree", "F_OUTPUT_IN_LABEL_TREE", link=True)
    refuse("refuses_list_row", "F_LABEL_FIELDS", b=l2 + ["[]"])
    refuse("refuses_list_label", "F_LABEL_VALUE", b=l2 + [(qid(3, 20), ["Y"])])
    refuse("refuses_list_qid", "TypeError", b=l2 + [(["x"], "Y")])
    refuse("refuses_bad_utf8", "UnicodeDecodeError", b=lines(l1) + b"\xff\n")
    refuse("refuses_bool_part", "F_KEY_PART_OR_ROLE", k={**key, qid(1, 0): {**key[qid(1, 0)], "part": True}})
    refuse("refuses_key_without_role", "KeyError",
           k={**key, qid(1, 0): {x: y for x, y in key[qid(1, 0)].items() if x != "role"}})
    refuse("refuses_existing_output", "F_OUTPUT_EXISTS", pre=True)
    refuse("refuses_label_tree_output", "F_OUTPUT_IN_LABEL_TREE", outname="vsps_labels_fake/out.json")
    for i, n in enumerate(("part1", "final", "key")):
        refuse(f"refuses_sha_{n}", "F_SHA_MISMATCH", badsha=i)
    refuse("missing_file_prints_class_only", "FileNotFoundError", gone=True)
    refuse("refuses_second_rater_name", "F_LABEL_FILE_NAME", names=("labels_PI.a.jsonl", "labels_R2.b.jsonl"))
    refuse("refuses_second_rater_row_final", "F_ANNOTATOR", b=l2 + [row(qid(3, 20), "Y", "R2")])
    refuse("refuses_second_rater_row_part1", "F_ANNOTATOR", a=[row(qid(1, 20), "Y", "R2")] + l1)
    refuse("refuses_final_not_extending", "F_FINAL_DOES_NOT_EXTEND_SCORED", b=lines(l1[1:] + l2))
    refuse("refuses_unanswered_repeat", "F_REPEAT_UNANSWERED", b=[x for x in l2 if x[0] != qid(3, 30)])
    refuse("refuses_unanswered_first", "F_FIRST_UNANSWERED", a=[x for x in l1 if x[0] != qid(1, 30)])
    refuse("late_part1_never_fills_first", "F_FIRST_UNANSWERED", a=[x for x in l1 if x[0] != qid(1, 9)])
    refuse("refuses_bad_label", "F_LABEL_VALUE", b=l2 + [(qid(3, 20), "y")])
    refuse("refuses_foreign_qid", "F_LABEL_QID", b=l2 + [("practice-x-0", "Y")])
    refuse("refuses_extra_label_field", "F_LABEL_FIELDS", b=l2 + [row(qid(3, 20), "Y", note="x")])
    refuse("refuses_duplicate_json_name_in_row", "F_JSON_DUPLICATE_NAME",
           b=l2 + [row(qid(3, 20), "Y")[:-1] + ', "label": "N"}'])
    refuse("refuses_blank_line", "JSONDecodeError", b=l2 + [""])
    refuse("refuses_torn_last_line", "F_LABELS_LAST_LINE", b=(lines(l1) + lines(l2))[:-1])
    refuse("refuses_duplicate_key_qid", "F_JSON_DUPLICATE_NAME",
           raw=(json.dumps(key)[:-1] + f', "{qid(3, 0)}": ' + json.dumps(key[qid(3, 0)]) + "}").encode())
    refuse("refuses_wrong_qid", "F_KEY_QID", k={("0" * 12 if q == qid(2, 3000) else q): v for q, v in key.items()})
    refuse("refuses_key_count", "F_KEY_COUNT", k={q: v for q, v in key.items() if q != qid(2, 3000)})
    refuse("refuses_role_for_part", "F_KEY_PART_OR_ROLE", k={**key, qid(3, 0): {**key[qid(3, 0)], "role": "old_repeat"}})
    refuse("refuses_target_count", "F_KEY_TARGET_COUNT",
           k={**key, qid(1, 1500): {**key[qid(1, 1500)], "role": "ctrl_present"}})
    k2 = {q: v for q, v in key.items() if q != qid(3, 0)}
    k2[qid(3, 2000)] = {**key[qid(3, 0)], "image": "i2000", "class": "c2000"}  # a control asked again, not a target
    refuse("refuses_repeat_of_a_control", "F_REPEAT_WITHOUT_TARGET", k=k2, b=[x for x in l2 if x[0] != qid(3, 0)]
           + [(qid(3, 2000), "Y")])
    refuse("refuses_empty_class", "F_KEY_PAIR", k={**key, qid(3, 0): {**key[qid(3, 0)], "class": ""}})
    return bad, count[0]


# (name, text, replacement): the text occurs exactly once in the source
MUTANTS = [
    ("first line instead of last, part 1", "first, last = dict(r1), dict(r2)", "first, last = dict(r1[::-1]), dict(r2)"),
    ("first line instead of last, part 3", "first, last = dict(r1), dict(r2)", "first, last = dict(r1), dict(r2[::-1])"),
    ("part-1 answers from the final copy", "first, last = dict(r1), dict(r2)", "first, last = dict(r2), dict(r2)"),
    ("U and A dropped from agreement", "agree += last[q] ==", "agree += last[q] in 'YN' and last[q] =="),
    ("U/A never disagree", "agree += last[q] ==", "agree += last[q] in 'UA' or last[q] =="),
    ("disagreement counted", "agree += last[q] ==", "agree += last[q] !="),
    ("denominator of part 1", "n = PARTS[3]", "n = PARTS[1]"),
    ("late lines of any part", "late = sum(key[q][0] == 1 for", "late = sum(key[q][0] >= 1 for"),
    ("late lines over the whole file", "in r2[len(r1):])", "in r2)"),
    ("sha not checked", "need(hashlib.sha256(raw).hexdigest() == sha", "need(True"),
    ("annotator not checked", 'need(r["annotator"] == "PI"', "need(True"),
    ("second rater accepted", 'r["annotator"] == "PI"', 'r["annotator"] in ("PI", "R2")'),
    ("label value not checked", 'need(r["label"] in LABELS', "need(True"),
    ("foreign qid skipped", 'need(r["qid"] in key, "F_LABEL_QID")', 'if r["qid"] not in key: continue'),
    ("label fields not checked", 'need(isinstance(r, dict) and set(r) == {"qid", "label", "annotator", "t_server", "ms_on_screen"}', "need(True"),
    ("extension not checked", "need(raw2.startswith(raw1)", "need(True"),
    ("unanswered repeat skipped", 'need(q in last, "F_REPEAT_UNANSWERED")', "if q not in last: continue"),
    ("unanswered first skipped", 'need(target[pair] in first, "F_FIRST_UNANSWERED")', "if target[pair] not in first: continue"),
    ("repeat without target skipped", 'need(pair in target, "F_REPEAT_WITHOUT_TARGET")', "if pair not in target: continue"),
    ("controls count as targets", 'if (p, role) == (1, "target")}', "if p == 1}"),
    ("duplicate names accepted", "need(len({k for k, _ in pairs}) == len(pairs)", "need(True"),
    ("qid formula not checked", "need(q == want", "need(True"),
    ("part counts not checked", "need(sum(p == part for p, _, _ in key.values()) == n", "need(True"),
    ("target count not checked", "need(sum((p, r) ==", "need(True or sum((p, r) =="),
    ("role not checked", "and role in ROLES[part]", ""),
    ("pair not checked", "need(all(isinstance(x, str) and x for x in pair)", "need(True"),
    ("torn last line accepted", 'need(raw.endswith(b"\\n")', "need(True"),
    ("existing output overwritten", "need(not os.path.lexists(out)", "os.path.lexists(out) and os.unlink(out)\n    need(True"),
    ("output in the label tree", 'need(not any(p.startswith("vsps_labels") for p in out.resolve().parts)', "need(True"),
    ("file name not checked", 'need(re.fullmatch(r"labels_PI\\.', 'need(True or re.fullmatch(r"labels_PI\\.'),
    ("fault message leaks data", 'print("FAULT", type(e).__name__)', 'print("FAULT", e)'),
    ("figure printed", 'print("WROTE", digest)', 'print("WROTE", digest, Path(a.out).read_text())'),
    ("temporary file left", "        os.unlink(tmp)", "        pass"),
    ("writable result", "0o444", "0o644"),
    ("sha pins not checked", "need((a.labels_part1_sha, a.labels_final_sha, a.key_sha) == PINS", "need(True"),
    ("output path not pinned", "need(out.absolute() == OUT", "need(True"),
    ("part 3 in the scored copy accepted", "need(all(key[q][0] != 3 for q, _ in r1)", "need(True"),
    ("wrong pin", "d338896f4c0c", "d338896f4c0d"),
    ("relay split by first line", "{q: i for i, (q, _) in enumerate(r2)}", "{q: len(r2) - 1 - i for i, (q, _) in enumerate(r2[::-1])}"),
    ("relay index off by one line", "i >= len(r1)", "i > len(r1)"),
    ("relay split over part 1", "for p in (2, 3)}", "for p in (1, 3)}"),
    ("answered at relay from the final copy", "for q in first)", "for q in last)"),
    ("part 3 from the tail in reverse", "dict(r1), dict(r2)", "dict(r1), dict(reversed(r2[len(r1):]))"),
    ("bool part accepted", "type(part) is int and ", ""),
    ("output path not resolved", "out.resolve().parts", "out.absolute().parts"),
]


def main():
    d = Path(tempfile.mkdtemp(prefix="syn_", dir=HERE))
    try:
        p = d / "base"
        p.mkdir()
        bad, n = checks(load(SRC, p / "src.py"), p)
        assert not bad, bad
        print(f"unmutated source: PASS ({n} worlds)")
        alive = []
        for i, (name, a, b) in enumerate(MUTANTS):
            assert SRC.count(a) == 1, f"mutant text not unique: {name}"
            src = SRC.replace(a, b)
            assert src != SRC, name
            q = d / f"m{i}"
            q.mkdir()
            bad, _ = checks(load(src, q / "src.py"), q)
            print("KILLED" if bad else "ALIVE ", name, "|", bad[0] if bad else "")
            if not bad:
                alive.append(name)
            shutil.rmtree(q)
        print(f"mutants killed: {len(MUTANTS) - len(alive)} of {len(MUTANTS)}")
        return 1 if alive else 0
    finally:
        shutil.rmtree(d, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
