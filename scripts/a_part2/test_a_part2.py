#!/usr/bin/env python3
"""python3 -I -B test_a_part2.py [RECORD.json] : synthetic worlds, then every mutant must fail a named check.

Reads code files only (RUN_TESTS.md); no real data, label, key, result or log file. The expected figures come from the
plain reference below, which shares no code with a_cert.py except the registered draw of the two references."""
import contextlib
import copy
import hashlib
import io
import json
import math
import random
import sys
import tempfile
import traceback
from fractions import Fraction as Fr
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FILE = HERE / "a_part2.py"
SRC = FILE.read_text(encoding="utf-8")
sys.dont_write_bytecode = True
GRID = ("0.0", "0.1", "0.2", "0.3", "0.5")
MEMO = {}


def load(src):
    ns = {"__name__": "under_test", "__file__": str(FILE)}
    exec(compile(src, str(FILE), "exec"), ns)
    return ns


NS0 = load(SRC)
A0 = NS0["A"]
BR = A0.test_mods()
sha = lambda b: hashlib.sha256(b).hexdigest()  # noqa: E731
qid = lambda p, i, c: sha(f"20261111|{p}|{i}|{c}".encode())[:12]  # noqa: E731
STREAM = {}
LAST = [""]  # what the program printed last (synthetic data only)
plain = lambda x: json.loads(json.dumps(x, default=float))  # noqa: E731


# ------------------------------------------------------------------------------------------------ synthetic world
def cached(k, fn):
    if k not in STREAM:
        STREAM[k] = fn()
    return STREAM[k]


def make_world(tie=False, mute=False, twins=False):
    """a_cert.fixture (40 images, 12 systems, 8 mapped classes, unmapped u0) plus unmapped u1..u4 and uR, a class that
    only references name. tie: one Q3 system repeats another (ABSTAIN pair). mute: one system names nothing. twins:
    the references of an image are equal, so f1 = 0 and the budgets bind."""
    w = A0.fixture(BR)
    draw = w["boot_weights"]
    w["boot_weights"] = lambda n, rng, B: cached((n, B, str(rng.bit_generator.state)), lambda: draw(n, rng, B))
    rnd = random.Random(99)
    for j, s in enumerate(w["sys"]):
        for m in w["ms_all"][s]:
            m |= {c for c in ("u1", "u2", "u3", "u4") if rnd.random() < 0.1 + 0.05 * (j % 7)}
    for k, rs in enumerate(w["refs_all"]):
        for r in rs:
            r |= {c for c in ("u1", "u2", "u3", "u4") if rnd.random() < 0.4}
            if 10 <= k < 30:
                r.add("uR")
    if twins:
        w["refs_all"] = [[set().union(*rs) for _ in rs] for rs in w["refs_all"]]
    if tie:
        a, b = w["fam"]["Q3"][:2]
        w["ms_all"][b], w["ms"][b] = copy.deepcopy(w["ms_all"][a]), copy.deepcopy(w["ms"][a])
        w["ctx"]["Q3"]["rows"][b] = w["ctx"]["Q3"]["rows"][a]
    if mute:
        s = w["fam"]["Q25"][0]
        w["ms_all"][s], w["ms"][s] = [set() for _ in w["ids"]], [set() for _ in w["ids"]]
    return w


def make_key(w):
    named = {(i, c) for k, i in enumerate(w["ids"]) for s in w["sys"] for c in w["ms_all"][s][k]}
    named |= {(i, c) for k, i in enumerate(w["ids"]) for r in w["refs_all"][k] for c in r}
    pos = {i: k for k, i in enumerate(w["ids"])}
    rows = []
    for i, c in sorted(named):
        st = w["oi"][pos[i]].get(c)
        rows.append((2, i, c, "target") if c not in w["vm"] else
                    (1, i, c, {None: "target", "present": "ctrl_present", "absent": "ctrl_absent"}[st]))
    t1 = [(i, c) for p, i, c, r in rows if (p, r) == (1, "target")]
    rows += [(3, i, c, "repeat") for i, c in t1[:10]]
    return {qid(p, i, c): {"image": i, "class": c, "part": p, "role": r, "bucket": "x", "named_by": []}
            for p, i, c, r in rows}


def make_answers(key, p2="rand", seed=5, other=None):
    """(scored copy, tail) as (qid, label) rows, and the answers that must count. Some part-2 questions are answered
    before the end of the scored copy and changed after it; some part-1 questions are changed after it (ignored)."""
    rnd = random.Random(seed)
    draw = lambda: rnd.choices("YNUA", (45, 35, 12, 8))[0]  # noqa: E731
    flip = {"Y": "N", "N": "Y", "U": "Y", "A": "N"}
    l1, l2, want = [], [], {}
    for n, (q, k) in enumerate(sorted(key.items())):
        a = draw()
        if k["part"] == 1:
            if n % 5 == 0:
                l1.append((q, flip[a]))
            if k["role"] != "target" and other:
                a = other
            l1.append((q, a))
            if n % 4 == 0:
                l2.append((q, flip[a]))
        elif k["part"] == 2:
            a = a if p2 == "rand" else p2
            if n % 3 == 0:
                l1.append((q, flip[a]))
            if n % 7 == 0:
                l2.append((q, flip[a]))
            l2.append((q, a))
        else:
            l2.append((q, other or a))
        if k["role"] == "target":
            want[(k["image"], k["class"])] = a
    return l1, l2, want


def row(q, a, who="PI", **kw):
    return json.dumps({"qid": q, "label": a, "annotator": who, "t_server": "t", "ms_on_screen": 1, **kw})


def lines(rs):
    return "".join((r if isinstance(r, str) else row(*r)) + "\n" for r in rs).encode()


# ------------------------------------------------------------------------------------------------ plain reference
def beta(f1):
    """The V-B budget at w0 = 0.20, alpha_S = 0.025 (registration section 4.2), written out."""
    c, L = 0.8 / 0.4, math.log(2 / 0.025)
    fp = f1 + L + math.sqrt(L * L + 2 * L * f1)
    t = (1 + c) * L / 3
    return c * f1 + t + math.sqrt(t * t + 2 * c * (1 + c) * fp * L)


def reference(w, want):
    n, two = len(w["ids"]), A0.draw_two(w["refs_all"], w["ids"])[0]
    sets = {"I600": list(range(n)), "I537": [int(k) for k in w["idx"]["Q3"]]}
    st = lambda k, c: w["oi"][k].get(c) or {"Y": "present", "N": "absent"}.get(want.get((w["ids"][k], c)))  # noqa: E731
    tally = lambda s, ks: [sum(st(k, c) == v for k in ks for c in w["ms_all"][s][k])  # noqa: E731
                           for v in ("present", "absent", None)]
    cnt = {(s, x): tally(s, ks) for s in w["sys"] for x, ks in sets.items()}
    ends = lambda p, a, r: (Fr(p, p + a) if p + a else None, Fr(p, p + a + r), Fr(p + r, p + a + r))  # noqa: E731
    out = {"cnt": cnt, "ends": {k: ends(*v) for k, v in cnt.items() if sum(v)}, "two": two, "sets": sets}
    for x, ks, drop in (*((x, ks, set()) for x, ks in sets.items()), ("unmapped", sets["I600"], w["vm"])):
        nu = {k: {c for s in w["sys"] for c in w["ms_all"][s][k]} - set(w["oi"][k]) - drop for k in ks}
        once = {k: two[k][0] ^ two[k][1] for k in ks}
        both = {k: two[k][0] & two[k][1] for k in ks}
        miss = {k: nu[k] - two[k][0] - two[k][1] for k in ks}
        p1, p2 = sum(len(nu[k] & once[k]) for k in ks), sum(len(nu[k] & both[k]) for k in ks)
        X = sum(st(k, c) == "present" for k in ks for c in miss[k])
        hi = X + sum(st(k, c) is None for k in ks for c in miss[k])
        f0 = p1 ** 2 / (4 * p2) if p2 else p1 * max(p1 - 1, 0) / 4
        rng, n_x = np.random.default_rng(20261111), len(ks)
        W = np.array([np.bincount(rng.integers(0, n_x, n_x), minlength=n_x) for _ in range(2000)], float)
        g1, g2, gX, gu = (W @ np.array(v, float) for v in (
            [len(nu[k] & once[k]) for k in ks], [len(nu[k] & both[k]) for k in ks],
            [sum(st(k, c) == "present" for c in miss[k]) for k in ks],
            [sum(st(k, c) is None for c in miss[k]) for k in ks]))
        gf = np.where(g2 > 0, g1 ** 2 / (4 * np.maximum(g2, 1)), g1 * np.maximum(g1 - 1, 0) / 4)
        cis = [np.percentile(v, [2.5, 97.5]) for v in (gX - gf, gX + gu - gf)]
        refabs = sum(st(k, c) == "absent" for k in ks for c in two[k][0] | two[k][1])
        b = {}
        for s in w["sys"]:
            N = [(k, c) for k in ks for c in w["ms_all"][s][k] - two[k][0] - two[k][1]]
            f1 = sum(len(w["ms_all"][s][k] & once[k]) for k in ks)
            xx = sum(st(k, c) == "present" for k, c in N)
            xh = xx + sum(st(k, c) is None for k, c in N)
            b[s] = (xx, xh, len(N), f1, xh <= math.floor(beta(f1)))
        out[x] = {"H3": (p1, p2, X, hi, f0, refabs), "H2b": b, "ci": cis}
    return out


def ref_pairs(w, ref):
    """Verdict at w0, orientation and confirmed status of the 66 pairs, in the order of BUILD.json's systems."""
    two, res = ref["two"], []
    for a in range(len(w["sys"])):
        for b in range(a + 1, len(w["sys"])):
            S = (w["sys"][a], w["sys"][b])
            q25 = [s in w["fam"]["Q25"] for s in S]
            scope = "cross" if q25[0] != q25[1] else "Q25" if q25[0] else "Q3"
            ks = ref["sets"]["I600" if scope == "Q25" else "I537"]
            m = [w["ms_all"][s] for s in S]
            N = [sum(len(x[k]) for k in ks) for x in m]
            T = [sum(len(x[k] & (two[k][0] | two[k][1])) for k in ks) for x in m]
            if not all(N):
                res.append((scope, "NOT DEFINED", False))
                continue
            p = [Fr(t, x) for t, x in zip(T, N)]
            if p[0] == p[1]:
                res.append((scope, "ABSTAIN", False))
                continue
            A, B = (0, 1) if p[0] > p[1] else (1, 0)

            def cap(cell):
                U = sum(len(cell(k) - two[k][0] - two[k][1]) for k in ks)
                return min(U, math.floor(beta(sum(len(cell(k) & (two[k][0] ^ two[k][1])) for k in ks))))
            XB, XS = cap(lambda k: m[B][k] - m[A][k]), cap(lambda k: m[A][k] & m[B][k])
            worst = min(Fr(T[A] + s, N[A]) - Fr(T[B] + XB + s, N[B]) for s in (0, XS))
            e = [ref["ends"][(S[j], "I600" if scope == "Q25" else "I537")] for j in (A, B)]
            conf = all(x is not None and y is not None and x > y for x, y in zip(*e))
            res.append((scope, "CERTIFIED" if worst > 0 else "NOT CERTIFIED", conf))
    return res


def ref_ci(w, want, s):
    """P_c interval of one system: registered family stream, percentile 2.5 and 97.5 (registration section 2)."""
    st = lambda k, c: w["oi"][k].get(c) or {"Y": "present", "N": "absent"}.get(want.get((w["ids"][k], c)))  # noqa: E731
    P = np.array([sum(st(k, c) == "present" for c in m) for k, m in enumerate(w["ms_all"][s])], float)
    K = np.array([sum(st(k, c) is not None for c in m) for k, m in enumerate(w["ms_all"][s])], float)
    if s in w["fam"]["Q25"]:
        ix = w["ctx"]["Q25"]["idx_boot"][:500]
        d = P[ix].sum(1) / K[ix].sum(1)
    else:
        W, ix = w["ctx"]["Q3"]["W"], w["idx"]["Q3"]
        d = (W @ P[ix]) / (W @ K[ix])
    return np.percentile(100 * d, [2.5, 97.5])


# ------------------------------------------------------------------------------------------------ one run of the modes
def wkey(w):
    return sha(json.dumps([sorted(w["vm"]), {s: [sorted(x) for x in w["ms"][s]] for s in w["sys"]},
                           [[sorted(r) for r in rs] for rs in w["refs_all"]], w["oi"],
                           [[int(k) for k in w["idx"][f]] for f in ("Q25", "Q3")]], sort_keys=True).encode())


def memo(name, w, *rest):
    k = (name, wkey(w), sha(json.dumps(plain(list(rest)), sort_keys=True).encode()))
    if k not in MEMO:
        MEMO[k] = getattr(A0, name)(w, *rest)
    return copy.deepcopy(MEMO[k])


WORLDS = {n: make_world(**kw) for n, kw in (("base", {}), ("tie", {"tie": True}), ("mute", {"mute": True}),
                                         ("twins", {"twins": True}))}
KEYS = {n: make_key(w) for n, w in WORLDS.items()}


def base_result(w, want):
    key1 = {str(n): {"image": i, "class": c, "part": 1, "role": "target"} for n, (i, c) in enumerate(sorted(want))
            if c in w["vm"]}
    ans1 = {q: want[(k["image"], k["class"])] for q, k in key1.items()}
    fz1 = plain(memo("freeze_core", w))
    return fz1, plain(memo("score_core", w, fz1, key1, ans1))


FIRST = {n: base_result(WORLDS[n], make_answers(KEYS[n])[2]) for n in ("base", "tie", "twins")}


class Run:
    """One temporary folder, the patched module, `freeze`, the log line, `score`."""

    def __init__(self, m, d, world="base", key=None, l1=None, l2=None, p2="rand", other=None, **kw):
        w, self.m = WORLDS[world], m
        k0 = KEYS[world]
        a1, a2, self.want = make_answers(k0, p2, other=other)
        key = k0 if key is None else key
        l1, l2 = a1 if l1 is None else l1, a2 if l2 is None else l2
        fz1, res1 = copy.deepcopy(FIRST.get(world, FIRST["base"]))
        kw.get("edit_res1", lambda r: None)(res1)
        b = {"key": json.dumps(key).encode(), "l1": lines(l1), "fz1": json.dumps(fz1).encode(),
             "res1": json.dumps(res1).encode(), "text": b"registered text\n"}
        b["l2"] = kw["raw2"] if "raw2" in kw else b["l1"] + lines(l2)
        names = {"key": "key.json", "l1": kw.get("name1", "labels_PI.a.jsonl"),
                 "l2": kw.get("name2", "labels_PI.b.jsonl"), "fz1": "fz1.json", "res1": "res1.json", "text": "text.md"}
        f = {x: d / names[x] for x in names}
        for x in f:
            f[x].write_bytes(b[x])
        pins = {x: ("0" * 64 if x in kw.get("bad", ()) else sha(b[x])) for x in b}
        self.out = d / kw.get("outdir", "out")
        self.out.mkdir()
        if kw.get("link"):  # an output folder that leads into a label tree
            self.out.rmdir()
            (d / "vsps_labels_x").mkdir()
            self.out.symlink_to(d / "vsps_labels_x")
        self.fz, self.res, self.log, self.events = self.out / "fz.json", self.out / "res.json", d / "LOG.md", []
        ev, A, R = self.events, m["A"], m["R"]
        cnt = lambda p: sum(k["part"] == p for k in KEYS[world].values())  # noqa: E731
        R.PARTS = {p: cnt(p) for p in (1, 2, 3)}
        R.N_TARGET1 = sum((k["part"], k["role"]) == (1, "target") for k in KEYS[world].values())
        R.read_pinned = lambda p, s, f=f: (ev.append(("read", next((x for x in f if f[x] == Path(p)), "?"),
                                                      len(A._LABEL_OK))), R0_read(R, p, s))[1]
        A._load_world = lambda: (ev.append(("world", "", len(A._LABEL_OK))), self.world(w, kw))[1]
        A.committed = lambda rel: rel != kw.get("uncommitted") and not (kw.get("no_copy") and rel == m["COPY"])
        A.freeze_core = lambda x: memo("freeze_core", x)
        slope = A0.fam_slopes
        A.fam_slopes = lambda w_, f_, add=None: cached(("slope", wkey(w_), f_, str(sorted(
            (s, *(sha(np.asarray(v).tobytes()) for v in x)) for s, x in (add or {}).items()))),
            lambda: slope(w_, f_, add))
        row, cell, full = A0.h3_row, A0.sys_cell, len(w["ids"])
        self.tb = ""
        self.broken = kw.get("broken")  # the defect of round 1: a function that fails on an index subset

        def h3_row(*x):
            if self.broken and len(x[5]) != full:
                raise ValueError("matmul: dimension mismatch")
            o = row(*x)
            return {**o, "phi1": o["phi1"] + 1} if kw.get("wrong_h3") and len(x[5]) == full else o

        def sys_cell(*x):
            o = cell(*x)
            return {**o, "f1": o["f1"] + 1} if kw.get("wrong_h2b") else o
        A.h3_row, A.sys_cell = h3_row, sys_cell
        A.score_core = lambda *x: (ev.append(("score", "", len(A._LABEL_OK))), kw.get("tamper", lambda o: o)(
            memo("score_core", *x)))[1]
        m.update(FREEZE1=(f["fz1"], pins["fz1"]), RESULT1=(f["res1"], pins["res1"]), PIN_KEY=pins["key"],
                 PIN_L1=pins["l1"], PIN_L2=pins["l2"], PLAN=str(f["text"]), TEXTS={str(f["text"]): pins["text"]},
                 LOG=self.log, OUT=self.out, F_FREEZE=self.fz, F_RESULT=self.res,
                 COPY=str(f["fz1"] if kw.get("other_copy") else self.fz),
                 N_IMG=kw.get("n_img", (len(w["ids"]), len(w["idx"]["Q3"]))))
        self.args = ["score", "--labels-part1", str(f["l1"]), "--labels-final", str(f["l2"]), "--key", str(f["key"])]
        self.pins, self.kw, self.files = pins, kw, f
        self.log.write_text("no line\n", encoding="utf-8")

    @staticmethod
    def world(w, kw):
        return {**w, "pins": {"fixture": "changed"}} if kw.get("pins_changed") else w

    def main(self, argv):
        so, se = io.StringIO(), io.StringIO()
        self.tb = ""

        def keep(*x):  # `print` of the module: the traceback of a fault is kept for the report (synthetic data only)
            if sys.exc_info()[0] is not None:
                self.tb = traceback.format_exc()
            print(*x)
        self.m["print"] = keep
        with contextlib.redirect_stdout(so), contextlib.redirect_stderr(se):
            try:
                rc = self.m["main"](argv)
            except BaseException as e:  # noqa: BLE001
                self.tb = traceback.format_exc()
                rc = f"raised {type(e).__name__}"
        LAST[0] = (so.getvalue() + se.getvalue()).strip()[:60]
        return rc, so.getvalue() + se.getvalue()

    def both(self):
        rc, txt = self.main(["freeze"])
        self.freeze_txt = txt
        if rc != 0:
            return "freeze", rc, txt
        if self.kw.get("edit_freeze"):
            o = json.loads(self.fz.read_bytes())
            self.kw["edit_freeze"](o)
            self.fz.chmod(0o644)
            self.fz.write_text(json.dumps(o), encoding="utf-8")
        if self.kw.get("no_freeze"):
            self.fz.unlink()
        else:
            self.log.write_text(self.kw.get("line", "x | FREEZE_PART2 pin | {}\n").format(sha(self.fz.read_bytes())),
                                encoding="utf-8")
        for x in self.kw.get("gone", ()):
            self.files[x].unlink()
        if self.kw.get("pre"):
            self.res.write_bytes(b"old")
        self.freeze_events = list(self.events)
        self.events.clear()
        self.broken = self.kw.get("broken") or self.kw.get("broken_after_freeze")
        return ("score", *self.main(self.args))


def R0_read(R, p, s):
    raw = Path(p).read_bytes()
    R.need(sha(raw) == s, "F_SHA_MISMATCH")
    return raw


# ------------------------------------------------------------------------------------------------ checks
def strings(x):
    if isinstance(x, dict):
        for k, v in x.items():
            yield k
            yield from strings(v)
    elif isinstance(x, list):
        for v in x:
            yield from strings(v)
    elif isinstance(x, str):
        yield x


ROWS = {"P_c", "H2a", "H2a_other_reading", "H2b", "H3", "H3_other_reading", "H3_secondary", "I537_sensitivity"}
H2A = {"words", "label", "n_cert", "n_other", "n_excluded", "n_cert_unconfirmed", "limit", "V_c", "V_n",
       "Vc_minus_Vn_ci95", "exact_lower_limit", "refuted_by_error_rule", "nulls", "margin_beats_certificate",
       "secondary_by_w", "cross_family_secondary", "pairs"}
FZ = {"schema", "status", "pins", "constants", "refs_draw", "nulls_w0", "certified_by_w_within", "w_ev", "h2a_declared",
      "h2a_evaluable_w0", "intervals_44", "h2b_declared", "h3", "pairs", "provenance"}
near = lambda a, b: abs(float(a) - float(b)) < 1e-9  # noqa: E731


def compare(ck, name, w, want, r):
    """Every registered figure of one valid run against the plain reference."""
    ref = reference(w, want)
    for x in ("I600", "I537"):
        P = r["P_c"]["systems"]
        ck(f"{name}_P_c_{x}", set(P) == set(w["sys"]) and all(
            [P[s][x]["counts"]["pm"] + P[s][x]["counts"]["hy"], P[s][x]["counts"]["am"] + P[s][x]["counts"]["hn"],
             P[s][x]["counts"]["rem"]] == ref["cnt"][(s, x)] and
            all(near(P[s][x][k], 100 * e) for k, e in zip(("P_c", "P_c_lo", "P_c_hi"), ref["ends"][(s, x)]))
            for s in w["sys"]))
    ck(f"{name}_P_c_interval", all(np.allclose(r["P_c"]["systems"][s]["ci95_family_image_set"], ref_ci(w, want, s),
                                               atol=1e-9) for s in w["sys"]))
    for x, b3, b2 in (("I600", r["H3"], r["H2b"]), ("I537", r["I537_sensitivity"]["H3"], r["I537_sensitivity"]["H2b"])):
        p1, p2, X, hi, f0, refabs = ref[x]["H3"]
        ck(f"{name}_H3_{x}", (b3["phi1"], b3["phi2"], b3["X"], b3["X_hi"], b3["n_ref_named_completed_absent"]) ==
           (p1, p2, X, hi, refabs) and near(b3["f0_hat"], f0) and near(b3["D"], X - f0) and near(b3["D_hi"], hi - f0),
           (ref[x]["H3"], {k: v for k, v in b3.items() if not isinstance(v, (list, dict))}))
        ck(f"{name}_H3_intervals_{x}", np.allclose([b3["D_ci95"], b3["D_hi_ci95"]], ref[x]["ci"], atol=1e-9))
        ck(f"{name}_H2b_{x}", {s: (y["x"], y["x_hi"], y["U"], y["f1"], y["covered"]) for s, y in b2["systems"].items()}
           == ref[x]["H2b"] and b2["n_covered"] == sum(v[4] for v in ref[x]["H2b"].values()),
           (ref[x]["H2b"], {s: (y["x"], y["x_hi"], y["U"], y["f1"], y["covered"]) for s, y in b2["systems"].items()}))
        ck(f"{name}_H2b_binding_{x}", b2["n_binding"] == sum(
            math.floor(beta(v[3])) < v[2] for v in ref[x]["H2b"].values()))
    p1, p2, X, hi, f0, _ = ref["unmapped"]["H3"]
    b3 = r["H3_other_reading"]
    ck(f"{name}_H3_other_reading", (b3["phi1"], b3["phi2"], b3["X"], b3["X_hi"]) == (p1, p2, X, hi) and
       near(b3["f0_hat"], f0) and near(b3["D"], X - f0) and near(b3["D_hi"], hi - f0), (ref["unmapped"]["H3"], b3))
    ck(f"{name}_H3_other_reading_intervals", np.allclose([b3["D_ci95"], b3["D_hi_ci95"]], ref["unmapped"]["ci"],
                                                         atol=1e-9))
    old = []  # the other reading of H2a: verdict, orientation and w* of the mapped freeze, truth over all classes
    for p in plain(memo("freeze_core", w))["pairs"]:
        c, x = p["cref"]["0.2"], "I600" if p["scope"] == "Q25" else "I537"
        e = [ref["ends"][(p[j], x)] for j in ("AB" if c["better"] == "A" else "BA")]
        old.append((p["scope"], c["verdict"], p["w_star"], bool(c["better"]) and all(
            a is not None and b is not None and a > b for a, b in zip(*e))))
    ck(f"{name}_H2a_other_reading", [(p["scope"], p["verdict"], p["w_star"], p["confirmed"])
                                     for p in r["H2a_other_reading"]["pairs"]] == old)
    p1, p2 = ref["I600"]["H3"][:2]
    lab = ("NOT EVALUABLE" if p2 == 0 or p1 + p2 < 50 else "RESPECTED" if r["H3"]["D_ci95"][0] > 0 else
           "VIOLATED" if r["H3"]["D_hi_ci95"][1] < 0 else "INCONCLUSIVE")
    ck(f"{name}_H3_label", r["H3"]["label"] == lab)
    binds = sum(math.floor(beta(v[3])) < v[2] for v in ref["I600"]["H2b"].values())
    cov = sum(v[4] for v in ref["I600"]["H2b"].values())
    ck(f"{name}_H2b_label", r["H2b"]["label"] == ("PASS (vacuous)" if not binds else "PASS" if cov >= 11 else "FAIL"))
    pr = ref_pairs(w, ref)
    ck(f"{name}_H2a_pairs", [(p["scope"], p["verdict"], p["confirmed"]) for p in r["H2a"]["pairs"]] == pr,
       [(p["idx"], p["scope"], p["verdict"], p["confirmed"], q) for p, q in zip(r["H2a"]["pairs"], pr)
        if (p["scope"], p["verdict"], p["confirmed"]) != q])
    ce = [c for s, v, c in pr if s != "cross" and v == "CERTIFIED"]
    ot = [c for s, v, c in pr if s != "cross" and v == "NOT CERTIFIED"]
    bad, lim = ce.count(False), len(ce) // 20
    vc, vn = (ce.count(True) / len(ce) if ce else None), (ot.count(True) / len(ot) if ot else None)
    lab = ("NOT EVALUABLE" if min(len(ce), len(ot)) < 10 else "FAIL" if bad > lim else
           "PASS" if vc > vn else "VALID, NOT DISCRIMINATING")
    h = r["H2a"]
    ck(f"{name}_H2a_counts", (h["label"], h["n_cert"], h["n_other"], h["n_excluded"], h["n_cert_unconfirmed"], h["V_c"],
                              h["V_n"]) == (lab, len(ce), len(ot), 30 - len(ce) - len(ot), bad, vc, vn))
    ck(f"{name}_H2a_grid", set(GRID) <= set(h["secondary_by_w"]))
    return pr


class Stop(Exception):
    pass


DETAIL = []


def checks(m, root, bad, stop=False):
    """Appends the names of the failed checks to bad; with stop, the first one ends the run (mutants). -> checks made."""
    count = [0]

    def ck(name, ok, seen=None):
        count[0] += 1
        if not ok:
            bad.append(name)
            if not stop:
                DETAIL.append(f"{name}: {seen}")
            if stop:
                raise Stop(name)

    def new(**kw):
        new.n += 1
        d = root / f"w{new.n}"
        d.mkdir(parents=True)
        return Run(m, d, **kw)
    new.n = 0

    def refuse(name, code, at="score", stage="label-free", **kw):
        r = new(**kw)
        where, rc, txt = r.both()
        left = not r.res.exists() or (kw.get("pre") and r.res.read_bytes() == b"old")
        tmp = [p for p in r.out.iterdir() if p.name.startswith(".tmp")]
        ck(name, (where, rc, txt) == (at, 2, f"FAULT {code} {stage}\n") and left and not tmp and not m["A"]._LABEL_OK,
           (where, rc, txt, left, tmp, r.tb))

    def faults(name, at, **kw):
        """Any fault (the class name is printed), nothing written, nothing left allowed."""
        r = new(**kw)
        where, rc, txt = r.both()
        ck(name, (where, rc) == (at, 2) and len(txt.split()) == 3 and txt.startswith("FAULT ") and not r.res.exists()
           and not m["A"]._LABEL_OK, (where, rc, txt, r.tb))
        return txt

    def constants():
        # constants, before any world replaces them
        ck("real_pins", (m["FREEZE1"][1], m["RESULT1"][1], m["PIN_L1"], m["PIN_L2"], m["PIN_KEY"], m["N_IMG"]) == (
            "c51ea7dc85d13b2f9827732f38218d41f26d877b06427bae02417e50482c3ae2",
            "7492a16c692d3fd5ed28c4b8eaeab91766544ec5bd4ebe307a48537469d80957",
            "ba362466ebd9c50918076dcf5865fbac9c5cd6482288f4251fa1f76e0f2718b4",
            "d338896f4c0c4bf6edd038b927ca4e0bab4149fd311f420508c1903f90c6a473",
            "a2cef89475675b66867577d399d7050ccf2925abc7a0b04f9572718a85a1c73a", (600, 537)))
        ck("real_texts", m["TEXTS"] == {
            "manuscript/prereg/2026-11-11_a_cert/A_CERT_ANALYSIS_REG_v1_1.md":
                "e564b7b10cf500db50e48748f9e4e2e010378313eaeca89c4d14bde6d072aa7e",
            "manuscript/prereg/2026-11-11_xm600_gold_completion/XM600_GOLD_COMPLETION_PLAN_v1_1.md":
                "8ad28f67fe4fbc3e026a60051dee7fc3c3ee61c94d2d1d4f51deb4779bf6f578"})
        ck("real_paths", (m["F_FREEZE"], m["F_RESULT"]) == tuple(Path.home() / "vsps_out/a_part2_run" / x for x in (
            "FREEZE_PART2.json", "A_CERT_PART2_RESULT.json")) and
           m["COPY"] == "data/results/a_cert_part2/FREEZE_PART2.json")
        try:
            m["load_pinned"]("scripts/a_cert/a_cert.py", "0" * 64)
            ck("refuses_changed_code", False)
        except SystemExit:
            ck("refuses_changed_code", True)
        ck("audit_hook_first", m["SRC_TEXT"].endswith('if __name__ == "__main__":\n    sys.addaudithook(A._audit)\n'
                                                      "    raise SystemExit(main(sys.argv[1:]))\n"))
        ck("label_tree_refused", m["A"].refused(Path.home() / "vsps_labels/x/key.json"))

    def valid():
        # valid runs against the reference
        w = WORLDS["base"]
        r = new()
        where, rc, txt = r.both()
        ck("valid_run", (where, rc) == ("score", 0), (where, rc, txt, r.tb))
        raw = r.res.read_bytes()
        o, f = json.loads(raw), json.loads(r.fz.read_bytes())
        rows = o["rows"]
        compare(ck, "base", w, r.want, rows)
        ck("prints_only_sha", txt == f"WROTE {sha(raw)}\n" and r.freeze_txt == f"WROTE {sha(r.fz.read_bytes())}\n")
        ck("only_registered_rows", set(o) == {"schema", "words", "rows", "provenance"} and set(rows) == ROWS
           and set(rows["H2a"]) == H2A and set(rows["P_c"]) == {"words", "unit", "systems"}
           and set(rows["H2a_other_reading"]) == H2A | {"label_row"}
           and set(rows["H3_other_reading"]) == {"words", "label_row", "phi1", "phi2", "f0_hat", "X", "X_hi", "D", "D_hi",
                                                 "D_ci95", "D_hi_ci95"}
           and set(rows["H3_secondary"]) == {"words", "H3_all_system_named", "D_L"}
           and set(rows["I537_sensitivity"]) == {"words", "label_row", "H2b", "H3"})
        ck("no_verdict_word_in_the_sensitivity_row", set(rows["I537_sensitivity"]["H3"]) == {
            "phi1", "phi2", "f0_hat", "X", "X_hi", "D", "D_hi", "D_ci95", "D_hi_ci95", "n_ref_named_completed_absent"}
           and set(rows["I537_sensitivity"]["H2b"]) == {"systems", "n_covered", "n_binding"}
           and all("low_44" not in y and "P_c" not in y for y in rows["I537_sensitivity"]["H2b"]["systems"].values()))
        ck("words_on_every_row", o["words"] == m["WORDS"] and all(
            rows[k]["words"] == {**m["WORDS"], **m["ROW_WORDS"].get(k, {})} and
            rows[k]["words"]["label"].startswith("single annotator") for k in ROWS)
           and m["WORDS"]["label"].startswith("single annotator") and "was not computed" in
           m["WORDS"]["two_annotator_condition"] and "2026-11-12 (UTC)" in m["WORDS"]["order"] and
           "after the part-1 results were known" in m["WORDS"]["certificate_side"] and "readings" in m["WORDS"])
        said = {k: rows[k]["words"] for k in ROWS}
        ck("words_true_of_their_row", set(m["ROW_WORDS"]) == ROWS - {"H2a", "H2b", "H3"}
           and all(said[k]["certificate_side"].startswith("rows H2a, H2b and H3:") for k in ("H2a", "H2b", "H3"))
           and "pinned on 2026-11-11 (UTC) before the part-1 labels were scored" in
           said["H2a_other_reading"]["certificate_side"]
           and said["H2a_other_reading"]["readings"].startswith("other reading of H2a")
           and "unmapped pairs only" in said["H3_other_reading"]["label"]
           and "no part-1 answer enters" in said["H3_other_reading"]["certificate_side"]
           and all("not in the pinned freeze" in said[k]["certificate_side"]
                   for k in ("H3_other_reading", "H3_secondary", "I537_sensitivity"))
           and said["P_c"]["certificate_side"].startswith("no certificate side")
           and said["H2a_other_reading"]["label"].endswith("certified set over mapped classes)")
           and "D_L: every count, phi included, is over completed-present pairs and uses the answers" in
           said["H3_secondary"]["certificate_side"]
           and "D_L" not in said["I537_sensitivity"]["certificate_side"]
           and all(said[k]["label"] == m["WORDS"]["label"] for k in ROWS - {"H2a_other_reading", "H3_other_reading"}))
        secret = set(KEYS["base"]) | set(w["ids"]) | {c for _, c in r.want}
        ck("no_question_image_or_class_in_the_result", not secret & set(strings(o)))
        ck("freeze_fields", set(f) == FZ and len(f["pairs"]) == 66 and set(f["pairs"][0]) == set(m["FREEZE_PAIR_KEYS"]))
        ref = reference(w, r.want)
        ck("freeze_is_over_all_classes", (f["h3"]["phi1"], f["h3"]["phi2"]) == ref["I600"]["H3"][:2] and all(
            (f["intervals_44"][s]["U"], f["intervals_44"][s]["f1"]) == ref["I600"]["H2b"][s][2:4] for s in w["sys"]))
        ck("part_2_changes_the_universe", f["h3"]["N_u"] > FIRST["base"][0]["h3"]["N_u"])
        ck("low_ends_are_the_frozen_ones", all(rows["H2b"]["systems"][s]["low_44"] == f["intervals_44"][s]["low"]
                                               for s in w["sys"]))
        ck("provenance", o["provenance"] == {**f["provenance"], "freeze2_sha256": sha(r.fz.read_bytes()), "key_sha256":
           r.pins["key"], "labels_part1_sha256": r.pins["l1"], "labels_final_sha256": r.pins["l2"]})
        ck("read_only_mode", not (r.res.stat().st_mode | r.fz.stat().st_mode) & 0o222)
        names = [e[1] for e in r.events if e[0] == "read"]
        ck("label_free_first", names[-3:] == ["key", "l1", "l2"] and [e[0] for e in r.events].index("world") <
           [e[:2] for e in r.events].index(("read", "key")))
        ck("label_gate_closed_outside_the_reads", all((e[2] == 3) == (e[:1] == ("read",) and e[1] in ("key", "l1", "l2"))
                                                      for e in r.events) and not m["A"]._LABEL_OK)
        for name, kw in (("p2_Y", {"p2": "Y"}), ("p2_N", {"p2": "N"}), ("p2_U", {"p2": "U"}), ("p2_A", {"p2": "A"})):
            x = new(**kw)
            ck(f"{name}_runs", x.both()[:2] == ("score", 0), x.tb)
            compare(ck, name, w, x.want, json.loads(x.res.read_bytes())["rows"])
        x = new(other="U")  # every control and part-3 answer changed: no registered row may move
        ck("other_runs", x.both()[:2] == ("score", 0), x.tb)
        ck("controls_and_repeats_never_enter", json.loads(x.res.read_bytes())["rows"] == rows)
        count_score = lambda ev: sum(e[0] == "score" for e in ev)  # noqa: E731
        k = [e[:2] for e in r.events].index(("read", "key"))
        ck("dry_passes", (count_score(r.freeze_events), count_score(r.events[:k]), count_score(r.events[k:])) == (12, 3, 3)
           and m["DRY"] == ("YNUA", "Y", "N", "U") and not {"key", "l1", "l2"} & {e[1] for e in r.freeze_events})
        dry = m["dry_answers"](w, "YNUA")
        ck("dry_answers_cover_the_targets", {(p, i, c) for p, (i, c) in dry} == {
            (k["part"], k["image"], k["class"]) for k in KEYS["base"].values() if k["role"] == "target"}
           and set(dry.values()) == set("YNUA"))
        x = new(world="tie")
        ck("tie_runs", x.both()[:2] == ("score", 0), x.tb)
        pr = compare(ck, "tie", WORLDS["tie"], x.want, json.loads(x.res.read_bytes())["rows"])
        ck("tie_is_excluded", sum(v == "ABSTAIN" for s, v, _ in pr if s != "cross") >= 1)
        x = new(world="twins")
        ck("twins_runs", x.both()[:2] == ("score", 0), x.tb)
        compare(ck, "twins", WORLDS["twins"], x.want, json.loads(x.res.read_bytes())["rows"])
        ref = reference(WORLDS["twins"], x.want)
        ck("twins_budgets_bind", any(math.floor(beta(v[3])) < v[2] for v in ref["I600"]["H2b"].values())
           and any(not v[4] for v in ref["I600"]["H2b"].values()))
        faults("system_without_mentions", "freeze", world="mute")

    def label_free():
        # refusals, label-free
        refuse("refuses_uncommitted_script", "F_NOT_AT_HEAD", at="freeze", uncommitted="scripts/a_part2/a_part2.py")
        refuse("refuses_uncommitted_a_cert", "F_NOT_AT_HEAD", at="freeze", uncommitted="scripts/a_cert/a_cert.py")
        refuse("refuses_changed_text", "F_REGISTERED_TEXT", at="freeze", bad=("text",))
        refuse("refuses_changed_freeze", "F_SHA_MISMATCH", at="freeze", bad=("fz1",))
        refuse("refuses_changed_inputs", "F_WORLD_PINS", at="freeze", pins_changed=True)
        refuse("refuses_image_sets", "F_IMAGE_SETS", at="freeze", n_img=(600, 537))
        refuse("refuses_symlink_into_label_tree", "F_OUTPUT_IN_LABEL_TREE", at="freeze", link=True)
        refuse("refuses_freeze_without_log_line", "F_FREEZE2_NOT_ON_LOG", line="nothing {}\n".replace("{}", "x"))
        refuse("refuses_log_line_without_the_name", "F_FREEZE2_NOT_ON_LOG", line="x | a pin | {}\n")
        refuse("refuses_edited_freeze", "F_FREEZE2_DIFFERS", edit_freeze=lambda o: o["pairs"][0].update(w_star=0.5))
        refuse("refuses_edited_freeze_before_labels", "F_FREEZE2_DIFFERS", gone=("key", "l1", "l2"),
               edit_freeze=lambda o: o["h2b_declared"].update(n_binding=99))
        refuse("refuses_uncommitted_freeze", "F_FREEZE2_NOT_COMMITTED", no_copy=True)
        refuse("refuses_other_committed_freeze", "F_FREEZE2_NOT_COMMITTED", other_copy=True)
        refuse("refuses_missing_freeze", "FileNotFoundError", no_freeze=True)
        refuse("refuses_existing_result", "F_OUTPUT_EXISTS", pre=True)
        refuse("refuses_changed_part1_result", "F_SHA_MISMATCH", bad=("res1",))
        refuse("refuses_second_rater_name", "F_LABEL_FILE_NAME", name2="labels_R2.b.jsonl")
        refuse("refuses_live_file_name", "F_LABEL_FILE_NAME", name1="labels_PI.jsonl")
        refuse("refuses_changed_key", "F_SHA_MISMATCH", bad=("key",))
        refuse("refuses_missing_key", "FileNotFoundError", gone=("key",))
        refuse("shape_fault_stops_the_freeze", "ValueError", at="freeze", broken=True)
        refuse("shape_fault_in_score_is_label_free", "ValueError", broken_after_freeze=True)
        refuse("refuses_rows_that_differ_H3", "F_ROWS_DIFFER", at="freeze", wrong_h3=True)
        refuse("refuses_rows_that_differ_H2b", "F_ROWS_DIFFER", at="freeze", wrong_h2b=True)
        refuse("refuses_changed_interval", "F_ROWS_DIFFER", at="freeze",
               tamper=lambda o: (o["H3"]["D_ci95"].__setitem__(0, -9e9), o)[1])
        refuse("refuses_changed_w_hat", "F_ROWS_DIFFER", at="freeze",
               tamper=lambda o: (next(iter(o["H2b"]["systems"].values())).update(w_hat=9.0), o)[1])
        x = new()
        ck("second_freeze_refused", x.main(["freeze"])[0] == 0 and x.main(["freeze"]) == (
            2, "FAULT F_OUTPUT_EXISTS label-free\n"))
        x = new()
        x.res.write_bytes(b"old")
        ck("freeze_after_result_refused", x.main(["freeze"]) == (2, "FAULT F_RESULT_EXISTS label-free\n"))
        x = new()
        ck("second_score_refused", x.both()[1] == 0 and x.main(x.args) == (2, "FAULT F_OUTPUT_EXISTS label-free\n"))

    def key_and_labels():
        # the key
        key = KEYS["base"]
        t1 = next(q for q, k in sorted(key.items()) if (k["part"], k["role"]) == (1, "target"))
        t2 = next(q for q, k in sorted(key.items()) if k["part"] == 2)
        swap = {q: k for q, k in key.items() if q not in (t1, t2)}
        for q, p in ((t1, 2), (t2, 1)):
            k = {**key[q], "part": p, "role": "target"}
            swap[qid(p, k["image"], k["class"])] = k
        refuse("refuses_part_confusion", "F_KEY_IS_NOT_THE_NAMED_PAIRS", key=swap)
        other = {**key[t2], "class": "zz"}
        refuse("refuses_pair_nobody_names", "F_KEY_IS_NOT_THE_NAMED_PAIRS",
               key={**{q: k for q, k in key.items() if q != t2}, qid(2, other["image"], "zz"): other})
        refuse("refuses_part_2_question_as_part_1", "F_KEY_QID", key={**key, t2: {**key[t2], "part": 1}})
        refuse("refuses_missing_key_row", "F_KEY_COUNT", key={q: k for q, k in key.items() if q != t2})
        refuse("refuses_extra_key_row", "F_KEY_COUNT",
               key={**key, qid(2, "zz", "zz"): {**key[t2], "image": "zz", "class": "zz"}})
        refuse("refuses_control_in_part_2", "F_KEY_PART_OR_ROLE", key={**key, t2: {**key[t2], "role": "ctrl_present"}})

        # the labels
        l1, l2, _ = make_answers(key)
        after = {"stage": "after-labels"}
        refuse("refuses_scored_sha", "F_SHA_MISMATCH", bad=("l1",), **after)
        refuse("refuses_final_sha", "F_SHA_MISMATCH", bad=("l2",), **after)
        refuse("refuses_missing_labels", "FileNotFoundError", gone=("l2",), **after)
        refuse("refuses_final_not_extending", "F_FINAL_DOES_NOT_EXTEND_SCORED", raw2=lines(l1[1:] + l2), **after)
        refuse("refuses_partial_part_2", "F_PART2_UNANSWERED", l1=[x for x in l1 if x[0] != t2],
               l2=[x for x in l2 if x[0] != t2], **after)
        refuse("refuses_part_1_answered_only_after_the_scored_copy", "F_PART1_UNANSWERED",
               l1=[x for x in l1 if x[0] != t1], l2=[*l2, (t1, "Y")], **after)
        refuse("refuses_unanswered_control", "F_PART1_UNANSWERED", l1=[x for x in l1 if x[0] != next(
            q for q, k in sorted(key.items()) if k["role"] == "ctrl_present")], **after)
        refuse("refuses_second_rater_row_scored", "F_ANNOTATOR", l1=[*l1, row(t1, "Y", "R2")], **after)
        refuse("refuses_second_rater_row_final", "F_ANNOTATOR", l2=[*l2, row(t2, "Y", "R2")], **after)
        refuse("refuses_foreign_question", "F_LABEL_QID", l2=[*l2, ("0" * 12, "Y")], **after)
        refuse("refuses_extra_field", "F_LABEL_FIELDS", l2=[*l2, row(t2, "Y", extra=1)], **after)
        refuse("refuses_label_value", "F_LABEL_VALUE", l2=[*l2, (t2, "X")], **after)
        refuse("refuses_list_question", "TypeError", l2=[*l2, ([t2], "Y")], **after)
        refuse("refuses_torn_last_line", "F_LABELS_LAST_LINE", raw2=(lines(l1) + lines(l2))[:-1], **after)
        for name, edit in (("H3", lambda r: r["H3"].update(X=r["H3"]["X"] + 1)),
                           ("H2b", lambda r: next(iter(r["H2b"]["systems"].values())).update(x=-1)),
                           ("H2a", lambda r: r["H2a"]["pairs"][0].update(
                               confirmed=not r["H2a"]["pairs"][0]["confirmed"]))):
            refuse(f"refuses_part_1_not_reproduced_{name}", "F_PART1_NOT_REPRODUCED", edit_res1=edit, **after)
        txt = faults("leak_probe", "score", gone=("key",))
        ck("fault_message_holds_no_path", "/" not in txt and "key" not in txt)

    for section in (constants, valid, label_free, key_and_labels):
        if stop:
            section()
            continue
        try:
            section()
        except Exception:  # noqa: BLE001  the other sections still run; printed with its trace
            bad.append(f"EXCEPTION in {section.__name__}")
            DETAIL.append(traceback.format_exc())
    return count[0]


MUTANTS = [
    ("mapped class sets kept", '"ms": w["ms_all"]}', '"ms": w["ms"]}'),
    ("gold over mapped classes only", '"vm": vm, "ms"', '"vm": w["vm"], "ms"'),
    ("classes named only by references left out", ', *(r for rs in w["refs_all"] for r in rs))', ")"),
    ("references do not name targets", ', *w["refs_all"][k]):', "):"),
    ("status ignored in the part-1 targets", 'elif c not in w["oi"][k]:', "else:"),
    ("parts exchanged in the named pairs", "return t1, t2", "return t2, t1"),
    ("key not compared with the named pairs", "need(got == named_pairs(w)", "need(True"),
    ("extension not checked", "need(raw2.startswith(raw1)", "need(True"),
    ("part 1 from the final copy", "1: dict(R.rows(raw1, key))", "1: dict(R.rows(raw2, key))"),
    ("part 2 from the scored copy", "2: dict(R.rows(raw2, key))", "2: dict(R.rows(raw1, key))"),
    ("first line instead of last, part 1", "1: dict(R.rows(raw1, key))", "1: dict(R.rows(raw1, key)[::-1])"),
    ("first line instead of last, part 2", "2: dict(R.rows(raw2, key))", "2: dict(R.rows(raw2, key)[::-1])"),
    ("unanswered skipped", 'need(q in src[part], f"F_PART{part}_UNANSWERED")',
     "if q not in src[part]:\n                continue"),
    ("controls enter a status", 'if role == "target":', "if True:"),
    ("part 2 left out of the answers", "if p in parts}", "if p == 1}"),
    ("part 1 not reproduced accepted", "got == part1", "True"),
    ("part 1 not compared in the run", "fz2, ans, part1)", "fz2, ans, None)"),
    ("dry pass compared with the part-1 result", "part1 is None or ", ""),
    ("no dry pass in freeze", "prepare(DRY)[4]", "prepare(())[4]"),
    ("no dry pass in score", "prepare(DRY[:1])", "prepare(())"),
    ("one dry pattern", 'DRY = ("YNUA", "Y", "N", "U")', 'DRY = ("YNUA",)'),
    ("dry answers for part 1 only", "zip((1, 2), named_pairs(w))", "zip((1,), named_pairs(w))"),
    ("sensitivity on I600", '**twelve_rows(w2, h, w2["idx"]["Q3"])', '**twelve_rows(w2, h, w2["idx"]["Q25"])'),
    ("sensitivity stream restricted", "(len(idx), np.random.default_rng(A.SEED), A.B_TRUTH)",
     '(len(w2["ids"]), np.random.default_rng(A.SEED), A.B_TRUTH)[:, idx]'),
    ("sensitivity stream with another seed", "np.random.default_rng(A.SEED)", "np.random.default_rng(A.SEED + 1)"),
    ("rows on I600 not compared", 'check_same(twelve_rows(w2, h, w2["idx"]["Q25"]), r)', "None"),
    ("H3 not compared on I600", 'canon(mine["H3"]) == canon({k: r["H3"][k] for k in mine["H3"]}) and ', ""),
    ("H2b not compared on I600", ' and canon(mine["H2b"]) == canon(\n        {"systems"',
     ' and canon(0) != canon(\n        {"systems"'),
    ("sensitivity keeps the rule word", '    h3.pop("reading_no_verdict")\n',
     '    if len(idx) == len(w2["ids"]):\n        h3.pop("reading_no_verdict")\n'),
    ("covered counted the wrong way", '"n_covered": sum(r["covered"]', '"n_covered": sum(not r["covered"]'),
    ("reference-named classes kept in N_s", 'm - g["kp"] for m, g', "m for m, g"),
    ("upper count without the remainder", 'n["pm"] + n["hy"] + n["rem"]', 'n["pm"] + n["hy"]'),
    ("coverage by the lower count", 'covered": xh <=', 'covered": x <='),
    ("statuses kept in the H3 universe", " - set(o) - drop for k, o", " - drop for k, o"),
    ("other reading of H3 holds the mapped pairs", " - set(o) - drop for k, o", " - set(o) for k, o"),
    ("other reading of H3 on I537", 'w2["idx"]["Q25"], w["vm"])', 'w2["idx"]["Q3"], w["vm"])'),
    ("other reading of H3 keeps a count", '    h3u.pop("n_ref_named_completed_absent")', "    None"),
    ("other reading of H2a on the new freeze", '{**fz1, "slopes": fz2["slopes"]}', "fz2"),
    ("other reading of H2a is the first", 'r2["H2a"].get(k)', 'r["H2a"].get(k)'),
    ("binding counted the wrong way", '(A.W0)]) < r["U"]', '(A.W0)]) >= r["U"]'),
    ("copy need not be committed", "A.committed(COPY) and ", ""),
    ("copy may be another file", " and A.sha(ROOT / COPY) == h", ""),
    ("wrong path of the copy", '"data/results/a_cert_part2/', '"data/results/a_cert/'),
    ("order of the certificate side not said", "after the part-1 results were known", "before the results"),
    ("H3 on I537", '"H3": r["H3"],', '"H3": twelve_rows(w2, h, w2["idx"]["Q3"])["H3"],'),
    ("label gate opened before the label-free work", "    w, fz1, w2, fz2, rec = prepare(DRY[:1])\n",
     "    A._LABEL_OK.update((a.labels_part1, a.labels_final, a.key))\n    w, fz1, w2, fz2, rec = prepare(DRY[:1])\n"),
    ("rows on the mapped world", "r = A.score_core(w2, fz2", "r = A.score_core(w, fz1"),
    ("rows with the part-1 freeze", "r = A.score_core(w2, fz2", "r = A.score_core(w2, fz1"),
    ("unregistered H2a fields printed", '"H2a": {k: r["H2a"].get(k) for k in H2A_KEYS}', '"H2a": r["H2a"]'),
    ("unregistered H2d printed", '"I537_sensitivity": {"label_row"', '"H2d": r["H2d"], "I537_sensitivity": {"label_row"'),
    ("H1 printed", '"I537_sensitivity": {"label_row"', '"H1": {"H1a": r["H1"]["H1a"]}, "I537_sensitivity": {"label_row"'),
    ("P_c over mapped classes", "pc_rows(w2, h)", "pc_rows(w, h)"),
    ("P_c without part 2", "h, _ = A.human(key12, ans12", "h, _ = A.human(*as_part1(ans, (1,))"),
    ("yes and no exchanged", '(c["hy"], c["hn"])', '(c["hn"], c["hy"])'),
    ("remainder counted present in the interval", '(c["hy"], c["hn"])', '(c["hy"] + c["rem"], c["hn"])'),
    ("low end is the high end", '"P_c_lo": 100 * e["lo"][0]', '"P_c_lo": 100 * e["hi"][0]'),
    ("high end is the low end", '"P_c_hi": 100 * e["hi"][0]', '"P_c_hi": 100 * e["lo"][0]'),
    ("both image sets the same", '("I537", w2["idx"]["Q3"])', '("I537", w2["idx"]["Q25"])'),
    ("P_c counts over all images", '"counts": {k: int(v[idx].sum())', '"counts": {k: int(v.sum())'),
    ("sensitivity counts over all images", "{k: int(v[idx].sum()) for k, v in A.counts(rest",
     "{k: int(v.sum()) for k, v in A.counts(rest"),
    ("interval of another system", '"ci95_family_image_set": r["ci"](r["per"][s]["P"][1])',
     '"ci95_family_image_set": r["ci"](next(iter(r["per"].values()))["P"][1])'),
    ("interval of F1", 'r["ci"](r["per"][s]["P"][1])', 'r["ci"](r["per"][s]["F"][1])'),
    ("words missing on the rows", '{"words": {**WORDS, **ROW_WORDS.get(k, {})}, **v}', "{**v}"),
    ("common words on every row", "{**WORDS, **ROW_WORDS.get(k, {})}", "WORDS"),
    ("D_L called label-free", "D_L: every count, phi included, is ", "D_L: label-free, "),
    ("other reading of H2a called together", "truth over mapped and unmapped classes, certified set over mapped classes",
     "mapped and unmapped classes together"),
    ("other reading of H3 called together", '"unmapped pairs only"),', '"mapped and unmapped classes together"),'),
    ("single annotator dropped", '"label": "single annotator; new labels', '"label": "new labels'),
    ("condition wording changed", "was not computed; it was", "was met; it was"),
    ("head check dropped", "need(all(A.committed(x)", "need(True or all(A.committed(x)"),
    ("head check of the code only", "(SELF, A_CERT, REPEAT, *TEXTS)", "(A_CERT, REPEAT, *TEXTS)"),
    ("head check without a_cert", "(SELF, A_CERT, REPEAT, *TEXTS)", "(SELF, REPEAT, *TEXTS)"),
    ("registered texts not checked", "need(all(A.sha(ROOT / x) == want", "need(all(True or want"),
    ("inputs not compared with the freeze", 'need(w["pins"] == fz1["pins"]', "need(True"),
    ("image sets not checked", 'need((len(w["ids"]), len(w["idx"]["Q3"])) == N_IMG', "need(True"),
    ("part-1 freeze not pinned", "R.read_pinned(*FREEZE1)", "FREEZE1[0].read_bytes()"),
    ("part-1 result not pinned", "R.read_pinned(*RESULT1)", "RESULT1[0].read_bytes()"),
    ("freeze without pairs", '"pairs": [{k: p[k] for k in FREEZE_PAIR_KEYS} for p in fz2["pairs"]],', ""),
    ("freeze without H3", '"h2b_declared", "h3")', '"h2b_declared")'),
    ("freeze of the mapped world", "A.freeze_core(w2)", "A.freeze_core(w)"),
    ("log line not required", "need(any(", "need(True or any("),
    ("log line without the name accepted", '"FREEZE_PART2" in ln and ', ""),
    ("frozen side not compared", "need(canon(json.loads(raw_fz)) == canon(rec)", "need(True"),
    ("existing output overwritten", 'need(not os.path.lexists(p), "F_OUTPUT_EXISTS")', "None"),
    ("output in the label tree", "p.resolve().parts)", "p.absolute().parts)"),
    ("freeze after the result", 'need(not os.path.lexists(F_RESULT), "F_RESULT_EXISTS")', "None"),
    ("label file name not checked", r're.fullmatch(r"labels_PI\.[0-9A-Za-z]+\.jsonl", Path(p).name)', "True"),
    ("name of the final copy not checked", "(a.labels_part1, a.labels_final):", "(a.labels_part1,):"),
    ("key sha not checked", "R.read_pinned(a.key, PIN_KEY)", "Path(a.key).read_bytes()"),
    ("scored sha not checked", "R.read_pinned(a.labels_part1, PIN_L1)", "Path(a.labels_part1).read_bytes()"),
    ("final sha not checked", "R.read_pinned(a.labels_final, PIN_L2)", "Path(a.labels_final).read_bytes()"),
    ("key check skipped", "    check_key(key, w)\n", ""),
    ("stage never changes", 'STAGE[0] = "after-labels"', "None"),
    ("label gate open during the analysis", "    A._LABEL_OK.clear()\n    res =", "    res ="),
    ("label gate open after a fault", "    finally:\n        A._LABEL_OK.clear()\n", ""),
    ("audit hook missing", "    sys.addaudithook(A._audit)\n", ""),
    ("changed code accepted", ".hexdigest() != want:", '.hexdigest() == "":'),
    ("wrong freeze pin", "c51ea7dc85d1", "c51ea7dc85d2"),
    ("wrong result pin", "7492a16c692d", "7492a16c692e"),
    ("wrong plan pin", "8ad28f67fe4f", "8ad28f67fe4e"),
    ("wrong image count", "N_IMG = (600, 537)", "N_IMG = (600, 538)"),
    ("wrong output folder", '"vsps_out/a_part2_run"', '"vsps_out/a_part2"'),
    ("copies exchanged", "PIN_L1, PIN_L2, PIN_KEY = R.PINS", "PIN_L2, PIN_L1, PIN_KEY = R.PINS"),
    ("fault message leaks data", 'print("FAULT", type(e).__name__, STAGE[0])', 'print("FAULT", e, STAGE[0])'),
    ("figure printed", 'print("WROTE", sha)', 'print("WROTE", sha, F_RESULT.exists() and F_RESULT.read_text())'),
    ("provenance without the frozen side", '"freeze2_sha256": h, ', ""),
]


def prepare_module(src):
    m = load(src)
    m["SRC_TEXT"] = src
    return m


def main():
    with tempfile.TemporaryDirectory() as t:
        root = Path(t)
        miss = [n for n, a, _ in MUTANTS if SRC.count(a) != 1]
        bad, n = [], None
        try:
            n = checks(prepare_module(SRC), root / "orig", bad)
        except Exception as e:  # noqa: BLE001  the checks made so far are printed
            bad.append(f"EXCEPTION {type(e).__name__}: {e}")
        print(f"unmutated source: {'PASS' if not bad else 'FAIL'} ({n} checks)", *bad, flush=True)
        for x in DETAIL:
            print("DETAIL", x, flush=True)
        killed, rec = 0, {}
        for k, (name, a, b) in enumerate(MUTANTS if not bad and not miss else []):
            try:
                found = checks_first(prepare_module(SRC.replace(a, b)), root / f"m{k}")
            except Exception as e:  # noqa: BLE001  a crash outside a named check is not a kill
                found = f"CRASH {type(e).__name__}"
            ok = found is not None and not found.startswith("CRASH")
            killed += ok
            rec[name] = found
            print("KILLED" if ok else "SURVIVED" if found is None else "CRASH", name, "|", found, flush=True)
        print(f"mutants killed: {killed} of {len(MUTANTS)}", *(f"BAD_TARGET {x}" for x in miss))
        out = {"script_sha256": sha(SRC.encode()), "test_sha256": sha(Path(__file__).read_bytes()), "checks": n,
               "failed": bad, "bad_targets": miss, "mutants": len(MUTANTS), "killed": killed, "killed_by": rec,
               "numpy": np.__version__, "python": sys.version.split()[0]}
        if len(sys.argv) > 1:
            Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
        return 0 if not bad and not miss and killed == len(MUTANTS) else 1


def checks_first(m, root):
    """Name of the first failed check, or None."""
    try:
        checks(m, root, [], stop=True)
    except Stop as e:
        if (str(e) == "valid_run" or str(e).endswith("_runs")) and not LAST[0].startswith("FAULT F_"):
            return f"CRASH {e} ({LAST[0]})"  # the program did not refuse by a code of its own
        return f"{e} ({LAST[0]})"
    return None


if __name__ == "__main__":
    raise SystemExit(main())
