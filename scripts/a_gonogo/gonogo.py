#!/usr/bin/env python3
"""A-GONOGO: the go/no-go test of Paper A's main finding (registration manuscript/prereg/2026-12-03_a_gonogo/,
committed at 5a52bf8; PREREG Sections 4, 7, 8, 10.6, 15 and the CC-608 rules of Section 18).

  run --licence LIC --cpu-cap-s N --wall-cap-s N
        The one laptop invocation (PREREG 8). Start check (ports 8790-8793, pgrep) before the audit hook; hook phase
        P1: S0 G-CENSUS and S1 (RANKS.json written once); phase P3: P3 census, both registered contexts, S3a anchors,
        S3b cells, attribution, leave-one-out refits, D-C1-0, the readings of 7.0-7.2 and the verdict of 7.8.
        Outputs in data/results/a_gonogo/ (write-once, .sha256 sidecars). Any cap, error or hook refusal leaves only
        NOT_RUN.json (NO VERDICT); no resume.
  selftest --record OUT.json [--simulate cap|error]
        SELFTEST T9 (closure and opened-files record) and the pipeline parts of T4, T10-T13, in a synthetic tree only
        (refuses unless the file SYNTHETIC_TREE exists at the tree root). check_pins of bracket and score_g2b are no-ops
        and the v3 module's absolute PREREG_JSON is pointed into the tree, in this mode only.

  OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 nice -n 15 python3 -I -B scripts/a_gonogo/gonogo.py run ...
"""
from __future__ import annotations

import fnmatch
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
ROOT_S = os.path.dirname(os.path.dirname(HERE))
REGISTRATION = "2026-12-03_a_gonogo"
PREREG_REL = "manuscript/prereg/2026-12-03_a_gonogo/PREREG.md"
PREREG_SHA256 = "43895574514780902add2ebdb3f44f92dcc1db5961a507c74a0855c203cad5ee"
MODE = sys.argv[1] if __name__ == "__main__" and len(sys.argv) > 1 else None


def _file_sha(path: str) -> str:
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


# Hashed before the hook exists: this package's two code files and the registration text (bytes only).
CODE_SHA256 = {n: _file_sha(os.path.join(HERE, n)) for n in ("gonogo.py", "g1_pins.py")}
PREREG_DISK_SHA256 = _file_sha(os.path.join(ROOT_S, PREREG_REL)) if os.path.isfile(
    os.path.join(ROOT_S, PREREG_REL)) else None


def _closure_disk_blobs() -> dict:
    """CC-610 J03 (G-CENSUS, PREREG 10.5): git blob ids on disk of the files g1_pins.EXECUTED_CLOSURE names, hashed
    before the hook exists; g1_pins.py is read as text here, not imported."""
    import ast
    with open(os.path.join(HERE, "g1_pins.py"), encoding="utf-8") as f:
        body = ast.parse(f.read()).body
    node = next((n.value for n in body if isinstance(n, ast.Assign)
                 and any(getattr(t, "id", "") == "EXECUTED_CLOSURE" for t in n.targets)), None)
    out = {}
    for rel in (ast.literal_eval(node) if node is not None else None) or {}:
        p = os.path.join(ROOT_S, rel)
        if os.path.isfile(p):
            with open(p, "rb") as f:
                d = f.read()
            out[rel] = hashlib.sha1(b"blob %d\0" % len(d) + d).hexdigest()
    return out


CLOSURE_DISK_BLOB = _closure_disk_blobs() if MODE == "run" else {}


def start_check() -> dict:
    """CON (iv), before the hook (stdlib only): no listener on 127.0.0.1:8790-8793 and no obj_rater/server.py."""
    import socket
    import subprocess
    listeners = []
    for port in range(8790, 8794):
        with socket.socket() as s:
            s.settimeout(1.0)
            if s.connect_ex(("127.0.0.1", port)) == 0:
                listeners.append(port)
    r = subprocess.run(["pgrep", "-f", "obj_rater/server.py"], capture_output=True, text=True)
    return {"listeners_8790_8793": listeners, "pgrep_rc": r.returncode, "pgrep_pids": r.stdout.split(),
            "ok": not listeners and r.returncode == 1}


START = start_check() if MODE == "run" else None

# ------------------------------------------------------------------------------------------------ audit hook (10.6)
OUT_DIR = "data/results/a_gonogo"
OUTPUTS = ("RANKS.json", "C1_ANCHORS.json", "C1_CELLS.json", "C1_ATTRIB.json", "GONOGO_RESULT.json", "README_DEPOSIT.md")
NOT_RUN = "NOT_RUN.json"
B1_NAMES = ("fuse2_s42-detailed", "fuse2_s42-short", "p1_s43-detailed", "p1_s43-short", "zeroshot-detailed",
            "zeroshot-short")
CAPTIONS_B1 = tuple(f"data/results/xm3600/xm3600_{n}.preds.json" for n in B1_NAMES)
OUT_G2B = ".session_backup/2026-10-20/g2b_score/outputs"
CAPTIONS_B2 = tuple(f"{OUT_G2B}/g2b_q3_xm600-{m}-{t}.preds.json" for m in ("short", "detailed")
                    for t in ("T0", "T05", "T08"))
SIDECARS = tuple(p + ".sha256" for p in CAPTIONS_B2)
PREREG_B1 = "manuscript/prereg/2026-10-14_xm3600_predictions.json"
PREREG_B2 = "manuscript/prereg/2026-10-18_g2b_qwen3vl_ladder.json"
SUBSET = "data/xm3600_subset.txt"
TEST_DATA = "data/datasets/xm3600/test_data.json"
LABELS = "data/xm3600/oiv7_labels.json"
DESC = "data/datasets/xm3600/oiv7/oidv7-class-descriptions.csv"
VMAP = "data/xm3600/vi_oiv7_map.json"
ANCHOR_FILES = {"bracket": "data/results/n_f1/bracket_result.json",
                "verdict": ".session_backup/2026-10-14/r12_verify/xm3600_full_verdict.json",
                "g2b": "data/results/g2b/g2b_score.json",
                "a1": "data/results/a1_robustness/a1_system_robustness.json"}
BRACKET_REL = "scripts/n_f1/bracket.py"
G2B_REL = "scripts/g2b/score_g2b.py"
NEVER = ("*gold*", "test_data.json", "dataset_coco.json", "captions_*.json", "*key*", "*assignment*", "*practice*",
         "*PLANT_KEY*", "vsps_labels*")


def _outputs(names) -> dict:
    return {f"{OUT_DIR}/{n}{x}": "w" for n in names for x in ("", ".sha256")}


LEXICONS = ("data/coco_probe/coco80_vi.json", "data/coco_probe/chair_synonyms.txt")  # AMENDMENT_01 (CC-610)
PARSE_P1 = {**{p: "r" for p in CAPTIONS_B1 + CAPTIONS_B2 + SIDECARS + (PREREG_B1, PREREG_B2, SUBSET)},
            **{p: "r" for p in LEXICONS}, **_outputs(("RANKS.json", NOT_RUN))}
PARSE_P3 = {**PARSE_P1, **{p: "r" for p in (TEST_DATA, LABELS, DESC, VMAP, *ANCHOR_FILES.values())},
            **_outputs(OUTPUTS + (NOT_RUN,))}
PARSE = {"P1": PARSE_P1, "P3": PARSE_P3}
_IMPORT_CODE = ("<frozen importlib._bootstrap",)
_EVENTS = ("open", "subprocess.Popen", "os.system", "os.exec", "os.posix_spawn", "os.spawn")
_H = {"phase": None, "record": False, "events": [], "hash_only": frozenset(), "closure": frozenset(),
      "prefixes": ()}


def _is_write(mode, flags) -> bool:
    if isinstance(mode, str):
        return any(c in mode for c in "wax+")
    if isinstance(flags, int):
        return bool(flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_APPEND | os.O_TRUNC))
    return False


def _never(rel: str) -> bool:
    return any(fnmatch.fnmatch(c.lower(), pat.lower()) for c in rel.split(os.sep) for pat in NEVER)


def _project_frame(f):
    while f is not None:
        if f.f_code.co_filename.startswith(ROOT_S + os.sep):
            return f
        f = f.f_back
    return None


def _pinned_frame(f, module_rel: str, inner: str, outer: str) -> bool:
    """The first repository frame is `inner` of module_rel, called from `outer` of the same module."""
    pf = _project_frame(f)
    want = os.path.join(ROOT_S, module_rel)
    return (pf is not None and pf.f_code.co_filename == want and pf.f_code.co_name == inner
            and pf.f_back is not None and pf.f_back.f_code.co_filename == want and pf.f_back.f_code.co_name == outer)


def decide(event: str, args: tuple, frame) -> str | None:
    """None to allow, else the refusal reason (PREREG 10.6, precedence AU3-01 (a))."""
    ph = _H["phase"]
    if event == "open":
        path, mode, flags = (list(args) + [None, None, None])[:3]
        if not isinstance(path, (str, bytes, os.PathLike)):
            return None
        p = os.path.realpath(os.fsdecode(path))
        w = _is_write(mode, flags)
        for pre in _H["prefixes"]:
            if p == pre or p.startswith(pre + os.sep):
                return "write under the Python installation" if w else None
        if not p.startswith(ROOT_S + os.sep):
            return "outside the repository and the Python installation"
        rel = os.path.relpath(p, ROOT_S)
        lists = PARSE[ph]
        if rel not in lists and rel not in _H["hash_only"] and _never(rel):
            return "never-list pattern, on no list of this phase"
        if rel in lists:
            return "write to a read-only parse entry" if w and lists[rel] != "w" else None
        if frame is not None and frame.f_code.co_filename.startswith(_IMPORT_CODE) and not w:
            return None  # the import system; the executed closure is checked against the G1 list after loading
        if rel in _H["hash_only"]:
            if not w and (_pinned_frame(frame, BRACKET_REL, "sha", "check_pins")
                          or _pinned_frame(frame, G2B_REL, "sha256_file", "check_pins")):
                return None
            return "hash-only path outside bracket.check_pins / score_g2b.check_pins"
        if rel in _H["closure"]:
            return "executed-closure file opened outside the import system"
        return f"path on no list of phase {ph}"
    if event == "subprocess.Popen":
        argv = [os.fsdecode(a) for a in (args[1] or [])]
        ok = (len(argv) == 5 and argv[:2] == ["git", "-C"] and os.path.realpath(argv[2]) == ROOT_S
              and argv[3] == "show" and argv[4].startswith("HEAD:") and argv[4][5:] in _H["hash_only"]
              and _pinned_frame(frame, G2B_REL, "git_blob_sha", "check_pins"))
        return None if ok else "subprocess other than git show HEAD:<hash-only path> from score_g2b.check_pins"
    return f"{event} refused"


def _audit(event, args):
    if _H["phase"] is None or event not in _EVENTS:
        return
    frame = sys._getframe(1)
    reason = decide(event, args, frame)
    if _H["record"]:
        pf = _project_frame(frame) or frame
        _H["events"].append({"event": event, "path": os.fsdecode(args[0]) if event == "open" and isinstance(
            args[0], (str, bytes, os.PathLike)) else repr(args[1] if event == "subprocess.Popen" else args[0]),
            "mode": args[1] if event == "open" and len(args) > 1 else None, "phase": _H["phase"],
            "caller": f"{pf.f_code.co_filename}:{pf.f_code.co_name}", "refusal": reason})
        return
    if reason:
        raise PermissionError(f"A-GONOGO audit hook ({_H['phase']}): {reason}: {args[0]!r}")


def activate(phase: str, record: bool = False) -> None:
    import site
    pre = {os.path.realpath(x) for x in (sys.prefix, sys.base_prefix, sys.exec_prefix, sys.base_exec_prefix,
                                         site.getusersitepackages())}
    _H.update(prefixes=tuple(sorted(pre)), record=record)
    _H["phase"] = phase


def set_phase(phase: str | None) -> None:
    _H["phase"] = phase


sys.addaudithook(_audit)
if MODE in ("run", "selftest"):
    activate("P1", record=MODE == "selftest")

import site  # noqa: E402

USER_SITE = site.getusersitepackages()
if USER_SITE not in sys.path:
    sys.path.append(USER_SITE)  # the one directory added to an isolated interpreter (10.6 "Interpreter")

import ast  # noqa: E402
import itertools  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import platform  # noqa: E402
import resource  # noqa: E402
import signal  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

ROOT = Path(ROOT_S)
sys.path[:0] = [str(ROOT / "scripts/n_f1"), HERE]
import bracket  # noqa: E402  pinned N-F1 contexts (s75_context, g2b_context, s75_bracket, g2b_bracket), unchanged
import g1_pins  # noqa: E402  facts recorded at G1 (sidecar sha256, executed closure)

# ------------------------------------------------------------------------------------------------ registered constants
SESOI = 1.0
ALPHA = 0.05
MC_WINDOW = 5
TLEV1_RATIO = 0.5
COMPLETENESS_RATIO = 2.0
TOL_A = 0.005
TOL_A7 = 0.01
COINCIDENCE_TOL = 1e-9
M_CHECK_TOL = 1e-9
T975 = {5: 2.5705818366147395}  # t(0.975, S - 1) for the printed (never read) system-jackknife interval
BNAME = {"b1": "first backbone", "b2": "second backbone"}
BACKBONES = ("b1", "b2")
# Tracked inputs of PREREG 10.5 (git blob id, sha256 of the HEAD blob), checked by bytes on disk
TRACKED = {
    SUBSET: ("496165609062f10a0113560cfaf6509c2f16262b",
             "f5ab86c7f3126ab6683e97b769e462aa149ca22b081a889d0a0027904d503952"),
    PREREG_B1: ("204271c9d0b8e90cbc0506009f4cb8c326a08b4a",
                "5d0134bfded091d47153226c427ceb8ee29fe8b2a698daf8d533d8365fb5dc32"),
    PREREG_B2: ("fac82920d3c8cff6dcf8ce15dc0330c73a1e04e5",
                "c506bc777b483f5097561d2894a535f33e5e9e27745af07c0f979fbac5560055"),
    LABELS: ("101a6ae21fe5725f08ad3273dff9f98624ad377f",
             "bac3953a511a9793c22e928a29b68ae05dbf9654502abcbe7b64fd9f6d74c8b2"),
    VMAP: ("4cd86683d6abfe372b8f407de4b9aa69b353b136",
           "27f2b1ca3f2bf47d43c8f00e8409472c8d571eb720d47b8107a1c77bd208d16a"),
    ANCHOR_FILES["bracket"]: ("925969fb4e36951b664fe617772ef5899c27727f",
                              "4796ed124dc81df988545cee3ed35d997bb004c4e601375c12d9a0788f7aee47"),
    ANCHOR_FILES["g2b"]: ("103f9f33c54387780ec9e3fd894f9f1141db6c55",
                          "68be2b7a0904027ccb6723129fe86cc10c4976a9e59fbc7862251fe715090824"),
    ANCHOR_FILES["a1"]: ("fbb957dded601eb94530d8101e1be1bbfd228659",
                         "af77ffa0f82b79560de6fa2118b186758b9a7bca8c098525ffab635aabe081f7"),
}
TRACKED_P1 = (SUBSET, PREREG_B1, PREREG_B2)
# Which backbone an input mismatch stops (G-CENSUS); a path in neither set stops both
B1_ONLY = set(CAPTIONS_B1) | {PREREG_B1, bracket.V3, bracket.VERDICT, bracket.VERDICT_V2}
B2_ONLY = set(CAPTIONS_B2) | set(SIDECARS) | {PREREG_B2, bracket.SCORE, "data/results/g2b/g2b_score_record/precheck.json",
                                              "data/results/g2b/selfcheck.json"}


class Stop(Exception):
    """Any stop of the invocation: NOT_RUN.json, no partial output."""


class CapExceeded(Stop):
    pass


def blob_id(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def refused_paths(e: BaseException) -> list:
    """The path list of a check_pins refusal ('refused: <text>: [paths]'; CC-610 J02)."""
    s = str(e)
    return ast.literal_eval(s[s.index("["):])


def closure_drift(disk: dict, pinned: dict) -> list:
    """CC-610 J03: executed-closure files whose blob id on disk differs from the G1 pin. The package's own files are
    left out: they are pinned by the code commit and recorded as code_sha256 (g1_pins.py changes when it is filled)."""
    return sorted(r for r in pinned if not r.startswith("scripts/a_gonogo/") and disk.get(r) != pinned[r])


def stamp() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def backbones_of(paths) -> set:
    out = set()
    for p in paths:
        out |= {"b1"} if p in B1_ONLY else {"b2"} if p in B2_ONLY else {"b1", "b2"}
    return out


# ------------------------------------------------------------------------------------------------ attribution (4.3)
PLAYERS = ("V", "Pg", "Ph", "Rg", "Omega")
GROUPS = {"scoring": ("Pg", "Ph"), "recall": ("Rg",), "vocab": ("V",), "pooling": ("Omega",)}
GROUP_ORDER = ("scoring", "recall", "vocab", "pooling")
ORDERS = [o for o in itertools.permutations(PLAYERS) if o.index("Pg") < o.index("Ph")]
CELLS = [(v, p, r, w) for v in ("L", "Lo") for p in ("ref", "fed-err", "fed-drop") for r in ("ref", "fed")
         for w in ("img", "mic")]
C0 = ("L", "ref", "ref", "img")
C1 = ("Lo", "fed-drop", "fed", "mic")
LOWER = ("Lo", "fed-err", "fed", "mic")


def ckey(c: tuple) -> str:
    return "_".join(c)


def cell_of(switched) -> tuple:
    p = "fed-drop" if "Ph" in switched else "fed-err" if "Pg" in switched else "ref"
    return ("Lo" if "V" in switched else "L", p, "fed" if "Rg" in switched else "ref",
            "mic" if "Omega" in switched else "img")


def marginals(val: dict) -> dict:
    """Marginal of each player in each admissible order (ORDERS order); val: cell key -> array."""
    out = {j: [] for j in PLAYERS}
    for o in ORDERS:
        sw: set = set()
        for j in o:
            before = val[ckey(cell_of(sw))]
            sw.add(j)
            out[j].append(val[ckey(cell_of(sw))] - before)
    return out


def shapley(val: dict) -> dict:
    m = marginals(val)
    phi = {j: np.mean(np.stack(m[j]), axis=0) for j in PLAYERS}
    phi.update({g: sum(phi[j] for j in ps) for g, ps in GROUPS.items()})
    return phi


def structural_zero(o: tuple) -> bool:
    return o.index("V") > o.index("Ph") and o.index("V") > o.index("Rg")


def ph_split(m: dict) -> dict:
    v_first = [x for o, x in zip(ORDERS, m["Ph"]) if o.index("V") < o.index("Ph")]
    ph_first = [x for o, x in zip(ORDERS, m["Ph"]) if o.index("Ph") < o.index("V")]
    a, b = np.mean(np.stack(v_first), axis=0), np.mean(np.stack(ph_first), axis=0)
    return {"V_first": a, "Ph_first": b, "u_V": b - a, "n": [len(v_first), len(ph_first)]}


def ph_last_mean(m: dict):
    return np.mean(np.stack([x for o, x in zip(ORDERS, m["Ph"]) if o[-1] == "Ph"]), axis=0)


def order_dependence(m_pt: dict) -> dict:
    out = {}
    for j in PLAYERS:
        xs = [float(x) for x in m_pt[j]]
        free = [x for o, x in zip(ORDERS, xs) if not (j == "V" and structural_zero(o))]
        out[j] = {"min": min(xs), "max": max(xs), "n_structural_zeros": len(xs) - len(free),
                  "order_dependent": any(x >= SESOI for x in free) and any(x <= -SESOI for x in free)}
    return out


def interactions(val_pt: dict) -> dict:
    """Pairwise interaction contrasts at the start and end levels of the other players (printed, never read)."""
    def ok(s):
        return "Ph" not in s or "Pg" in s
    out = {}
    for j, k in itertools.combinations(PLAYERS, 2):
        for lvl, base in (("start", set()), ("end", set(PLAYERS) - {j, k})):
            sets = [base | {j, k}, base | {j}, base | {k}, base]
            out[f"{j}x{k}.{lvl}"] = (float(val_pt[ckey(cell_of(sets[0]))] - val_pt[ckey(cell_of(sets[1]))]
                                           - val_pt[ckey(cell_of(sets[2]))] + val_pt[ckey(cell_of(sets[3]))])
                                     if all(ok(s) for s in sets) else None)
    return out


# ------------------------------------------------------------------------------------------------ slopes and leverage
def ols_w(x: np.ndarray) -> np.ndarray:
    """OLS weights w_s = (x_s - mean x) / sum (x - mean x)^2 along axis 0 (systems), per column."""
    dx = x - x.mean(0)
    return dx / (dx ** 2).sum(0)


def leverage(names: list, M: dict) -> dict:
    """h_s, w_s and s* from x_s = ln M_s (point); tie rule N-05: largest h at full precision, then larger x, then
    the first system in the registered order."""
    x = np.log(np.array([M[s] for s in names], float))
    dx = x - x.mean()
    ss = float((dx ** 2).sum())
    h = 1.0 / len(names) + dx ** 2 / ss
    w = dx / ss
    best = pick_sstar(x)
    return {"system": {s: {"M": float(M[s]), "x": float(x[k]), "h": float(h[k]), "w": float(w[k])}
                       for k, s in enumerate(names)},
            "s_star": names[best], "s_star_is_most_verbose": bool(x[best] == x.max()),
            "tie_rule": "largest h_s at full float precision; exact tie -> larger x_s; then the first system in the "
                        "registered order (PREREG 4.4, N-05)", "order": list(names)}


def pick_sstar(x: np.ndarray) -> int:
    dx = x - x.mean()
    h = 1.0 / len(x) + dx ** 2 / float((dx ** 2).sum())
    return max(range(len(x)), key=lambda k: (h[k], x[k], -k))


def m_check(ranks_M: dict, ctx_M: dict, ids_equal: bool) -> dict:
    diffs = {s: abs(ranks_M[s] - ctx_M[s]) for s in ranks_M}
    return {"max_abs_diff": max(diffs.values()), "ids_equal": ids_equal,
            "pass": ids_equal and all(d <= M_CHECK_TOL for d in diffs.values()) and set(ranks_M) == set(ctx_M)}


# ------------------------------------------------------------------------------------------------ reading (7.0, 18.1 J01)
def far_side(d: np.ndarray) -> int:
    return int(min((d <= 0).sum(), (d >= 0).sum()))


def p_two(d: np.ndarray) -> float:
    return min(1.0, 2.0 * min(float((d <= 0).mean()), float((d >= 0).mean())))


def holm(p: dict) -> dict:
    names = sorted(p, key=lambda k: (p[k], GROUP_ORDER.index(k)))
    out, run = {}, 0.0
    for i, k in enumerate(names):
        run = max(run, min(1.0, (len(names) - i) * p[k]))
        out[k] = run
    return out


def holm_cuts(counts: dict, B: int) -> dict:
    """CC-608 J01: cut of the group at Holm rank i is B * 0.05 / (2 (5 - i)); tied counts take the strictest cut
    among their tied ranks (the smallest i)."""
    order = sorted(counts.values())
    return {g: B * ALPHA / (2 * (len(counts) + 1 - (order.index(k) + 1))) for g, k in counts.items()}


def mc_flag(count: int, cut: float) -> bool:
    """Within Monte Carlo error: within +/- 5 draws of the cut; a far-side count of 0 never is (J01)."""
    return count != 0 and abs(count - cut) <= MC_WINDOW


def excludes0(ci) -> bool:
    return ci is not None and (ci[0] > 0 or ci[1] < 0)


def sgn(x: float) -> int:
    return int(np.sign(x))


def term_outcome(a: bool, phi: float, phi_m: float, delta: float, lev0: bool) -> str:
    sd = sgn(delta)
    big = abs(phi) >= SESOI and abs(phi_m) >= SESOI
    if a and sd != 0 and sgn(phi) == sd and sgn(phi_m) == sgn(phi) and big and not lev0:
        return "carries"
    if a and sd != 0 and sgn(phi) == -sd and sgn(phi_m) == -sd and big:
        return "against"
    if a and abs(phi) < SESOI:
        return "below"
    return "neither"


def read_terms(phi: dict, phi_m: dict, delta: float, delta_m: float, ci_fn, mc: bool) -> dict:
    """Section 7.0 for the four groups (Holm, J01 cuts) and for the scoring players P_g, P_h (unadjusted)."""
    lev0 = sgn(delta_m) != sgn(delta)
    B = len(phi["scoring"]) - 1
    counts = {g: far_side(phi[g][1:]) for g in GROUP_ORDER}
    p = {g: p_two(phi[g][1:]) for g in GROUP_ORDER}
    ph = holm(p)
    cuts = holm_cuts(counts, B)
    out = {"lev0": lev0, "B": B, "mc_flag_applies": mc, "terms": {}}
    for t in GROUP_ORDER + ("Pg", "Ph"):
        d = phi[t][1:]
        ci = ci_fn(d)
        k = far_side(d)
        if t in GROUP_ORDER:
            cut, flag = cuts[t], mc and mc_flag(k, cuts[t])
            a = ph[t] <= ALPHA and not flag
        else:
            cut, flag = B * ALPHA / 2, mc and mc_flag(k, B * ALPHA / 2)
            a = excludes0(ci) and not flag
        out["terms"][t] = {"point": float(phi[t][0]), "ci95": ci, "p": p.get(t, p_two(d)), "p_holm": ph.get(t),
                           "far_side_draws": k, "cut_draws": cut, "mc_flag": flag, "a": a,
                           "minus_sstar": float(phi_m[t][0]),
                           "outcome": term_outcome(a, float(phi[t][0]), float(phi_m[t][0]), delta, lev0)}
    return out


# ------------------------------------------------------------------------------------------------ J1, J2, A_b, state
def j1(loo: dict) -> dict:
    """loo: system -> {one_ref, c0, c1} point slopes without that system."""
    broken = [s for s, b in loo.items() if not (b["one_ref"] < b["c0"] < b["c1"])]
    return {"n_ordered": len(loo) - len(broken), "S": len(loo), "breaking_systems": broken, "pass": not broken}


def j2(dm: np.ndarray, ci_fn) -> dict:
    d = dm[1:]
    ci = ci_fn(d)
    k = int((d <= 0).sum())
    cut = len(d) * ALPHA / 2
    flag = mc_flag(k, cut)
    return {"delta_minus_sstar": float(dm[0]), "ci95": ci, "far_side_draws": k, "cut_draws": cut, "mc_flag": flag,
            "pass": ci is not None and ci[0] > 0 and float(dm[0]) >= SESOI and not flag}


def attribution_state(rd: dict | None, nr: bool) -> str:
    """PREREG 7.8 Step 1, first match wins."""
    if nr:
        return "NR"
    if rd["lev0"]:
        return "LEV0"
    t = {k: v["outcome"] for k, v in rd["terms"].items()}
    sc = t["scoring"] == "carries"
    pg, ph, rg = sc and t["Pg"] == "carries", sc and t["Ph"] == "carries", t["recall"] == "carries"
    rg_against, pg_against = t["recall"] == "against", t["Pg"] == "against"
    if (rg and pg_against) or (pg and rg_against):
        return "SPLIT"
    if rg or pg:
        return "GOLD"
    if rg_against or pg_against:
        return "AGAINST"
    if ph:
        return "RULE"
    if sc:
        return "UNSPLIT"
    if t["vocab"] == "carries" or t["pooling"] == "carries":
        return "OTHER"
    return "NONE"


def state_of(A: str, L: str) -> str:
    if A == "NR":
        return "NR"
    if L == "PASS" and A == "GOLD":
        return "STANDS"
    if A in ("LEV0", "AGAINST", "RULE", "OTHER") or L == "FAIL":
        return "FALLS"
    return "OPEN"


def verdict_of(s1: str, s2: str) -> str:
    pair = {s1, s2}
    if pair == {"STANDS"}:
        return "GO"
    if "STANDS" in pair:
        return "CONDITIONAL-ONE"
    if "FALLS" in pair:
        return "NO-GO"
    if "OPEN" in pair:
        return "CONDITIONAL-OPEN"
    return "NO VERDICT"


def branch_of(rd: dict | None, nr: bool) -> str:
    if nr:
        return "T-NR"
    if rd["lev0"]:
        return "T-LEV0"
    t = {k: v["outcome"] for k, v in rd["terms"].items()}
    sc, rg = t["scoring"] == "carries", t["recall"] == "carries"
    if sc and rg:
        return "T-C1-BOTH"
    if rg:
        return "T-C1-RG"
    if sc:
        return "T-C1-SC"
    if t["vocab"] == "carries" or t["pooling"] == "carries":
        return "T-C1-VO"
    return "T-C1-NONE"


# ------------------------------------------------------------------------------------------------ one backbone, pure
def analyse_backbone(grid: dict, slope_fn, ci_fn, mc: bool, s_star: str) -> dict:
    """grid: systems, x (S, B+1), F {cell key: (S, B+1)}, F_oneref (S, B+1); column 0 is the point."""
    names, x, F = grid["systems"], grid["x"], grid["F"]
    beta = {k: slope_fn(x, f) for k, f in F.items()}
    m = marginals(beta)
    phi = shapley(beta)
    delta = beta[ckey(C1)] - beta[ckey(C0)]
    w = ols_w(x)
    phi_sys = {s: shapley({k: f[i] for k, f in F.items()}) for i, s in enumerate(names)}
    ident = max(float(np.max(np.abs(sum(w[i] * phi_sys[s][j] for i, s in enumerate(names)) - phi[j])))
                for j in PLAYERS)
    beta_ident = max(float(np.max(np.abs((w * f).sum(0) - beta[k]))) for k, f in F.items())
    loo, phi_minus, delta_minus, beta_minus = {}, {}, {}, {}
    for i, s in enumerate(names):
        xm = np.delete(x, i, 0)
        bm = {k: slope_fn(xm, np.delete(f, i, 0)) for k, f in F.items()}
        beta_minus[s] = bm
        phi_minus[s] = shapley(bm)
        delta_minus[s] = bm[ckey(C1)] - bm[ckey(C0)]
        loo[s] = {"one_ref": float(slope_fn(xm, np.delete(grid["F_oneref"], i, 0))[0]),
                  "c0": float(bm[ckey(C0)][0]), "c1": float(bm[ckey(C1)][0])}
    rd = read_terms(phi, phi_minus[s_star], float(delta[0]), float(delta_minus[s_star][0]), ci_fn, mc)
    J1, J2 = j1(loo), j2(delta_minus[s_star], ci_fn)
    L = "PASS" if J1["pass"] and J2["pass"] and not rd["lev0"] else "FAIL"
    A = attribution_state(rd, False)
    split = ph_split(m)
    beta_oneref = slope_fn(x, grid["F_oneref"])
    jk = {}
    for name, full, key in (("one_ref", beta_oneref, "one_ref"), ("c0", beta[ckey(C0)], "c0"),
                            ("c1", beta[ckey(C1)], "c1")):
        b = np.array([loo[s][key] for s in names])
        se = float(np.sqrt((len(b) - 1) / len(b) * ((b - b.mean()) ** 2).sum()))
        t = T975.get(len(b) - 1)
        jk[name] = None if t is None else [float(full[0]) - t * se, float(full[0]) + t * se]
    return {"beta": beta, "beta_oneref": beta_oneref, "marginals": m, "phi": phi, "delta": delta, "w": w,
            "phi_sys": phi_sys, "identity_max_abs": max(ident, beta_ident), "loo": loo, "phi_minus": phi_minus,
            "delta_minus": delta_minus, "beta_minus": beta_minus, "reading": rd, "J1": J1, "J2": J2, "L": L, "A": A,
            "state": state_of(A, L), "branch": branch_of(rd, False), "ph_split": split,
            "ph_last_share": float(ph_last_mean(m)[0] / delta[0] * 100) if delta[0] != 0 else None,
            "order_dependence": order_dependence({j: [float(v[0]) for v in m[j]] for j in PLAYERS}),
            "interactions": interactions({k: float(b[0]) for k, b in beta.items()}),
            "tlev1": abs(float(delta_minus[s_star][0])) < TLEV1_RATIO * abs(float(delta[0])),
            "jackknife_t95": jk, "s_star": s_star}


def ols_ref(x: np.ndarray, F: np.ndarray) -> np.ndarray:
    """Plain OLS slope along axis 0, used by the self-tests as the reference slope."""
    dx = x - x.mean(0)
    return (dx * (F - F.mean(0))).sum(0) / (dx ** 2).sum(0)


# ------------------------------------------------------------------------------------------------ cells (4.1)
PREC = {("L", "ref"): ("tpL", "nO"), ("Lo", "ref"): ("tpLo", "nOo"), ("L", "fed-err"): ("nOp", "nO"),
        ("Lo", "fed-err"): ("nOp", "nOo"), ("L", "fed-drop"): ("nOp", "nOv"), ("Lo", "fed-drop"): ("nOp", "nOv")}
REC = {("L", "ref"): ("tpL", "nR"), ("Lo", "ref"): ("tpLo", "nRo"), ("L", "fed"): ("rfed", "nG"),
       ("Lo", "fed"): ("rfed", "nG")}


def ratio(num: np.ndarray, den: np.ndarray, empty: float) -> np.ndarray:
    return np.divide(num, den, out=np.full(len(den), empty, float), where=den > 0)


def common_support(cols: dict) -> np.ndarray:
    """Images whose gold is non-empty under (L, ref), (L-o, ref) and fed (M-04)."""
    return (cols["nR"] > 0) & (cols["nRo"] > 0) & (cols["nG"] > 0)


def counts_from_sets(ms: list, refs: list, mapped: set, pos: list, ab: list) -> dict:
    """Per-image counts from sets: O = ms, R = refs (union of references), L-o = mapped, G+ = pos, verified absent ab."""
    mm = [m & mapped for m in ms]
    c = {"nO": [len(m) for m in ms], "tpL": [len(m & g) for m, g in zip(ms, refs)], "nR": [len(g) for g in refs],
         "nRo": [len(g & mapped) for g in refs], "tpLo": [len(x & g) for x, g in zip(mm, refs)],
         "nOo": [len(x) for x in mm], "nOp": [len(x & p) for x, p in zip(mm, pos)],
         "nOv": [len(x & p) + len(x & a) for x, p, a in zip(mm, pos, ab)], "nG": [len(p) for p in pos]}
    return {k: np.array(v, float) for k, v in c.items()}


def s75_cells(cols: dict, idx: np.ndarray, support: np.ndarray | None = None) -> dict:
    """First backbone: every (v, p, r) through v3.oi_draws_extended by column substitution (as bracket.s75_cols):
    column 1 = precision numerator, 2 = denominator - numerator, 5 = recall denominator, 6 = recall numerator;
    F1_pos is the pooled-recall cell and F1_pos_macro_nonempty the per-image cell. Values in F1 points."""
    v = bracket.v
    n = len(cols["nO"])
    out = {"F": {}, "P": {}, "R": {}}
    for (vv, p), (pn, pd) in PREC.items():
        for r in ("ref", "fed"):
            rn, rdn = REC[(vv, r)]
            a = np.zeros((n, 10))
            a[:, 1], a[:, 2] = cols[pn], cols[pd] - cols[pn]
            a[:, 5], a[:, 6] = cols[rdn], cols[rn]
            pr = ratio(cols[rn], cols[rdn], np.nan)
            if support is not None:
                pr[~support] = np.nan
            o = v.oi_draws_extended(a, idx, pr)
            out["P"][(vv, p)] = o["P_pos"]
            out["R"][(vv, r, "mic")], out["R"][(vv, r, "img")] = o["R_pos"], o["R_pos_macro_nonempty"]
            out["F"][ckey((vv, p, r, "mic"))] = o["F1_pos"]
            out["F"][ckey((vv, p, r, "img"))] = o["F1_pos_macro_nonempty"]
    return out


def s75_oneref(ms: list, folds: list, idx: np.ndarray, support: np.ndarray | None = None) -> np.ndarray:
    """refs1_randk as v3 score_gold_variant: image_counts rows per draw, prf_draws_extended, mean over draws."""
    v = bracket.v
    vals = []
    for gf in folds:
        rows = [v.image_counts(m, g, v._ancestors) for m, g in zip(ms, gf)]
        if support is not None:
            rows = [r if ok else (*r[:3], float("nan"), *r[4:]) for r, ok in zip(rows, support)]
        vals.append(v.prf_draws_extended(rows, idx)["F1"])
    return np.mean(vals, axis=0)


def g2b_cells(cols: dict, idx: np.ndarray, W: np.ndarray, support: np.ndarray | None = None) -> dict:
    """Second backbone: score_g2b.scores by column substitution (as bracket.g2b_scores): reference-path rows give
    P with a reference precision and per-image recall, OIV7-path rows give fed precision and pooled recall;
    F = div(2PR, P + R, 0) as scores computes it; values in F1 points (100 F, as stat_slope)."""
    g = bracket.g
    one = np.ones(len(cols["nO"]))
    zero = np.zeros(len(cols["nO"]))

    def ref_rows(num, den, has=None):
        h = (den > 0).astype(float) if has is None else has
        return {"tp": num[None], "has": h[None], "rec": ratio(num, den, 0.0)[None], "m": den}

    P, R = {}, {}
    for (vv, p), (pn, pd) in PREC.items():
        P[(vv, p)] = (g.scores(ref_rows(cols[pn], cols[pd]), idx, W)["P"] if p == "ref" else
                      g.scores({"pm": cols[pn], "am": cols[pd] - cols[pn], "pos": one, "m": cols["nO"]}, idx, W)["P"])
    for (vv, r), (rn, rdn) in REC.items():
        has = (cols[rdn] > 0).astype(float) * (1.0 if support is None else support.astype(float))
        R[(vv, r, "img")] = g.scores({**ref_rows(cols[rn], cols[rdn], has), "m": cols["nO"]}, idx, W)["R"]
        R[(vv, r, "mic")] = g.scores({"pm": cols[rn], "am": zero, "pos": cols[rdn], "m": cols["nO"]}, idx, W)["R"]
    F = {ckey(c): 100 * g.div(2 * P[c[:2]] * R[(c[0], c[2], c[3])], P[c[:2]] + R[(c[0], c[2], c[3])], 0.0)
         for c in CELLS}
    return {"F": F, "P": P, "R": R}


def stack(per_system: list) -> np.ndarray:
    return np.stack(per_system)


def assemble_grid(names: list, x: np.ndarray, per_sys: dict, oneref: dict, n_plus: dict) -> dict:
    return {"systems": names, "x": x, "F": {k: stack([per_sys[s]["F"][k] for s in names]) for k in map(ckey, CELLS)},
            "P": {k: stack([per_sys[s]["P"][k] for s in names]) for k in per_sys[names[0]]["P"]},
            "R": {k: stack([per_sys[s]["R"][k] for s in names]) for k in per_sys[names[0]]["R"]},
            "F_oneref": stack([oneref[s] for s in names]), "n_plus": n_plus}


def n_plus_of(cols: dict, scored: np.ndarray, support: np.ndarray | None) -> dict:
    out = {}
    for c in CELLS:
        rn, rdn = REC[(c[0], c[2])]
        ok = cols[rdn][scored] > 0
        if support is not None and c[3] == "img":
            ok &= support[scored]
        out[ckey(c)] = int(ok.sum())
    return out


def coincidences(grid: dict) -> dict:
    out = {}
    out["P(L,fed-drop)=P(Lo,fed-drop)"] = float(np.max(np.abs(grid["P"][("L", "fed-drop")] -
                                                               grid["P"][("Lo", "fed-drop")])))
    for w in ("img", "mic"):
        out[f"R(L,fed,{w})=R(Lo,fed,{w})"] = float(np.nanmax(np.abs(grid["R"][("L", "fed", w)] -
                                                                    grid["R"][("Lo", "fed", w)])))
    return out


# ------------------------------------------------------------------------------------------------ backbone adapters
def s75_build(ctx: dict, ms: dict, mapped: set, B: int) -> dict:
    """First backbone grid from bracket.s75_context (registered draws idx_boot, first B_MSTAR rows for slopes)."""
    v = bracket.v
    names = list(ctx["systems"])
    g_all, pos = ctx["golds"]["refs_all"][0], ctx["golds"]["oiv7_verified"][0]
    idx = np.concatenate([ctx["full"], ctx["idx_boot"][:B]])
    per, per_cs, one, one_cs, colsd, checks = {}, {}, {}, {}, {}, {}
    for s in names:
        a = ctx["systems"][s]["a"]
        m = ms[s]
        cols = counts_from_sets(m, g_all, mapped, pos, [set() for _ in m])
        cols["nOp"], cols["nOv"], cols["rfed"], cols["nG"] = a[:, 1], a[:, 1] + a[:, 2], a[:, 6], a[:, 5]
        checks[s] = {"nOo=a0": bool(np.array_equal(cols["nOo"], a[:, 0])),
                     "tpLo=a0-a7": bool(np.array_equal(cols["tpLo"], a[:, 0] - a[:, 7]))}
        colsd[s] = cols
        cs = common_support(cols)
        per[s], per_cs[s] = s75_cells(cols, idx), s75_cells(cols, idx, cs)
        one[s] = s75_oneref(m, ctx["golds"]["refs1_randk"], idx)
        one_cs[s] = s75_oneref(m, ctx["golds"]["refs1_randk"], idx, cs)
    x = np.stack([np.concatenate([[np.log(ctx["systems"][s]["M_pt"])],
                                  np.log(np.maximum(ctx["systems"][s]["M_dr"][:B], v.EPS9))]) for s in names])
    scored = np.arange(len(g_all))
    cs_any = {s: common_support(colsd[s]) for s in names}
    grid = assemble_grid(names, x, per, one, n_plus_of(colsd[names[0]], scored, None))
    grid_cs = assemble_grid(names, x, per_cs, one_cs, n_plus_of(colsd[names[0]], scored, cs_any[names[0]]))
    return {"grid": grid, "grid_cs": grid_cs, "cols": colsd, "count_checks": checks, "scored": scored,
            "common_support_n": int(cs_any[names[0]].sum())}


def s75_slope(x: np.ndarray, F: np.ndarray) -> np.ndarray:
    return np.array([bracket.v.ols_slope(x[:, b], F[:, b]) for b in range(x.shape[1])])


def s75_ci(d: np.ndarray):
    v = bracket.v
    return [float(np.nanpercentile(d, v.PCT_LO)), float(np.nanpercentile(d, v.PCT_HI))]


def s75_registered(ctx: dict, ms: dict, B: int) -> dict:
    """Anchor cells through the registered routes: c0 = prf_draws_extended on image_counts rows (refs_all), c1 and
    the lower bracket = oi_draws_extended on bracket.s75_cols, one reference = refs1_randk; (S, B+1) arrays."""
    v = bracket.v
    names = list(ctx["systems"])
    idx = np.concatenate([ctx["full"], ctx["idx_boot"][:B]])
    out = {"c0": [], "c1": [], "lower": [], "one_ref": []}
    for s in names:
        d = ctx["systems"][s]
        rows = [v.image_counts(m, gg, v._ancestors) for m, gg in zip(ms[s], ctx["golds"]["refs_all"][0])]
        out["c0"].append(v.prf_draws_extended(rows, idx)["F1"])
        out["c1"].append(v.oi_draws_extended(bracket.s75_cols(d["a"], "registered"), idx, d["pr"])["F1_pos"])
        out["lower"].append(v.oi_draws_extended(bracket.s75_cols(d["a"], "lower"), idx, d["pr"])["F1_pos"])
        out["one_ref"].append(s75_oneref(ms[s], ctx["golds"]["refs1_randk"], idx))
    return {k: np.stack(x) for k, x in out.items()}


def g2b_build(ctx: dict) -> dict:
    """Second backbone grid from bracket.g2b_context (registered clean subset and weight matrix W)."""
    g = bracket.g
    ds, lx, names, idx = ctx["ds"], ctx["lx"], list(ctx["systems"]), ctx["idx"]
    lex = ds.lex[lx]
    mapped = lex["mapped"]
    g_all = ds.variants[lx]["refs_all"][0]
    pos = [{c for c, x in st.items() if x == "present"} for st in lex["oiv7"]]
    ab = [{c for c, x in st.items() if x == "absent"} for st in lex["oiv7"]]
    Wf = np.concatenate([np.ones((1, len(idx))), ctx["W"]])
    per, per_cs, one, one_cs, colsd, checks = {}, {}, {}, {}, {}, {}
    for s in names:
        cols = counts_from_sets(ds.ment(s, lx), g_all, mapped, pos, ab)
        cols["rfed"] = cols["nOp"]
        r = ctx["rows"][s]
        checks[s] = {"pm": bool(np.array_equal(cols["nOp"], r["pm"])),
                     "am": bool(np.array_equal(cols["nOv"] - cols["nOp"], r["am"])),
                     "pos": bool(np.array_equal(cols["nG"], r["pos"])),
                     "mapped": bool(np.array_equal(cols["nOo"], ctx["mapped"][s]))}
        colsd[s] = cols
        cs = common_support(cols)
        per[s], per_cs[s] = g2b_cells(cols, idx, Wf), g2b_cells(cols, idx, Wf, cs)
        r1 = ds.rows(s, "refs1_randk", lx)
        one[s] = 100 * g.scores(r1, idx, Wf)["F"]
        one_cs[s] = 100 * g.scores({**r1, "has": r1["has"] * cs[None, :].astype(float)}, idx, Wf)["F"]
    M = {s: g.scores(ds.rows(s, "refs_all", lx), idx, Wf)["M"] for s in names}
    with np.errstate(divide="ignore", invalid="ignore"):
        x = np.log(np.stack([M[s] for s in names]))
    cs0 = common_support(colsd[names[0]])
    grid = assemble_grid(names, x, per, one, n_plus_of(colsd[names[0]], idx, None))
    grid_cs = assemble_grid(names, x, per_cs, one_cs, n_plus_of(colsd[names[0]], idx, cs0))
    return {"grid": grid, "grid_cs": grid_cs, "cols": colsd, "count_checks": checks, "scored": idx,
            "common_support_n": int(cs0[idx].sum()), "M_point": {s: float(M[s][0]) for s in names}}


def g2b_slope(x: np.ndarray, F: np.ndarray) -> np.ndarray:
    return bracket.g.ols(x, F)


def g2b_ci_fn(ctx: dict):
    return lambda d: bracket.g.ci(d, ctx["lo_q"], ctx["hi_q"])


def g2b_registered(ctx: dict) -> dict:
    g = bracket.g
    ds, lx, idx = ctx["ds"], ctx["lx"], ctx["idx"]
    Wf = np.concatenate([np.ones((1, len(idx))), ctx["W"]])
    out = {"c0": [], "c1": [], "lower": [], "one_ref": []}
    for s in ctx["systems"]:
        out["c0"].append(100 * g.scores(ds.rows(s, "refs_all", lx), idx, Wf)["F"])
        out["c1"].append(100 * bracket.g2b_scores(ctx["rows"][s], ctx["mapped"][s], idx, Wf, "registered")["F"])
        out["lower"].append(100 * bracket.g2b_scores(ctx["rows"][s], ctx["mapped"][s], idx, Wf, "lower")["F"])
        out["one_ref"].append(100 * g.scores(ds.rows(s, "refs1_randk", lx), idx, Wf)["F"])
    return {k: np.stack(x) for k, x in out.items()}


def d_c1_0(cols: dict, scored: np.ndarray) -> dict:
    a, b = float(np.mean(cols["nRo"][scored])), float(np.mean(cols["nG"][scored]))
    return {"mean_R_cap_Lo": a, "mean_G_plus": b, "ratio": b / a if a > 0 else None}


# ------------------------------------------------------------------------------------------------ anchors (4.1)
def dig(d, key: list):
    for k in key:
        d = d[k]
    return d


def anchor_row(computed, stored, tol: float) -> dict:
    if stored is None:
        return {"computed": computed, "stored": None, "diff": None, "pass": None, "dropped": True}
    diff = abs(float(computed) - float(stored))
    return {"computed": float(computed), "stored": float(stored), "diff": diff, "pass": diff <= tol}


def read_key(obj, key: list):
    try:
        return dig(obj, key)
    except (KeyError, IndexError, TypeError):
        return None


def anchors_b1(reg: dict, names: list, x_pt: np.ndarray, files: dict) -> dict:
    """A1, A2 (bracket_result.json), A3 (xm3600_full_verdict.json, 0b2b3aa5 only) and A7 (a1_system_robustness.json,
    family XM3600); reg: registered (S, B+1) cells and the bracket points."""
    out = {"A1": anchor_row(reg["A1"], read_key(files["bracket"], ["sets", "s75", "slopes", "registered", "point"]),
                            TOL_A),
           "A2": anchor_row(reg["A2"], read_key(files["bracket"], ["sets", "s75", "slopes", "lower", "point"]), TOL_A),
           "A3": anchor_row(reg["A3"], read_key(files["verdict"], ["matcher_v2_tone_normalised",
                                                                    "n1_f1_vs_logM_slopes", "refs_all",
                                                                    "slope_F1_per_logM"]), TOL_A)}
    out["A7"] = a7_rows(names, x_pt, reg, files["a1"], "XM3600", ("1 ref", "5 refs", "label gold"), "loo")
    return out


def anchors_b2(reg: dict, names: list, x_pt: np.ndarray, files: dict) -> dict:
    a5 = read_key(files["g2b"], ["datasets", "xm600", "descriptive", "golds", "refs_all", "slope_F1_per_lnM"])
    out = {"A4": {"registered": anchor_row(reg["A4r"], read_key(files["bracket"], ["sets", "xm600", "slopes",
                                                                                    "registered", "point"]), TOL_A),
                  "lower": anchor_row(reg["A4l"], read_key(files["bracket"], ["sets", "xm600", "slopes", "lower",
                                                                               "point"]), TOL_A)},
           "A5": anchor_row(reg["A5"], a5[0] if isinstance(a5, list) and a5 else None, TOL_A)}
    out["A7"] = a7_rows(names, x_pt, reg, files["a1"], "G2-B xm600", ("1 ref", "label gold"), "minmax")
    return out


A7_CELL = {"1 ref": "one_ref", "5 refs": "c0", "label gold": "c1"}


def a7_rows(names, x_pt, reg, a1, family, cols, form) -> dict:
    out, dropped = {}, []
    for col in cols:
        y = reg[A7_CELL[col]][:, 0]
        full = float(ols_ref(x_pt[:, None], y[:, None])[0])
        loo = {s: float(ols_ref(np.delete(x_pt, i)[:, None], np.delete(y, i)[:, None])[0])
               for i, s in enumerate(names)}
        base = ["families", family, col]
        sf = read_key(a1, base + ["slope_full"])
        if sf is None:
            dropped.append(".".join(base + ["slope_full"]))
        else:
            out[f"{col}.slope_full"] = anchor_row(full, sf, TOL_A7)
        if form == "loo":
            stored = read_key(a1, base + ["loo"]) or {}
            for s in names:
                if stored.get(s) is None:
                    dropped.append(".".join(base + ["loo", s]))
                else:
                    out[f"{col}.loo.{s}"] = anchor_row(loo[s], stored[s], TOL_A7)
        else:
            for k, fn in (("loo_min", min), ("loo_max", max)):
                st = read_key(a1, base + [k])
                if st is None:
                    dropped.append(".".join(base + [k]))
                else:
                    out[f"{col}.{k}"] = anchor_row(fn(loo.values()), st, TOL_A7)
    return {"rows": out, "dropped_keys": dropped, "pass": all(r["pass"] for r in out.values())}


def anchors_pass(rows: dict) -> tuple[bool, str | None]:
    """All anchors of a backbone pass; else (False, first failing anchor id)."""
    for aid in ("A1", "A2", "A3", "A4", "A5", "A7"):
        r = rows.get(aid)
        if r is None:
            continue
        if aid == "A7":
            if not r["pass"]:
                return False, "A7"
        elif aid == "A4":
            if not (r["registered"]["pass"] and r["lower"]["pass"]):
                return False, "A4"
        elif not r["pass"]:
            return False, aid
    return True, None


# ------------------------------------------------------------------------------------------------ sentences (7.1-7.8, 18)
def fmt(x: float) -> str:
    return f"{x:+.2f}".replace("-", "−")


def fci(ci) -> str:
    return "[not finite]" if ci is None else f"[{fmt(ci[0])}, {fmt(ci[1])}]"


PLAYER_NAME = {"V": "the scoring vocabulary", "Pg": "the precision gold",
               "Ph": "the handling of mentions Open Images cannot verify", "Rg": "the recall gold",
               "Omega": "the recall pooling"}
TERM_NAME = {"scoring": "the scoring rule", "recall": "the recall gold's content",
             "vocab": "restricting scoring to classes with an Open Images mapping",
             "pooling": "the recall pooling (per image versus pooled)", "Pg": "the precision gold",
             "Ph": "scoring only the mentions the Open Images labels can judge"}
BRANCH_SHORT = {"T-C1-RG": "the recall gold's content carries the step",
                "T-C1-SC": "the scoring rule carries the step",
                "T-C1-BOTH": "both the scoring rule and the recall gold's content carry the step",
                "T-C1-VO": "the vocabulary or the pooling carries the step",
                "T-C1-NONE": "no single factor carries the step", "T-LEV0": "no factor is credited",
                "T-NR": "not computed"}
NOGO_SHORT = {"R-J1": "ordering fails", "R-J2": "step not positive", "R-LEV0": "step changes sign",
              "R-RULE": "rule carries it", "R-OTHER-vocab": "vocabulary carries it",
              "R-OTHER-pooling": "pooling carries it", "R-AG": "gold acts against", "R-OPEN": "carrier not identified",
              "R-NR": "not reproduced"}


def cap(s: str) -> str:
    return s[:1].upper() + s[1:]


def phi_ci(bb: dict, t: str) -> str:
    x = bb["reading"]["terms"][t]
    return f"{fmt(x['point'])} {fci(x['ci95'])}"


def verbose_words(bbs: list) -> str:
    """CC-608 J02."""
    return "the most verbose system" if bbs and all(b.get("s_star_is_most_verbose") for b in bbs) else \
        "the highest-leverage system"


def branch_sentence(b: str, bb: dict, both: dict) -> str:
    br, t = bb["branch"], bb["reading"]["terms"] if bb.get("reading") else {}
    if br == "T-NR":
        return t_nr(b, bb)
    if br == "T-LEV0":
        return (f"Without its highest-leverage system ({bb['s_star']}) the label step changes sign "
                f"({fmt(bb['delta_minus_sstar'])}); no factor is credited.")
    if br == "T-C1-RG":
        s = f"On XM3600 the change at the label step is carried by the recall gold's content ({phi_ci(bb, 'recall')})"
        if not both["completeness"]:
            r = bb["D_C1_0"]["ratio"]
            s += (f", a different gold, not a more complete one ({'n/a' if r is None else f'{r:.2f}'} times the "
                  "references within the mapped vocabulary)")
        return s + "."
    if br == "T-C1-SC":
        return ("On XM3600 the change at the label step is carried by the scoring rule, not by the recall gold: "
                + named_players(bb) + ".")
    if br == "T-C1-BOTH":
        return (f"Both the scoring rule ({fmt(t['scoring']['point'])} points; of which {fmt(t['Ph']['point'])} from "
                "scoring only the mentions the Open Images labels can judge) and the recall gold's content "
                f"({fmt(t['recall']['point'])} points) carry the change at the label step.")
    if br == "T-C1-VO":
        parts = [f"{TERM_NAME[g]} carries {phi_ci(bb, g)}" for g in ("vocab", "pooling") if t[g]["outcome"] == "carries"]
        return ("On XM3600 neither the scoring rule nor the recall gold carries the change at the label step; "
                + " and ".join(parts) + ".")
    return "No single factor carries the change at the label step on this backbone (all terms in Supplementary S7)."


def named_players(bb: dict) -> str:
    t = bb["reading"]["terms"]
    out = []
    for j in ("Pg", "Ph"):
        if t[j]["outcome"] == "carries":
            s = f"{TERM_NAME[j]} ({phi_ci(bb, j)})"
            if j == "Ph" and abs(bb["u_V"]) >= SESOI:
                s += f" ({fmt(bb['u_V'])} of it from mentions outside the mapped classes)"
            out.append(s)
    return " and ".join(out) if out else f"the two scoring players together ({phi_ci(bb, 'scoring')})"


def addons(bb: dict) -> dict:
    t = bb["reading"]["terms"]
    out = {}
    if bb["branch"] in ("T-C1-RG", "T-C1-SC", "T-C1-BOTH"):
        if t["vocab"]["outcome"] == "carries":
            out["T-C1-V"] = (f"Restricting scoring to classes with an Open Images mapping carries "
                             f"{phi_ci(bb, 'vocab')} of the step.")
        if t["pooling"]["outcome"] == "carries":
            out["T-C1-OMEGA"] = (f"…and the recall pooling (per image versus pooled) carries "
                                 f"{fmt(t['pooling']['point'])}.")
    ag = [f"{cap(TERM_NAME[k])} acts against the step ({phi_ci(bb, k)})." for k in GROUP_ORDER + ("Pg", "Ph")
          if t[k]["outcome"] == "against"]
    if ag:
        out["T-C1-AG"] = ag
    od = [f"{cap(PLAYER_NAME[j])}'s share depends on the order of the switches (range {fmt(x['min'])} to "
          f"{fmt(x['max'])}); its cells are reported instead (S7)." for j, x in bb["order_dependence"].items()
          if x["order_dependent"]]
    if od:
        out["T-OD"] = od
    return out


def t_nr(b: str, bb: dict) -> str:
    nr = bb["nr"]
    return (f"The {BNAME[b]}'s {nr['cell']} could not be reproduced through its registered scorer (anchor {nr['id']}: "
            f"{nr['value']} vs {nr['key_value']}); its attribution was not run.")


def carrying_terms(bb: dict) -> tuple[str, str] | None:
    """(names, values) of the groups that carry, for the T-C1-BB compact sentence."""
    t = bb["reading"]["terms"]
    ks = [g for g in GROUP_ORDER if t[g]["outcome"] == "carries"]
    if not ks:
        return None
    return " and ".join(TERM_NAME[g] for g in ks), "; ".join(phi_ci(bb, g) for g in ks)


def reasons(b: str, bb: dict) -> list:
    """PREREG 7.8 reason list, in its order; one entry per applicable reason: (id, text)."""
    if bb["state"] == "NR":
        return [("R-NR", "its cells could not be reproduced through the registered scorer")]
    out = []
    vw = verbose_words([bb])
    if bb["state"] == "FALLS":
        if not bb["J1"]["pass"]:
            out.append(("R-J1", f"the ordering fails without {', '.join(bb['J1']['breaking_systems'])}"))
        if bb["A"] == "LEV0":
            out.append(("R-LEV0", f"without {vw} the label step changes sign"))
        elif not bb["J2"]["pass"]:
            out.append(("R-J2", f"without {vw} the label step is not above zero "
                                f"({fmt(bb['J2']['delta_minus_sstar'])} {fci(bb['J2']['ci95'])})"))
        if bb["A"] == "RULE":
            out.append(("R-RULE", "scoring only the mentions the Open Images labels can judge carries it"))
        if bb["A"] == "OTHER":
            t = bb["reading"]["terms"]
            which = [k for k in ("vocab", "pooling") if t[k]["outcome"] == "carries"]
            names = {"vocab": "the scoring vocabulary", "pooling": "the recall pooling"}
            out.append((f"R-OTHER-{which[0]}", " and ".join(names[k] for k in which) + " carries it"))
        if bb["A"] == "AGAINST":
            out.append(("R-AG", "the gold's content acts against it"))
    if bb["state"] == "OPEN":
        out.append(("R-OPEN", "what carries it is not identified"))
    return out


def reason_text(b: str, bb: dict) -> str:
    return " and ".join(t for _, t in reasons(b, bb))


def t_j(bbs: dict) -> str:
    if all(bbs[b]["state"] != "NR" and bbs[b]["L"] == "PASS" for b in BACKBONES):
        d = " and ".join(f"{fmt(bbs[b]['J2']['delta_minus_sstar'])} {fci(bbs[b]['J2']['ci95'])}" for b in BACKBONES)
        return (f"Without any one system the ordering holds in every leave-one-out fit on both backbones, and without "
                f"{verbose_words([bbs[b] for b in BACKBONES])} the label step stays above zero ({d} points).")
    out = []
    for b in BACKBONES:
        bb = bbs[b]
        if bb["state"] == "NR":
            out.append(t_nr(b, bb))
        elif bb["L"] == "PASS":
            out.append(f"On the {BNAME[b]} the ordering holds in every leave-one-out fit, and without "
                       f"{verbose_words([bb])} the label step stays above zero "
                       f"({fmt(bb['J2']['delta_minus_sstar'])} {fci(bb['J2']['ci95'])} points).")
        else:
            js = [t for rid, t in reasons(b, bb) if rid in ("R-J1", "R-J2", "R-LEV0")]
            out.append(f"On the {BNAME[b]}, {' and '.join(js) or 'the leverage rule fails'}.")
    return " ".join(out)


def leverage_sentence(bbs: dict) -> str:
    s = ("A system has high leverage when its caption length is far from the others', so that it alone sets much of "
         "the slope (Table C1, column 'without the highest-leverage system')")
    fire = [b for b in BACKBONES if bbs[b]["state"] != "NR" and bbs[b].get("tlev1")]
    if fire:
        f0 = bbs[fire[0]]
        label = BNAME[fire[0]]
        if len(fire) == 2:
            f1 = bbs[fire[1]]
            label += f"; second: {fmt(f1['Delta'])} to {fmt(f1['delta_minus_sstar'])}"
        s += (f"; without {verbose_words([bbs[b] for b in fire])} the label step shrinks from {fmt(f0['Delta'])} to "
              f"{fmt(f0['delta_minus_sstar'])} points ({label}), so its attribution mainly describes that system's "
              "contrast with the others")
    return s + "."


def fill_sentences(bbs: dict, verdict: str, verdict_cs: str | None, both: dict, not_run: str | None = None) -> dict:
    """Every Section 7.1, 7.5, 7.8 and 18 sentence, filled from the per-backbone keys by rule."""
    S = {}
    for b in BACKBONES:
        bb = bbs[b]
        S[f"T-C1.{b}"] = branch_sentence(b, bb, both)
        if bb["state"] != "NR" and bb["branch"] != "T-LEV0":
            for k, x in addons(bb).items():
                S[f"{k}.{b}"] = x
        if bb["state"] != "NR" and bb.get("branch_cs") and bb["branch_cs"] != bb["branch"]:
            S[f"T-SUP.{b}"] = (f"On images whose gold is non-empty at every level, the reading is "
                               f"{BRANCH_SHORT[bb['branch_cs']]}; the difference comes from which images are averaged.")
    attr = [b for b in BACKBONES if bbs[b]["branch"] in ("T-C1-RG", "T-C1-SC", "T-C1-BOTH", "T-C1-VO", "T-C1-NONE")]
    if len(attr) == 2 and bbs["b1"]["branch"] != bbs["b2"]["branch"]:
        c1, c2 = carrying_terms(bbs["b1"]), carrying_terms(bbs["b2"])
        S["T-C1-BB"] = ("On the first backbone " + (f"{c1[0]} carry the label step ({c1[1]})" if c1 else
                                                     "no single factor carries the label step")
                        + "; on the second, " + (f"{c2[0]} ({c2[1]})" if c2 else "no single factor") + ".")
        S["RQ1b"] = ("What carries the slope change at the label step? " + S["T-C1.b1"] + "; " + S["T-C1.b2"])
    else:
        S["RQ1b"] = "What carries the slope change at the label step? " + " ".join(
            S[f"T-C1.{b}"] for b in BACKBONES if S.get(f"T-C1.{b}"))
    branch = S.get("T-C1-BB") or " ".join(S[f"T-C1.{b}"] for b in BACKBONES if S.get(f"T-C1.{b}"))
    shares = " and ".join(f"{bbs[b]['ph_last_share']:.1f}%" for b in BACKBONES
                          if bbs[b]["state"] != "NR" and bbs[b].get("ph_last_share") is not None)
    S["C1-PARAGRAPH"] = ("The label step changes five things at once: the scoring vocabulary, the precision gold, the "
                         "handling of mentions Open Images cannot verify, the recall gold and the recall pooling. An "
                         f"order-averaged attribution over 24 cells gives Table C1. {branch} The unknown-handling step "
                         f"taken last ({shares} of the step) was known before this analysis.")
    S["LEVERAGE"] = leverage_sentence(bbs)
    S["T-J"] = t_j(bbs)
    S["A-06"] = ("The systems are held fixed: each backbone's six systems are a 3 × 2 design (adapters or "
                 "temperatures by prompt), not a sample, so the intervals describe image variability and the "
                 "attribution describes these systems; no systems are added here (system jackknife: Supplementary "
                 "Table S7.8).")
    S["TIER"] = "These analyses are post hoc and change no registered verdict."
    S["DEPOSIT"] = ("The full attribution outputs (24-cell grids, attributions by order and by system, and "
                    "leave-one-out values) are deposited with the code, with every number keyed.")
    S["REPORTING-RULE"] = ("When a federated gold (Open Images, LVIS) is used with verified precision, report each "
                           "system's verifiable share and the unknown-as-error score beside it.")
    S.update(verdict_sentences(bbs, verdict, verdict_cs, not_run))
    return S


def verdict_sentences(bbs: dict, verdict: str, verdict_cs: str | None, not_run: str | None) -> dict:
    S = {}
    stands = [b for b in BACKBONES if bbs[b]["state"] == "STANDS"]
    part = any(bbs[b]["phi_point"]["Pg"] + bbs[b]["phi_point"]["Rg"] < bbs[b]["Delta"] for b in stands)  # J03
    po = "part of " if part else ""
    if verdict == "GO":
        vw = verbose_words([bbs[b] for b in BACKBONES])
        S["VERDICT-LINE"] = (f"GO: the main finding stands. On both backbones the gold's content carries {po}the label "
                             f"step, and the ordering and the label step survive removing any one system and {vw}. "
                             "Paper A continues as planned.")
        S["ABSTRACT-HEAD"] = f"gold content carries {po}the label step on both backbones, also without {vw};"
        S["HIGHLIGHT-1"] = ("On XM3600 gold content carries part of the label-step change on both backbones" if part
                            else "On XM3600 gold content carries the label-step slope change on both backbones")
        S["CONTRIBUTION-1"] = f"; post hoc, gold content carries {po}its label step on both backbones"
        S["SEC1"] = (f"Post hoc, the gold's content carries {po}the label step on both backbones, also without {vw} "
                     "(Section 6.2).")
        S["SEC10"] = f"; post hoc, its gold content carries {po}that step on both backbones"
    elif verdict == "CONDITIONAL-ONE":
        b = stands[0]
        o = "b2" if b == "b1" else "b1"
        S["VERDICT-LINE"] = (f"CONDITIONAL: the main finding stands on the {BNAME[b]} only. On the {BNAME[o]}, "
                             f"{reason_text(o, bbs[o])}. Paper A continues with the sentences below changed; the "
                             f"{BNAME[o].split()[0]}-backbone support is no longer claimed for the gold reading.")
        S["ABSTRACT-HEAD"] = f"gold content carries {po}the label step on the {BNAME[b]} only;"
        S["HIGHLIGHT-1"] = ("On XM3600 gold content carries part of the label-step change on one backbone only" if part
                            else "On XM3600 gold content carries the label-step slope change on one backbone only")
        S["CONTRIBUTION-1"] = f"; post hoc, gold content carries {po}its label step on the {BNAME[b]} only"
        S["SEC1"] = f"Post hoc, the gold's content carries {po}the label step on the {BNAME[b]} only (Section 6.2)."
        S["SEC10"] = f"; post hoc, its gold content carries {po}that step on the {BNAME[b]} only"
    elif verdict == "CONDITIONAL-OPEN":
        rs = "; ".join(f"{BNAME[b]}: {reason_text(b, bbs[b])}" for b in BACKBONES)
        S["VERDICT-LINE"] = ("CONDITIONAL: the ordering survives the leverage rule, but what carries the label step is "
                             f"not identified ({rs}). Paper A continues as a report of the registered ordering only; no "
                             "sentence credits the gold's content with the label step.")
        S["ABSTRACT-HEAD"] = "what carries the label step is not identified;"
        one_nr = any(bbs[b]["state"] == "NR" for b in BACKBONES)  # N2
        S["HIGHLIGHT-1"] = ("XM3600 label step: what carries the slope change is not identified "
                            f"({'one backbone' if one_nr else 'two backbones'})")
        S["CONTRIBUTION-1"] = "; post hoc, what carries its label step is not identified"
        j1ok = [b for b in BACKBONES if bbs[b]["state"] == "OPEN" and bbs[b]["J1"]["pass"]]
        where = "both backbones" if len(j1ok) == 2 else f"the {BNAME[j1ok[0]]}" if j1ok else "no backbone"
        S["SEC1"] = ("Post hoc, what carries the label step is not identified (Section 6.2); the ordering survives "
                     f"removing any one system on {where}.")
        S["SEC10"] = "; post hoc, what carries that step is not identified"
    elif verdict == "NO-GO":
        falls = [b for b in BACKBONES if bbs[b]["state"] == "FALLS"]
        each = " ".join(f"On the {BNAME[b]}, {reason_text(b, bbs[b])}." for b in falls)
        S["VERDICT-LINE"] = (f"NO-GO: the main finding does not stand. {each} Paper A is cut to a short negative-result "
                             "report.")
        S["TITLE"] = ("Gold, Scoring Rule and the Verbosity Slope of Object Hallucination Metrics: A Registered Audit "
                      "with a Negative Result")
        S["ABSTRACT-HEAD"] = f"the label step is not carried by gold content ({nogo_short(bbs, falls)});"
        S["REPORT-ABSTRACT"] = [
            "Object hallucination scores (CHAIR, object F1) depend on an incomplete gold object set.",
            "We registered the prediction that object F1's verbosity slope is ordered from one reference to all "
            "references to verified labels, and it passed on 600 Crossmodal-3600 images with two Qwen backbones.",
            "The informative label step changes the gold and the precision rule at once.",
            "A registered post hoc test attributed it over 24 scoring cells and refitted every slope without each "
            "system.",
            each,
            "So the ordering does not show that the gold's content sets the verbosity slope; it is not evidence for "
            "gold completeness as the factor of score validity.",
            "<count> registered predictions failed (<count> of five on Crossmodal-3600)."]
        S["REPORT-ABSTRACT-FILL"] = "the two counts of the last sentence are filled from the S4.0 ledger at writing (CC-608 N3)"
        S["REPORT-HIGHLIGHTS"] = ["A registered gold ladder for object F1 passed on XM3600 with two backbones",
                                  "Its label step is not carried by the gold's content under a registered test",
                                  "Reference-gold slope signs on XM3600 rest on one verbose system"]
    else:
        nr_ids = [bbs[b]["nr"]["id"] for b in BACKBONES if bbs[b].get("nr")]
        why = (f"the run stopped ({not_run})" if not_run else
               f"both backbones' anchors failed ({', '.join(nr_ids)})")
        S["VERDICT-LINE"] = (f"NO VERDICT: {why}. Nothing in Paper A changes. A new licence (after a failed run) or an "
                             "amendment ruled before any further computation (after failed anchors) is needed; until "
                             "then Paper A does not continue past this test.")
    if verdict != "NO VERDICT":
        if verdict_cs and verdict_cs != verdict:
            S["VERDICT-LINE"] += f" (on common support: {verdict_cs})"
        S["SHARES"] = [f"Shares of the label step on the {BNAME[b]} (Δ = {fmt(bbs[b]['Delta'])}): gold content "
                       f"{fmt(bbs[b]['phi_point']['Pg'] + bbs[b]['phi_point']['Rg'])}, scoring rule "
                       f"{fmt(bbs[b]['phi_point']['Ph'])}, vocabulary {fmt(bbs[b]['phi_point']['V'])}, pooling "
                       f"{fmt(bbs[b]['phi_point']['Omega'])} points." for b in BACKBONES if bbs[b]["state"] != "NR"]
        if verdict != "NO-GO":
            S["TITLE"] = "Gold, Scoring Rule and the Verbosity Slope of Object Hallucination Metrics: A Registered Audit"
    S["PART-OF-FORM"] = part
    return S


def nogo_short(bbs: dict, falls: list) -> str:
    """NO-GO abstract head, '<reasons, at most 8 words>': the first reason of each FALLS backbone, short form."""
    shorts = [NOGO_SHORT[reasons(b, bbs[b])[0][0]] for b in falls]
    if len(set(shorts)) == 1:
        where = "both backbones" if len(falls) == 2 else f"the {BNAME[falls[0]]}"
        return f"{shorts[0]} on {where}"
    return " and ".join(shorts)


def fill_checks(S: dict) -> dict:
    head = S.get("ABSTRACT-HEAD")
    hl = S.get("HIGHLIGHT-1")
    return {"abstract_head_words": None if head is None else len(head.split()),
            "abstract_head_ok": head is None or len(head.split()) <= 17,
            "highlight_1_chars": None if hl is None else len(hl), "highlight_1_ok": hl is None or len(hl) <= 85,
            "report_highlights_ok": all(len(h) <= 85 for h in S.get("REPORT-HIGHLIGHTS", []))}


# ------------------------------------------------------------------------------------------------ paper-level reading
def backbone_record(b: str, an: dict | None, an_cs: dict | None, ranks: dict | None, nr: dict | None,
                    dc10: dict | None) -> dict:
    if nr is not None or an is None:
        return {"state": "NR", "A": "NR", "L": None, "branch": "T-NR", "nr": nr,
                "s_star_is_most_verbose": (ranks or {}).get("s_star_is_most_verbose")}
    rd = an["reading"]
    return {"state": an["state"], "A": an["A"], "L": an["L"], "J1": an["J1"], "J2": an["J2"], "reading": rd,
            "branch": an["branch"], "branch_cs": an_cs["branch"] if an_cs else None, "Delta": float(an["delta"][0]),
            "delta_minus_sstar": float(an["delta_minus"][an["s_star"]][0]), "s_star": an["s_star"],
            "s_star_is_most_verbose": ranks["s_star_is_most_verbose"], "tlev1": an["tlev1"],
            "phi_point": {j: float(an["phi"][j][0]) for j in PLAYERS}, "u_V": float(an["ph_split"]["u_V"][0]),
            "order_dependence": an["order_dependence"], "ph_last_share": an["ph_last_share"], "D_C1_0": dc10,
            "state_cs": an_cs["state"] if an_cs else None}


def paper_reading(bbs: dict, bbs_cs: dict | None, not_run: str | None = None) -> dict:
    if not_run:
        verdict, vcs = "NO VERDICT", None
    else:
        verdict = verdict_of(bbs["b1"]["state"], bbs["b2"]["state"])
        vcs = verdict_of(*(bbs_cs[b]["state"] for b in BACKBONES)) if bbs_cs else None
    both = {"completeness": all(bbs[b]["state"] != "NR" and bbs[b]["reading"]["terms"]["recall"]["outcome"] ==
                                "carries" and (bbs[b]["D_C1_0"] or {}).get("ratio") is not None and
                                bbs[b]["D_C1_0"]["ratio"] >= COMPLETENESS_RATIO for b in BACKBONES)}
    S = fill_sentences(bbs, verdict, vcs, both, not_run) if not not_run else verdict_sentences(bbs, verdict, None,
                                                                                                not_run)
    return {"verdict": verdict, "verdict_common_support": vcs, "sentences": S, "fill_checks": fill_checks(S),
            "completeness_allowed": both["completeness"],
            "reasons": {b: [{"id": i, "text": t} for i, t in reasons(b, bbs[b])] for b in BACKBONES
                        if bbs[b]["state"] in ("FALLS", "OPEN", "NR")} if not not_run else {}}


# ------------------------------------------------------------------------------------------------ outputs and custody
def custody_check(obj, captions: list) -> list:
    """Outputs hold counts, rates, slopes, shares, intervals, sha256 values and the fixed sentences; never a caption,
    reference or label text, never per-image data (11.5, T12)."""
    bad = []
    texts = [c for c in captions if isinstance(c, str) and len(c) >= 12]

    def walk(o, path):
        if isinstance(o, dict):
            if len(o) > 64:
                bad.append(f"{path}: dict of {len(o)} entries (per-image data?)")
            for k, x in o.items():
                walk(x, f"{path}.{k}")
        elif isinstance(o, (list, tuple)):
            if len(o) > 64:
                bad.append(f"{path}: list of {len(o)} entries (per-image data?)")
            for i, x in enumerate(o):
                walk(x, f"{path}[{i}]")
        elif isinstance(o, str):
            if any(t in o for t in texts):
                bad.append(f"{path}: holds caption text")
    walk(obj, "")
    return bad


def sidecar_text(name: str, data: bytes) -> str:
    return f"{hashlib.sha256(data).hexdigest()}  {name}\n"


def write_once(out: Path, name: str, data: bytes, written: list) -> str:
    p = out / name
    if p.exists() or Path(str(p) + ".sha256").exists():
        raise Stop(f"refused: {p} exists (write-once)")
    out.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data)
    written.append(p)
    Path(str(p) + ".sha256").write_text(sidecar_text(name, data), encoding="utf-8")
    written.append(Path(str(p) + ".sha256"))
    sha = hashlib.sha256(data).hexdigest()
    print(json.dumps({"wrote": f"{OUT_DIR}/{name}", "sha256": sha}), flush=True)
    return sha


def finite(o):
    """JSON-safe copy: numpy scalars to Python, non-finite floats to None."""
    if isinstance(o, dict):
        return {str(k): finite(x) for k, x in o.items()}
    if isinstance(o, (list, tuple)):
        return [finite(x) for x in o]
    if isinstance(o, (np.bool_, bool)):
        return bool(o)
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (float, np.floating)):
        return float(o) if math.isfinite(o) else None
    return o


def jbytes(obj) -> bytes:
    return (json.dumps(finite(obj), indent=1, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")


def env_record() -> dict:
    return {"python": platform.python_version(), "numpy": np.__version__, "flags_isolated": bool(sys.flags.isolated),
            "flags_dont_write_bytecode": bool(sys.flags.dont_write_bytecode), "user_site_appended": USER_SITE,
            "sys_path_last": sys.path[-1], "OMP_NUM_THREADS": os.environ.get("OMP_NUM_THREADS"),
            "OPENBLAS_NUM_THREADS": os.environ.get("OPENBLAS_NUM_THREADS"),
            "MKL_NUM_THREADS": os.environ.get("MKL_NUM_THREADS"), "niceness": os.nice(0)}


# ------------------------------------------------------------------------------------------------ the invocation
def census_p1(state: dict, selftest: bool) -> dict:
    """S0 G-CENSUS in phase P1: bracket.PINS (35 paths, through bracket.check_pins), the six sidecars against the G1
    pins, the tracked P1 inputs by git blob id; a mismatch stops the backbone(s) it belongs to."""
    rec = {"pins": None, "sidecars": {}, "tracked": {}}
    if selftest:
        return {"skipped": "synthetic tree (bracket.check_pins and score_g2b.check_pins are no-ops in selftest)"}
    try:
        bracket.check_pins()
        rec["pins"] = "35 of 35 equal bracket.PINS"
    except SystemExit as e:
        bad = refused_paths(e)
        rec["pins"] = {"differ": bad}
        if any(p.endswith(".py") for p in bad):  # bracket.load_modules executes both backbones' code in one step
            raise Stop(f"refused: pinned code differs from bracket.PINS; a changed instrument never executes: {bad}")
        stop(state, backbones_of(bad), "G-CENSUS", f"bracket.PINS differ: {bad}")
    for rel in SIDECARS:
        want = g1_pins.SIDECAR_SHA256.get(rel)
        got = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() if (ROOT / rel).is_file() else None
        rec["sidecars"][rel] = {"sha256": got, "pin": want, "ok": want is not None and got == want}
        if not rec["sidecars"][rel]["ok"]:
            stop(state, {"b2"}, "G-CENSUS", f"sidecar {rel} differs from its G1 pin")
    for rel in TRACKED_P1:
        rec["tracked"][rel] = tracked_ok(rel, state)
    return rec


def tracked_ok(rel: str, state: dict) -> dict:
    data = (ROOT / rel).read_bytes() if (ROOT / rel).is_file() else b""
    blob, sha = TRACKED[rel]
    ok = blob_id(data) == blob and hashlib.sha256(data).hexdigest() == sha
    if not ok:
        stop(state, backbones_of([rel]), "G-CENSUS", f"{rel} differs from its blob {blob[:8]}")
    return {"blob": blob, "sha256": sha, "ok": ok}


def stop(state: dict, bs: set, aid: str, why: str) -> None:
    for b in sorted(bs):
        if state["nr"].get(b) is None:
            state["nr"][b] = {"id": aid, "cell": "inputs", "value": why, "key_value": "the registered pin"}
            line = f"<UTC> | A-GONOGO-{aid} | {BNAME[b]} stopped: {why}"
            state["log_lines"].append(line)
            print("LOG-LINE " + line, flush=True)


def load_modules(state: dict, selftest: bool) -> None:
    if selftest:
        sys.path.insert(0, str(ROOT / "scripts/g2b"))
        import score_g2b  # noqa: F401  pre-imported so that its check_pins is a no-op (selftest only)
        score_g2b.check_pins = lambda reg: []
    try:
        bracket.load_modules()
    except SystemExit as e:
        bad = refused_paths(e)
        stop(state, backbones_of(bad), "G-CENSUS", f"G2-B frozen files differ: {bad}")
    if selftest:
        bracket.v.PREREG_JSON = ROOT / PREREG_B1  # the v3 module's ROOT is absolute (/mnt/d/...); test tree only


def closure_now() -> dict:
    """Files under the root in sys.modules (10.5 rule), plus the v3 module, which bracket.load_modules executes
    without entering it in sys.modules."""
    out = {}
    for m in list(sys.modules.values()) + [getattr(bracket, "v", None)]:
        f = getattr(m, "__file__", None)
        if f and os.path.realpath(f).startswith(ROOT_S + os.sep):
            out[os.path.relpath(os.path.realpath(f), ROOT_S)] = None
    return dict(sorted(out.items()))


def check_closure(selftest: bool) -> dict:
    now = closure_now()
    pinned = g1_pins.EXECUTED_CLOSURE
    if selftest:
        return {"modules": list(now), "checked": False}
    if pinned is None:
        raise Stop("refused: g1_pins.EXECUTED_CLOSURE not filled (G1)")
    extra = sorted(set(now) - set(pinned))
    if extra:
        raise Stop(f"refused: modules outside the executed closure recorded at G1: {extra}")
    return {"modules": list(now), "checked": True}


def s1_b1(state: dict) -> dict | None:
    """S1 for the first backbone, label-free: names from v.PREREG_JSON, ids from xm3600_subset.txt, captions through
    v.load_preds_file, M_is = distinct matched classes (objects_in, raw_tone=False)."""
    v, g = bracket.v, bracket.g
    names = g.jload(v.PREREG_JSON)["systems_queued_in_58_z"]
    ids = sorted((ROOT / SUBSET).read_text(encoding="utf-8").split())
    ms, M, caps_all = {}, {}, []
    for name in names:
        caps = v.load_preds_file(ROOT / f"data/results/xm3600/{name}.preds.json")
        if any(i not in caps for i in ids):
            stop(state, {"b1"}, "S1", f"{name} lacks registered ids")
            return None
        ms[name] = [set(v.objects_in(caps[i], raw_tone=False)) for i in ids]
        M[name] = float(np.mean([len(m) for m in ms[name]]))
        caps_all += [caps[i] for i in ids]
    return {"names": names, "ids": ids, "ms": ms, "M": M, "captions": caps_all}


def s1_b2(state: dict) -> dict | None:
    """S1 for the second backbone, label-free: the G2-B LADDER through score_g2b.load_runs (sidecars and provenance),
    the clean subset by score_g2b.is_clean, M over clean images with the registered matcher."""
    g = bracket.g
    reg = g.jload(g.PREREG)
    runs = [r for r in reg["runs"] if r["dataset"] == "xm600"]
    caps, excluded = g.load_runs({**reg, "runs": runs}, ROOT / OUT_G2B, {"xm600": reg["datasets"]["xm600"]["n_images"]})
    if excluded:
        stop(state, {"b2"}, "S1", f"runs excluded by score_g2b.load_runs: {sorted(excluded)}")
        return None
    lang = {r["run_id"]: ("en" if r["prompt_mode"].endswith("_en") else "vi") for r in reg["runs"]}
    lad = reg["families"]["xm600"]["LADDER"]
    ids = sorted((ROOT / SUBSET).read_text(encoding="utf-8").split())
    clean = np.array([k for k, i in enumerate(ids) if all(i in caps[s] and g.is_clean(caps[s][i], lang.get(s, "vi"))
                                                          for s in lad)], int)
    ms = {s: g.mentions(caps[s], ids, g.MATCH["objects_in"][lang.get(s, "vi")]) for s in lad}
    M = {s: float(np.mean([len(ms[s][k]) for k in clean])) for s in lad}
    return {"names": lad, "ids": ids, "clean": clean, "M": M,
            "captions": [c for s in lad for c in caps[s].values() if isinstance(c, str)]}


def census_p3(state: dict, selftest: bool) -> dict:
    """P3 census before any P3 input is parsed: the tracked P3-only inputs by git blob id (the P1 lists cannot open
    them; their sha256 pins in bracket.PINS were checked in P1 where present)."""
    if selftest:
        return {"skipped": "synthetic tree"}
    return {rel: tracked_ok(rel, state) for rel in TRACKED if rel not in TRACKED_P1}


def load_anchor_files() -> dict:
    """The anchor function's file reads; only the named keys are used (anchors_b1, anchors_b2)."""
    return {k: json.loads((ROOT / p).read_text(encoding="utf-8")) for k, p in ANCHOR_FILES.items()}


def install_caps(cpu_s: float, wall_s: float) -> None:
    def hit(signum, frame):
        raise CapExceeded(f"cap reached ({signal.Signals(signum).name})")
    signal.signal(signal.SIGXCPU, hit)
    signal.signal(signal.SIGALRM, hit)
    soft = int(math.ceil(cpu_s))
    hard = resource.getrlimit(resource.RLIMIT_CPU)[1]
    resource.setrlimit(resource.RLIMIT_CPU, (soft, hard if hard == resource.RLIM_INFINITY or hard > soft else soft + 1))
    signal.setitimer(signal.ITIMER_REAL, wall_s)


def set_hash_only() -> None:
    """The hash-only list (AU3-02): the 35 bracket.PINS paths and the G2-B frozen_files paths."""
    ff = json.loads((ROOT / PREREG_B2).read_text(encoding="utf-8"))["frozen_files"]
    _H["hash_only"] = frozenset(bracket.PINS) | {r["path"] for r in ff["instruments"] + ff["data"]}
    _H["closure"] = frozenset(g1_pins.EXECUTED_CLOSURE or ())


def pipeline(selftest: bool, simulate: str | None, written: list) -> dict:
    """S0 -> S1 -> RANKS -> P3 -> anchors -> cells -> attribution -> readings -> verdict; returns the outputs."""
    state = {"nr": {}, "log_lines": [], "written": written, "events_at_ranks": None}
    out_dir = ROOT / OUT_DIR
    set_hash_only()
    census = census_p1(state, selftest)
    load_modules(state, selftest)
    closure = check_closure(selftest)
    v, g = bracket.v, bracket.g
    s1 = {"b1": s1_b1(state) if "b1" not in state["nr"] else None,
          "b2": s1_b2(state) if "b2" not in state["nr"] else None}
    ranks = {b: leverage(s1[b]["names"], s1[b]["M"]) for b in BACKBONES if s1[b]}
    ranks_obj = {"registration": REGISTRATION, "prereg_sha256": PREREG_SHA256, "backbone": {
        b: ranks.get(b, {"NR": state["nr"].get(b)}) | {"M_check": "asserted in S3 against the registered context "
                                                                   "(C1_ANCHORS.json backbone.<b>.M_check)"}
        for b in BACKBONES}, **env_record()}
    ranks_sha = write_once(out_dir, "RANKS.json", jbytes(ranks_obj), state["written"])
    state["events_at_ranks"] = len(_H["events"])
    if simulate == "cap":
        raise CapExceeded("simulated cap (selftest)")
    set_phase("P3")
    census3 = census_p3(state, selftest)
    if simulate == "error":
        raise RuntimeError("simulated error (selftest)")
    B1 = v.B_MSTAR
    ctx = {}
    for b, fn in (("b1", bracket.s75_context), ("b2", bracket.g2b_context)):
        if b not in state["nr"]:
            try:
                ctx[b] = fn()
            except SystemExit as e:
                stop(state, {b}, "S3", f"registered context refused: {e}")
    ci_fns = {"b1": s75_ci, **({"b2": g2b_ci_fn(ctx["b2"])} if "b2" in ctx else {})}
    files = load_anchor_files()
    anchors, mchk, reg, built = {}, {}, {}, {}
    if "b1" in ctx:
        c = ctx["b1"]
        mchk["b1"] = m_check(s1["b1"]["M"], {s: float(c["systems"][s]["M_pt"]) for s in c["systems"]},
                             list(c["ids"]) == s1["b1"]["ids"] and list(c["systems"]) == list(s1["b1"]["names"]))
        r = s75_registered(c, s1["b1"]["ms"], B1)
        x_pt = np.log(np.array([c["systems"][s]["M_pt"] for s in c["systems"]]))
        r["bracket"] = {m: bracket.s75_bracket(c, m) for m in ("registered", "lower")}
        r.update(A1=r["bracket"]["registered"]["point"], A2=r["bracket"]["lower"]["point"],
                 A3=v.ols_slope(x_pt, r["c0"][:, 0]))
        reg["b1"] = r
        anchors["b1"] = anchors_b1(r, list(c["systems"]), x_pt, files)
    if "b2" in ctx:
        c = ctx["b2"]
        r = g2b_registered(c)
        Mp = {s: float(g.scores(c["ds"].rows(s, "refs_all", c["lx"]), c["idx"], np.ones((1, len(c["idx"]))))["M"][0])
              for s in c["systems"]}
        mchk["b2"] = m_check(s1["b2"]["M"], Mp, list(c["ids"]) == s1["b2"]["ids"]
                             and np.array_equal(c["idx"], s1["b2"]["clean"]))
        x_pt = np.log(np.array([Mp[s] for s in c["systems"]]))
        one = np.ones((1, len(c["idx"])))
        r["bracket"] = {m: bracket.g2b_bracket(c, m) for m in ("registered", "lower")}
        r.update(A4r=r["bracket"]["registered"]["point"], A4l=r["bracket"]["lower"]["point"],
                 A5=float(g.stat_slope([g.scores(c["ds"].rows(s, "refs_all", c["lx"]), c["idx"], one)
                                        for s in c["systems"]], c["floor"])[0]))
        reg["b2"] = r
        anchors["b2"] = anchors_b2(r, list(c["systems"]), x_pt, files)
    for b in list(anchors):
        ok, aid = anchors_pass(anchors[b])
        if not mchk[b]["pass"]:
            stop(state, {b}, "M-CHECK", f"S1 M differs from the registered context M (max {mchk[b]['max_abs_diff']})")
        elif not ok:
            row = anchors[b][aid]
            if aid == "A4":
                row = row["registered"] if not row["registered"]["pass"] else row["lower"]
            cell = {"A1": "label cell", "A2": "lower-bracket cell", "A3": "all-references cell", "A4": "label or "
                    "lower-bracket cell", "A5": "all-references cell", "A7": "leave-one-out slopes"}[aid]
            if aid == "A7":
                bad = next(k for k, x in row["rows"].items() if not x["pass"])
                val, key = row["rows"][bad]["computed"], row["rows"][bad]["stored"]
            else:
                val, key = row["computed"], row["stored"]
            state["nr"][b] = {"id": aid, "cell": cell, "value": fmt(val) if val is not None else "n/a",
                              "key_value": fmt(key) if key is not None else "missing"}
    # S3b: cells only for backbones whose anchors pass
    an, an_cs, dc10, coin = {}, {}, {}, {}
    for b in BACKBONES:
        if b in state["nr"] or b not in ctx:
            continue
        c = ctx[b]
        if b == "b1":
            vmap = v.xo.resolve_map(ROOT / DESC)
            bu = s75_build(c, s1["b1"]["ms"], set(vmap), B1)
            slope_fn, ci_fn, mc = s75_slope, s75_ci, True
        else:
            bu = g2b_build(c)
            slope_fn, ci_fn, mc = g2b_slope, ci_fns["b2"], False
        built[b] = bu
        s_star = ranks[b]["s_star"]
        an[b] = analyse_backbone(bu["grid"], slope_fn, ci_fn, mc, s_star)
        an_cs[b] = analyse_backbone(bu["grid_cs"], slope_fn, ci_fn, mc, s_star)
        dc10[b] = d_c1_0(bu["cols"][bu["grid"]["systems"][0]], bu["scored"])
        F = bu["grid"]["F"]
        coin[b] = {**coincidences(bu["grid"]),
                   **{f"grid {k} = registered": float(np.max(np.abs(F[ckey(cc)] - reg[b][k])))
                      for k, cc in (("c0", C0), ("c1", C1), ("lower", LOWER))},
                   "grid one_ref = registered": float(np.max(np.abs(bu["grid"]["F_oneref"] - reg[b]["one_ref"]))),
                   **{f"grid {k} slope = bracket {m} point": abs(float(an[b]["beta"][ckey(cc)][0]) -
                                                                  reg[b]["bracket"][m]["point"])
                      for k, cc, m in (("c1", C1, "registered"), ("lower", LOWER, "lower"))},
                   **{f"grid {k} per-system F = bracket {m}": max(abs(float(F[ckey(cc)][i, 0]) - reg[b]["bracket"][m][
                       "per_system"][s]["F1" if b == "b1" else "F"]) for i, s in enumerate(bu["grid"]["systems"]))
                      for k, cc, m in (("c1", C1, "registered"), ("lower", LOWER, "lower"))},
                   "count_checks": bu["count_checks"], "identity_max_abs": an[b]["identity_max_abs"]}
        bad = [k for k, x in coin[b].items() if isinstance(x, float) and not x <= COINCIDENCE_TOL]
        bad += [f"{s}:{k}" for s, ch in coin[b]["count_checks"].items() for k, ok in ch.items() if not ok]
        if bad:
            raise Stop(f"coincidence checks fail on the {BNAME[b]}: {bad}")
    bbs = {b: backbone_record(b, an.get(b), an_cs.get(b), ranks.get(b), state["nr"].get(b), dc10.get(b))
           for b in BACKBONES}
    bbs_cs = {b: backbone_record(b, an_cs.get(b), None, ranks.get(b), state["nr"].get(b), dc10.get(b))
              for b in BACKBONES}
    paper = paper_reading(bbs, bbs_cs)
    caps_all = sum((s1[b]["captions"] for b in BACKBONES if s1.get(b)), [])
    outs = assemble_outputs(state, census, census3, closure, ranks_sha, anchors, mchk, built, an, an_cs, dc10,
                            coin, bbs, paper, ci_fns)
    bad = custody_check(outs, caps_all)
    if bad:
        raise Stop(f"custody check: {bad[:5]}")
    shas = {}
    for name in OUTPUTS:
        if name == "RANKS.json":
            continue  # written once in S1, before P3 (CC-610 J06)
        data = outs[name].encode("utf-8") if name.endswith(".md") else jbytes(outs[name])
        shas[name] = write_once(out_dir, name, data, state["written"])
    return {"outputs_sha256": {"RANKS.json": ranks_sha, **shas}, "verdict": paper["verdict"],
            "states": {b: bbs[b]["state"] for b in BACKBONES}, "events_at_ranks": state["events_at_ranks"],
            "coincidences": coin, "anchors": anchors, "mcheck": mchk, "written": [str(p) for p in state["written"]]}


def term_json(rd: dict, an: dict, names: list) -> dict:
    out = {}
    for t in GROUP_ORDER + PLAYERS:
        if t in rd["terms"]:
            x = dict(rd["terms"][t])
        else:
            d = an["phi"][t][1:]
            x = {"point": float(an["phi"][t][0]), "ci95": None, "far_side_draws": far_side(d), "p": p_two(d)}
        x["range60"] = ([an["order_dependence"][t]["min"], an["order_dependence"][t]["max"]] if t in PLAYERS else None)
        x["minus_sstar"] = float(an["phi_minus"][an["s_star"]][t][0])
        x["loo"] = {s: float(an["phi_minus"][s][t][0]) for s in names}
        out[t] = x
    return out


def assemble_outputs(state, census, census3, closure, ranks_sha, anchors, mchk, built, an, an_cs, dc10, coin,
                     bbs, paper, ci_fns) -> dict:
    envr = env_record()
    head = {"registration": REGISTRATION, "prereg_sha256": PREREG_SHA256, "tier": "POST HOC; no registered verdict "
            "changes", **envr}
    c1a = {**head, "anchor": anchors, "M_check": mchk,
           "backbone": {b: {"reproducible": b not in state["nr"], "nr": state["nr"].get(b),
                            "A7_dropped_keys": (anchors.get(b, {}).get("A7") or {}).get("dropped_keys", [])}
                        for b in BACKBONES},
           "A8": "not registered (no f1_pos_macro key was fixed at G0-REG; CC-608)", "census_P1": census,
           "census_P3": census3, "executed_closure": closure, "log_lines": state["log_lines"]}
    cells = {**head, "backbone": {}}
    attrib = {**head, "backbone": {}}
    for b in BACKBONES:
        if b not in an:
            cells["backbone"][b] = attrib["backbone"][b] = {"NR": state["nr"].get(b)}
            continue
        A, Acs, gr = an[b], an_cs[b], built[b]["grid"]
        ci_fn = ci_fns[b]
        names = gr["systems"]
        cells["backbone"][b] = {
            "systems": names, "B": int(gr["x"].shape[1] - 1),
            "cell": {k: {"slope": float(A["beta"][k][0]), "ci95": ci_fn(A["beta"][k][1:]), "n_plus": gr["n_plus"][k],
                         "per_system_F": {s: float(gr["F"][k][i, 0]) for i, s in enumerate(names)}}
                     for k in map(ckey, CELLS)},
            "one_ref": {"slope": float(A["beta_oneref"][0]), "ci95": ci_fn(A["beta_oneref"][1:])},
            "common_support": {"n": built[b]["common_support_n"],
                               "cell": {k: {"slope": float(Acs["beta"][k][0]), "ci95": ci_fn(Acs["beta"][k][1:]),
                                            "n_plus": built[b]["grid_cs"]["n_plus"][k]} for k in map(ckey, CELLS)}},
            "coincidence_checks": coin[b],
            "loo": {s: {"one_ref": {"slope": A["loo"][s]["one_ref"]}, "c0": {"slope": A["loo"][s]["c0"]},
                        "c1": {"slope": A["loo"][s]["c1"]},
                        "cell": {k: {"slope": float(A["beta_minus"][s][k][0])} for k in map(ckey, CELLS)}}
                    for s in names}}
        sp = A["ph_split"]
        attrib["backbone"][b] = {
            "phi": term_json(A["reading"], A, names),
            "Ph_split": {k: {"point": float(sp[k][0]), "ci95": ci_fn(sp[k][1:])} for k in ("V_first", "Ph_first", "u_V")}
            | {"n_orders": sp["n"]},
            "w": {s: float(A["w"][i][0]) for i, s in enumerate(names)},
            "phi_by_system": {s: {j: float(A["phi_sys"][s][j][0]) for j in PLAYERS} for s in names},
            "Delta": {"point": float(A["delta"][0]), "ci95": ci_fn(A["delta"][1:])},
            "Delta_minus_sstar": {"system": A["s_star"], "point": float(A["delta_minus"][A["s_star"]][0]),
                                  "ci95": ci_fn(A["delta_minus"][A["s_star"]][1:])},
            "Delta_loo": {s: float(A["delta_minus"][s][0]) for s in names},
            "reading": {"lev0": A["reading"]["lev0"], "mc_flag_applies": A["reading"]["mc_flag_applies"],
                        "branch": A["branch"], "A": A["A"], "branch_common_support": Acs["branch"],
                        "A_common_support": Acs["A"]},
            "Ph_last_share_pct": A["ph_last_share"], "order_dependence": A["order_dependence"],
            "interactions": A["interactions"], "D_C1_0": dc10[b],
            "slope_unit_note": "F1 points per unit of ln M"}
    res = {**head, "code_sha256": CODE_SHA256, "inputs_sha256": inputs_sha(), "ranks_sha256": ranks_sha,
           "backbone": {}, "verdict": paper["verdict"], "verdict_common_support": paper["verdict_common_support"],
           "sentences": paper["sentences"], "fill_checks": paper["fill_checks"],
           "completeness_allowed": paper["completeness_allowed"], "start_check": START}
    for b in BACKBONES:
        bb = bbs[b]
        rec = {"state": bb["state"], "A": bb["A"], "L": bb["L"], "reasons": paper["reasons"].get(b, []),
               "sstar_is_most_verbose": bb.get("s_star_is_most_verbose")}
        if b in an:
            A = an[b]
            rec.update(J1=A["J1"], J2=A["J2"], jackknife_t95=A["jackknife_t95"], s_star=A["s_star"],
                       tlev1=A["tlev1"], state_common_support=an_cs[b]["state"])
        else:
            rec["nr"] = bb.get("nr")
        res["backbone"][b] = rec
    dep = ["# A-GONOGO deposit texts (registration 2026-12-03_a_gonogo)", "",
           "Every fixed text of PREREG Section 7 and 18, filled from GONOGO_RESULT.json by rule. Which of them the paper "
           "places is decided by the writer under PREREG 7.6; the rest stay here.", ""]
    for k, x in paper["sentences"].items():
        if isinstance(x, list):
            dep += [f"## {k}", ""] + [f"- {y}" for y in x] + [""]
        elif isinstance(x, str):
            dep += [f"## {k}", "", x, ""]
    return {"C1_ANCHORS.json": c1a, "C1_CELLS.json": cells, "C1_ATTRIB.json": attrib, "GONOGO_RESULT.json": res,
            "README_DEPOSIT.md": "\n".join(dep)}


def inputs_sha() -> dict:
    out = {p: bracket.PINS[p] for p in bracket.PINS}
    out.update({p: (g1_pins.SIDECAR_SHA256 or {}).get(p) for p in SIDECARS})
    out.update({p: sha for p, (blob, sha) in TRACKED.items()})
    return dict(sorted(out.items()))


def not_run_record(reason: str, written: list) -> dict:
    for p in written:
        try:
            os.remove(p)
        except FileNotFoundError:
            pass
    bbs = {b: {"state": "NR", "nr": None} for b in BACKBONES}
    S = verdict_sentences(bbs, "NO VERDICT", None, reason)
    return {"registration": REGISTRATION, "prereg_sha256": PREREG_SHA256, "verdict": "NO VERDICT", "reason": reason,
            "verdict_line": S["VERDICT-LINE"], "removed_partial_outputs": [os.path.relpath(p, ROOT_S) for p in written],
            "created_utc": stamp(), **env_record()}


def main_run(args: dict) -> int:
    t0, c0 = time.monotonic(), time.process_time()
    written: list = []
    try:
        if PREREG_DISK_SHA256 != PREREG_SHA256:
            raise Stop("refused: PREREG.md differs from the registered sha256")
        if not (sys.flags.isolated and sys.flags.dont_write_bytecode):
            raise Stop("refused: run with python3 -I -B")
        if any(os.environ.get(k) != "2" for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")) \
                or os.nice(0) < 15 or os.environ.get("RESCAP_RAW_TONE") is not None:
            raise Stop("refused: CON (v) environment (thread variables 2, nice >= 15, RESCAP_RAW_TONE unset)")
        if not START["ok"]:
            raise Stop(f"refused: CON (iv) start check {START}")
        if g1_pins.SIDECAR_SHA256 is None or g1_pins.EXECUTED_CLOSURE is None:
            raise Stop("refused: g1_pins.py not filled (G1)")
        drift = closure_drift(CLOSURE_DISK_BLOB, g1_pins.EXECUTED_CLOSURE)
        if drift:
            raise Stop(f"refused: executed-closure files differ from their G1 blob ids (G-CENSUS): {drift}")
        if (ROOT / OUT_DIR / NOT_RUN).exists() or any((ROOT / OUT_DIR / n).exists() for n in OUTPUTS):
            raise Stop("refused: outputs or a NOT_RUN record exist (one pass; a rerun needs a new licence)")
        install_caps(float(args["--cpu-cap-s"]), float(args["--wall-cap-s"]))
        res = pipeline(False, None, written)
        res.update(licence=args["--licence"], wall_s=time.monotonic() - t0, cpu_s=time.process_time() - c0)
        print(json.dumps({"verdict": res["verdict"], "states": res["states"], "outputs_sha256": res["outputs_sha256"],
                          "wall_s": res["wall_s"], "cpu_s": res["cpu_s"]}), flush=True)
        return 0
    except (Exception, SystemExit) as e:  # noqa: BLE001  every stop leaves only NOT_RUN.json
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGXCPU, signal.SIG_IGN)
        rec = not_run_record(f"{type(e).__name__}: {e}", written)
        rec["licence"] = args.get("--licence")
        try:
            write_once(ROOT / OUT_DIR, NOT_RUN, jbytes(rec), [])
        except Stop as e2:  # a NOT_RUN record from an earlier invocation stays as it is
            print(f"NOT_RUN not written: {e2}", flush=True)
        print(rec["verdict_line"], flush=True)
        return 1


def main_selftest(args: dict) -> int:
    """T9 (with T4 order, T10-T13 parts): one synthetic pass with the hook in record mode."""
    if not (ROOT / "SYNTHETIC_TREE").exists():
        raise SystemExit("refused: selftest runs only in a synthetic tree (SYNTHETIC_TREE marker)")
    activate("P1", record=True)
    t0, c0 = time.monotonic(), time.process_time()
    written: list = []
    res, err = None, None
    try:
        res = pipeline(True, args.get("--simulate"), written)
    except (Exception, SystemExit) as e:  # noqa: BLE001
        err = f"{type(e).__name__}: {e}"
    wall, cpu = time.monotonic() - t0, time.process_time() - c0
    set_phase(None)
    if err:
        rec_nr = not_run_record(err, written)
        write_once(ROOT / OUT_DIR, NOT_RUN, jbytes(rec_nr), [])
    events = _H["events"]
    ranks_i = next((i for i, e in enumerate(events) if e["path"].endswith(f"{OUT_DIR}/RANKS.json")
                    and e["mode"] and "w" in str(e["mode"])), None)
    first_ref = next((i for i, e in enumerate(events) if any(e["path"].endswith(p) for p in (TEST_DATA, LABELS, DESC,
                                                                                              VMAP))), None)
    closure = {}
    for rel in closure_now():
        data = (ROOT / rel).read_bytes()
        closure[rel] = {"sha256": hashlib.sha256(data).hexdigest(), "blob": blob_id(data)}
    record = {"schema": "vsps.a_gonogo.selftest_t9.v1", "registration": REGISTRATION, "code_sha256": CODE_SHA256,
              **env_record(), "sys_path": sys.path, "wall_s": wall, "cpu_s": cpu, "error": err,
              "result": None if res is None else {k: res[k] for k in ("verdict", "states", "outputs_sha256",
                                                                      "coincidences", "mcheck")},
              "anchors": None if res is None else res["anchors"],
              "ranks_written_event": ranks_i, "first_reference_open_event": first_ref,
              "ranks_before_references": ranks_i is not None and (first_ref is None or ranks_i < first_ref),
              "executed_closure": closure, "open_events": events,
              "violations": [e for e in events if e["refusal"]]}
    Path(args["--record"]).write_text(json.dumps(record, indent=1, default=str) + "\n", encoding="utf-8")
    print(json.dumps({"record": args["--record"], "violations": len(record["violations"]), "error": err,
                      "verdict": record["result"] and record["result"]["verdict"]}), flush=True)
    return 0


def parse_args(argv: list) -> dict:
    out, i = {}, 0
    while i < len(argv):
        if argv[i].startswith("--") and i + 1 < len(argv):
            out[argv[i]] = argv[i + 1]
            i += 2
        else:
            raise SystemExit(f"bad argument {argv[i]!r}")
    return out


if __name__ == "__main__":
    if MODE == "run":
        a = parse_args(sys.argv[2:])
        if set(a) != {"--licence", "--cpu-cap-s", "--wall-cap-s"}:
            raise SystemExit("usage: gonogo.py run --licence LIC --cpu-cap-s N --wall-cap-s N")
        sys.exit(main_run(a))
    if MODE == "selftest":
        a = parse_args(sys.argv[2:])
        if "--record" not in a or set(a) - {"--record", "--simulate"}:
            raise SystemExit("usage: gonogo.py selftest --record OUT.json [--simulate cap|error]")
        sys.exit(main_selftest(a))
    raise SystemExit(__doc__)
