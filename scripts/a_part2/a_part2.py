#!/usr/bin/env python3
"""Paper A, A-CERT part 2 (registration v1.1 section 10, row "Part 2"): P_c over mapped and unmapped classes; H2 and H3
repeated; secondary; single annotator. DESIGN.md quotes every clause.

  freeze   label-free: the certificate side (cells, verdicts, w*, budgets, phi1, phi2) on the all-class sets, written
           once to FREEZE_PART2.json; its sha256 goes on the decisions log before `score` (registration section 8).
           First the whole of `score` after the label read is passed through with made-up answers on the real world
           (DRY), and the figures are dropped: whatever fails on a shape fails here
  score --labels-part1 L1 --labels-final L2 --key K
           once: every check, then every statistic in memory, then one write; on any fault nothing is written

Every registered quantity is computed by the committed scripts/a_cert/a_cert.py (freeze_core, score_core, h3_row,
sys_cell, beta_B, counts, pc_ends, fam_slopes), imported at its pinned sha; the key and label parsers are those of
scripts/a_repeat. The only new inputs to them are the class sets (every class a system or a reference names) and the
part-2 answers. Run with
  OMP_NUM_THREADS=2 nice -n 15 ~/.venvs/c_stage1_lists/bin/python -I -B scripts/a_part2/a_part2.py <mode>
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import sys
import types
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SELF = "scripts/a_part2/a_part2.py"


def load_pinned(rel: str, want: str):
    """Import a committed script from the bytes whose sha256 is checked; a changed script never executes."""
    raw = (ROOT / rel).read_bytes()
    if hashlib.sha256(raw).hexdigest() != want:
        raise SystemExit(f"refused: {rel} differs from its pin")
    mod = types.ModuleType(Path(rel).stem)
    mod.__file__ = str(ROOT / rel)
    exec(compile(raw, mod.__file__, "exec"), mod.__dict__)
    return mod


A_CERT, REPEAT = "scripts/a_cert/a_cert.py", "scripts/a_repeat/repeat_agreement.py"
A = load_pinned(A_CERT, "2e872588baf6109fad20111aecd25e2504fd0096f9033a95649027a2eed46cf4")
R = load_pinned(REPEAT, "5aa407d2623ab1b6c906d19c91de70d5bb62d8ccdc51eeb20f460e45cd3e70a4")
need = R.need

PLAN = f"{A.PLAN_DIR}/XM600_GOLD_COMPLETION_PLAN_v1_1.md"
TEXTS = {A.REG: A.SHA_REG, PLAN: "8ad28f67fe4fbc3e026a60051dee7fc3c3ee61c94d2d1d4f51deb4779bf6f578"}
FREEZE1 = (ROOT / A.P_REAL["freeze"], "c51ea7dc85d13b2f9827732f38218d41f26d877b06427bae02417e50482c3ae2")
RESULT1 = (ROOT / A.P_REAL["result"], "7492a16c692d3fd5ed28c4b8eaeab91766544ec5bd4ebe307a48537469d80957")
# scored copy (OPS-1112ch), final copy (OPS-1114ac), key (plan section 8): the constants of scripts/a_repeat
PIN_L1, PIN_L2, PIN_KEY = R.PINS
LOG = ROOT / A.P_REAL["log"]
OUT = Path.home() / "vsps_out/a_part2_run"
F_FREEZE, F_RESULT = OUT / "FREEZE_PART2.json", OUT / "A_CERT_PART2_RESULT.json"
COPY = "data/results/a_cert_part2/FREEZE_PART2.json"  # the committed byte copy of F_FREEZE (registration section 8)
N_IMG = (600, 537)  # I600, I537 (registration section 1)

WORDS = {
    "label": "single annotator; new labels on previously analysed captions; secondary (registration v1.1 section 10, "
             "part 2: mapped and unmapped classes together)",
    "two_annotator_condition": "the registered condition on these rows, the part-2 target kappa (0.60; plan v1.1 "
                               "section 4), was not computed; it was not applied: no row was kept or turned into a "
                               "sensitivity analysis by it",
    "order": "the annotator was told the registered verdicts of part 1 on 2026-11-12 (UTC), after part 1 and before part "
             "2 was finished; some part-2 answers were given before that and some after (counts: the CC-369 W1 counts "
             "of the repeat run), and no row separates them",
    "certificate_side": "rows H2a, H2b and H3: cells, budgets, certified set, w* and phi over all classes were computed "
                        "without labels by the unchanged code of part 1 and pinned after the part-1 results were known "
                        "and before any part-2 answer entered a figure; the mapped pairs and their answers are those "
                        "of part 1, so only the unmapped part is new",
    "readings": "the registration does not write out the class sets of the repeat; rows H2a, H2b and H3 use mapped and "
                "unmapped classes on both sides (ruling CC-588); the other readings of H2a and H3 are printed beside",
    "not_a_prediction_of_the_seven": "the rule labels repeat the rules of H2a, H2b and H3; they are secondary and are "
                                     "not among the seven registered predictions of part 1, which do not change"}
LATER = ("not in the pinned freeze; the run computes them by the functions of part 1, under rules ruled before it "
         "(CC-588), when the part-1 results were already known")
ROW_WORDS = {  # what is said differently on one row
    "P_c": {"certificate_side": "no certificate side; the mapped answers are those of part 1, so only the unmapped part "
                                "is new"},
    "H2a_other_reading": {
        "label": WORDS["label"].replace("mapped and unmapped classes together",
                                        "truth over mapped and unmapped classes, certified set over mapped classes"),
        "certificate_side": "certified set, direction, w*, w_ev and null rules are those of FREEZE.json (mapped classes), "
                            "pinned on 2026-11-11 (UTC) before the part-1 labels were scored; only the truth is over "
                            "mapped and unmapped classes; the mapped answers are those of part 1",
        "readings": "other reading of H2a, printed beside the main row, which uses mapped and unmapped classes on both "
                    "sides (ruling CC-588)"},
    "H3_other_reading": {
        "label": WORDS["label"].replace("mapped and unmapped classes together", "unmapped pairs only"),
        "certificate_side": f"phi of the unmapped pairs are label-free and {LATER}; no mapped pair and no part-1 answer "
                            "enters",
        "readings": "other reading of H3, printed beside the main row, which uses mapped and unmapped classes together "
                    "(ruling CC-588)"},
    "H3_secondary": {
        "certificate_side": f"all system-named pairs: phi are label-free and {LATER}; D_L: every count, phi included, is "
                            "over completed-present pairs and uses the answers; the mapped answers are those of part 1"},
    "I537_sensitivity": {
        "certificate_side": f"phi, U, f1 and the budgets on I537 are label-free and {LATER}; the mapped answers are those "
                            "of part 1"}}
H2A_KEYS = ("label", "n_cert", "n_other", "n_excluded", "n_cert_unconfirmed", "limit", "V_c", "V_n",
            "Vc_minus_Vn_ci95", "exact_lower_limit", "refuted_by_error_rule", "nulls", "margin_beats_certificate",
            "secondary_by_w", "cross_family_secondary", "pairs")
FREEZE_PAIR_KEYS = ("idx", "A", "B", "scope", "n_images", "cells", "cref", "w_star", "dabs", "n_better", "n_worse")
FREEZE_KEYS = ("constants", "refs_draw", "nulls_w0", "certified_by_w_within", "w_ev", "h2a_declared",
               "h2a_evaluable_w0", "intervals_44", "h2b_declared", "h3")
DRY = ("YNUA", "Y", "N", "U")  # made-up answers, repeated over the sorted named pairs
STAGE = ["label-free"]


def plain(x):
    return json.loads(json.dumps(x, default=float))


def canon(x) -> str:
    return json.dumps(plain(x), sort_keys=True)


def extend(w: dict) -> dict:
    """The same world over mapped and unmapped classes: every class that a system or a reference names. Images,
    references, Open Images statuses (none for an unmapped class) and bootstrap streams are unchanged."""
    vm = set(w["vm"]).union(*(m for s in w["sys"] for m in w["ms_all"][s]), *(r for rs in w["refs_all"] for r in rs))
    return {**w, "vm": vm, "ms": w["ms_all"]}


def named_pairs(w: dict) -> tuple[set, set]:
    """Label-free: (mapped named pairs without an Open Images status, unmapped named pairs) = parts 1 and 2 targets."""
    t1, t2 = set(), set()
    for k, i in enumerate(w["ids"]):
        for c in set().union(*(w["ms_all"][s][k] for s in w["sys"]), *w["refs_all"][k]):
            if c not in w["vm"]:
                t2.add((i, c))
            elif c not in w["oi"][k]:
                t1.add((i, c))
    return t1, t2


def check_key(key: dict, w: dict) -> None:
    got = tuple({pair for part, role, pair in key.values() if (part, role) == (p, "target")} for p in (1, 2))
    need(got == named_pairs(w), "F_KEY_IS_NOT_THE_NAMED_PAIRS")


def answers(raw1: bytes, raw2: bytes, key: dict) -> dict:
    """(part, pair) -> answer of every part-1 and part-2 target. CC-369 W11: part 1 from the scored copy, part 2 from
    the final copy, which extends it; the last line of a question is its answer; partial labels are refused."""
    need(raw2.startswith(raw1), "F_FINAL_DOES_NOT_EXTEND_SCORED")
    src = {1: dict(R.rows(raw1, key)), 2: dict(R.rows(raw2, key))}
    out = {}
    for q, (part, role, pair) in key.items():
        if part in src:
            need(q in src[part], f"F_PART{part}_UNANSWERED")
            if role == "target":
                out[(part, pair)] = src[part][q]
    return out


def as_part1(ans: dict, parts: tuple) -> tuple[dict, dict]:
    """The key and answers of these parts in the form a_cert.human reads (it takes part-1 targets only)."""
    qs = {f"{p}|{i}|{c}": ({"image": i, "class": c, "part": 1, "role": "target"}, a)
          for (p, (i, c)), a in ans.items() if p in parts}
    return {q: k for q, (k, _) in qs.items()}, {q: a for q, (_, a) in qs.items()}


def digest(r: dict) -> str:
    """The label-derived counts and labels of H3, H2b and H2a, as the part-1 result holds them."""
    return canon({"H3": {k: r["H3"][k] for k in ("phi1", "phi2", "X", "X_hi", "n_ref_named_completed_absent", "label")},
                  "H2b": {s: {k: x[k] for k in ("x", "x_hi", "U", "f1", "covered")}
                          for s, x in r["H2b"]["systems"].items()}, "H2b_label": r["H2b"]["label"],
                  "H2a": [[p[k] for k in ("idx", "verdict", "confirmed")] for p in r["H2a"]["pairs"]],
                  "H2a_label": r["H2a"]["label"]})


def pc_rows(w2: dict, h: dict) -> dict:
    """Plan section 5: completed precision (in points) over named mapped and unmapped classes, with the remainder ends.
    The point on both image sets; the interval is the registered bootstrap of the family on its own image set."""
    out = {}
    for fam in ("Q25", "Q3"):
        cn = {s: A.counts(w2, s, h) for s in w2["fam"][fam]}
        r = A.fam_slopes(w2, fam, {s: (c["hy"], c["hn"]) for s, c in cn.items()})
        for s, c in cn.items():
            row = {"family": fam, "ci95_family_image_set": r["ci"](r["per"][s]["P"][1])}
            for name, idx in (("I600", w2["idx"]["Q25"]), ("I537", w2["idx"]["Q3"])):
                e = A.pc_ends(c, np.ones((1, len(idx))), idx)
                row[name] = {"P_c": 100 * e["reg"][0], "P_c_lo": 100 * e["lo"][0], "P_c_hi": 100 * e["hi"][0],
                             "counts": {k: int(v[idx].sum()) for k, v in c.items()}}
            need(abs(row["I600" if fam == "Q25" else "I537"]["P_c"] - r["per"][s]["P"][0]) < 1e-9, "F_P_C_DIFFERS")
            out[s] = row
    return out


def twelve_rows(w2: dict, h: dict, idx, drop=frozenset()) -> dict:
    """H2b and H3 on one image set, without rule labels. Same functions as score_core; N_s counts through a_cert.counts
    on the sets without the reference-named classes. H3's stream is the registered call with n = len(idx). drop: classes
    left out of H3's universe (the other reading of H3: the unmapped pairs only)."""
    gr = A.gold_ref(A.draw_two(w2["refs_all"], w2["ids"])[0], w2["vm"])
    rest = {**w2, "ms": {s: [m - g["kp"] for m, g in zip(w2["ms"][s], gr)] for s in w2["sys"]}}
    rows = {}
    for s in w2["sys"]:
        c, n = A.sys_cell(w2["ms"], s, gr, idx), {k: int(v[idx].sum()) for k, v in A.counts(rest, s, h).items()}
        x, xh = n["pm"] + n["hy"], n["pm"] + n["hy"] + n["rem"]
        b = {str(wv): (None if wv == 0 else A.beta_B(c, wv, A.ALPHA_S)) for wv in A.GRID}
        rows[s] = {"x": x, "x_hi": xh, "U": c["U"], "f1": c["f1"], "beta": b, "covered": xh <= math.floor(b[str(A.W0)]),
                   "w_hat": c["f1"] / (c["f1"] + 2 * x) if c["f1"] + x else None}
    nu = [set().union(*(w2["ms"][s][k] for s in w2["sys"])) - set(o) - drop for k, o in enumerate(w2["oi"])]
    Wb = w2["boot_weights"](len(idx), np.random.default_rng(A.SEED), A.B_TRUTH)
    h3 = A.h3_row(w2, gr, h, nu, Wb, idx)
    h3.pop("reading_no_verdict")
    h3["n_ref_named_completed_absent"] = int(sum(w2["oi"][k].get(c) == "absent" or h.get((w2["ids"][k], c)) == "N"
                                                 for k in idx for c in gr[k]["kp"]))
    return {"H2b": {"systems": rows, "n_covered": sum(r["covered"] for r in rows.values()),
                    "n_binding": sum(math.floor(r["beta"][str(A.W0)]) < r["U"] for r in rows.values())}, "H3": h3}


def check_same(mine: dict, r: dict) -> None:
    """On I600 twelve_rows must give score_core's H2b and H3 in every field that both hold."""
    need(canon(mine["H3"]) == canon({k: r["H3"][k] for k in mine["H3"]}) and canon(mine["H2b"]) == canon(
        {"systems": {s: {k: r["H2b"]["systems"][s][k] for k in x} for s, x in mine["H2b"]["systems"].items()},
         **{k: r["H2b"][k] for k in ("n_covered", "n_binding")}}), "F_ROWS_DIFFER")


def compute(w: dict, fz1: dict, w2: dict, fz2: dict, ans: dict, part1: str | None) -> dict:
    """All rows in memory. part1 = the digest of the committed part-1 result; None in a dry pass."""
    got = digest(A.score_core(w, fz1, *as_part1(ans, (1,))))
    need(part1 is None or got == part1, "F_PART1_NOT_REPRODUCED")
    key12, ans12 = as_part1(ans, (1, 2))
    r = A.score_core(w2, fz2, key12, ans12)
    h, _ = A.human(key12, ans12, w["syn"])
    check_same(twelve_rows(w2, h, w2["idx"]["Q25"]), r)
    # other reading of H2a: certified set and orientation of FREEZE.json (mapped classes), truth over all classes
    r2 = A.score_core(w2, {**fz1, "slopes": fz2["slopes"]}, key12, ans12)
    h3u = twelve_rows(w2, h, w2["idx"]["Q25"], w["vm"])["H3"]
    h3u.pop("n_ref_named_completed_absent")  # not a count of the unmapped pairs
    h3s = {k: {**v, "label_row": f"secondary (v1.1 section 6, H3), over mapped and unmapped classes; {t}"}
           for k, v, t in (("H3_all_system_named", r["secondary"]["H3_all_system_named"], "no verdict"),
                           ("D_L", r["secondary"]["D_L"], 'only "consistent" can be read'))}
    rows = {"P_c": {"unit": "points (percent)", "systems": pc_rows(w2, h)},
            "H2a": {k: r["H2a"].get(k) for k in H2A_KEYS}, "H2b": r["H2b"], "H3": r["H3"],
            "H2a_other_reading": {"label_row": "other reading: certified set of FREEZE.json (mapped classes), "
                                               "truth over mapped and unmapped; that freeze fixes the label of the row",
                                  **{k: r2["H2a"].get(k) for k in H2A_KEYS}},
            "H3_other_reading": {"label_row": "other reading: H3 on the unmapped pairs only; no verdict", **h3u},
            "H3_secondary": h3s,
            "I537_sensitivity": {"label_row": "sensitivity (v1.1 section 1), no verdict",
                                 **twelve_rows(w2, h, w2["idx"]["Q3"])}}
    return plain({k: {"words": {**WORDS, **ROW_WORDS.get(k, {})}, **v} for k, v in rows.items()})


def dry_answers(w: dict, pattern: str) -> dict:
    """Label-free: made-up answers on every named pair, through the same parser and the same byte form as the labels."""
    key, part = {}, {1: b"", 2: b""}
    for p, pairs in zip((1, 2), named_pairs(w)):
        for n, pair in enumerate(sorted(pairs)):
            key[f"{p}-{n}"] = (p, "target", pair)
            part[p] += (json.dumps({"qid": f"{p}-{n}", "label": pattern[n % len(pattern)], "annotator": "PI",
                                    "t_server": "", "ms_on_screen": 0}) + "\n").encode()
    return answers(part[1], part[1] + part[2], key)


def prepare(patterns: tuple) -> tuple:
    """Every label-free check and quantity, then the dry passes: the whole analysis on made-up answers with the real
    world's shapes, figures dropped. Nothing here can open a label or key file (audit hook of a_cert)."""
    need(all(A.committed(x) for x in (SELF, A_CERT, REPEAT, *TEXTS)), "F_NOT_AT_HEAD")
    need(all(A.sha(ROOT / x) == want for x, want in TEXTS.items()), "F_REGISTERED_TEXT")
    fz1 = json.loads(R.read_pinned(*FREEZE1))
    w = A._load_world()
    need(w["pins"] == fz1["pins"], "F_WORLD_PINS")
    need((len(w["ids"]), len(w["idx"]["Q3"])) == N_IMG, "F_IMAGE_SETS")
    w2 = extend(w)
    fz2 = plain(A.freeze_core(w2))  # faults on a C-ref certificate at w = 0 (addendum VP v1.1, V.4a)
    rec = {"schema": "vsps.a_cert_part2.freeze.v1", "status": "development (no labels)", "pins": w["pins"],
           **{k: fz2[k] for k in FREEZE_KEYS}, "pairs": [{k: p[k] for k in FREEZE_PAIR_KEYS} for p in fz2["pairs"]],
           "provenance": provenance()}
    for pat in patterns:
        canon(compute(w, fz1, w2, fz2, dry_answers(w, pat), None))
    return w, fz1, w2, fz2, plain(rec)


def provenance() -> dict:
    return {"script_sha256": A.sha(__file__), "a_cert_sha256": A.sha(A.__file__),
            "a_repeat_sha256": A.sha(R.__file__), "registration_sha256": A.SHA_REG, "plan_sha256": TEXTS[PLAN],
            "freeze1_sha256": FREEZE1[1], "result1_sha256": RESULT1[1]}


def check_out(p: Path) -> None:
    need(not os.path.lexists(p), "F_OUTPUT_EXISTS")
    need(not any(x.startswith("vsps_labels") for x in p.resolve().parts), "F_OUTPUT_IN_LABEL_TREE")


def freeze() -> str:
    check_out(F_FREEZE)
    need(not os.path.lexists(F_RESULT), "F_RESULT_EXISTS")
    return R.write_new(F_FREEZE, prepare(DRY)[4])


def score(a) -> str:
    check_out(F_RESULT)
    for p in (a.labels_part1, a.labels_final):
        need(re.fullmatch(r"labels_PI\.[0-9A-Za-z]+\.jsonl", Path(p).name), "F_LABEL_FILE_NAME")
    raw_fz = F_FREEZE.read_bytes()
    h = hashlib.sha256(raw_fz).hexdigest()
    need(any("FREEZE_PART2" in ln and h in ln for ln in LOG.read_text(encoding="utf-8").splitlines()),
         "F_FREEZE2_NOT_ON_LOG")
    need(A.committed(COPY) and A.sha(ROOT / COPY) == h, "F_FREEZE2_NOT_COMMITTED")
    part1 = digest(json.loads(R.read_pinned(*RESULT1)))
    w, fz1, w2, fz2, rec = prepare(DRY[:1])
    need(canon(json.loads(raw_fz)) == canon(rec), "F_FREEZE2_DIFFERS")  # the certified set is the pinned one
    A._LABEL_OK.update(os.path.abspath(p) for p in (a.labels_part1, a.labels_final, a.key))
    key = R.read_key(R.read_pinned(a.key, PIN_KEY))
    check_key(key, w)
    STAGE[0] = "after-labels"
    ans = answers(R.read_pinned(a.labels_part1, PIN_L1), R.read_pinned(a.labels_final, PIN_L2), key)
    A._LABEL_OK.clear()
    res = {"schema": "vsps.a_cert_part2.result.v1", "words": WORDS, "rows": compute(w, fz1, w2, fz2, ans, part1),
           "provenance": {**provenance(), "freeze2_sha256": h, "labels_part1_sha256": PIN_L1,
                          "labels_final_sha256": PIN_L2, "key_sha256": PIN_KEY}}
    return R.write_new(F_RESULT, res)


def main(argv: list) -> int:
    ap = argparse.ArgumentParser(allow_abbrev=False)
    sub = ap.add_subparsers(dest="mode", required=True)
    sub.add_parser("freeze", allow_abbrev=False)
    sc = sub.add_parser("score", allow_abbrev=False)
    for name in ("labels-part1", "labels-final", "key"):
        sc.add_argument("--" + name, required=True)
    a = ap.parse_args(argv)
    STAGE[0] = "label-free"
    try:
        sha = freeze() if a.mode == "freeze" else score(a)
    except R.Fault as e:
        print("FAULT", e, STAGE[0])  # a fixed code, never data
        return 2
    except BaseException as e:  # noqa: BLE001  the message may hold a question id or a path: class name only
        print("FAULT", type(e).__name__, STAGE[0])
        return 2
    finally:
        A._LABEL_OK.clear()
    print("WROTE", sha)  # no figure is printed: the result needs its own read
    return 0


if __name__ == "__main__":
    sys.addaudithook(A._audit)
    raise SystemExit(main(sys.argv[1:]))
