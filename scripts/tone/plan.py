"""Tone pilot planning and decision logic (no model): C14 decision rules of section 6, C15 run manifest, C16 J0
determinism comparator, speed projection and drop order, C18 slice-order batching and seeded draws.

Integer comparisons throughout: margin 100 * net >= n, CI lower bound > 0, 200 * broken <= right0; erasers
5 * net_eraser >= 4 * net_V1; K3 1000 * net < 3 * n; K4 200 * F0 > n."""
from __future__ import annotations

import json
import re
from pathlib import Path

from .core import meets_margin as margin

Q7, Q3, I8, G4 = "qwen25vl_7b", "qwen3vl_8b", "internvl3_8b", "gemma3_4b"
QWEN_BACKBONES = (Q7, Q3)
# section 7, verbatim: planned GPU-h and caps per job; night cap 12.0 GPU-h
PLAN_H = {"J0": 0.67, "J1": 1.40, "J2": 1.40, "J3": 0.12, "J4": 1.93, "J4p_" + Q7: 0.65, "J4p_" + I8: 1.28,
          "J5": 1.91, "J6": 1.96, "J7": 2.75, "J8": 1.05, "J9": 1.40, "J7p": 6.11}
CAP_H = {"J0": 1.0, "J1": 2.1, "J2": 2.1, "J3": 0.3, "J4": 2.9, "J4p_" + Q7: 1.0, "J4p_" + I8: 1.9, "J5": 2.9,
         "J6": 2.9, "J7": 4.1, "J8": 1.6, "J9": 2.1, "J7p": 9.2}
LOADS_H = {1: 0.30, 2: 0.20}
NIGHT_CAP_H = 12.0
NIGHT1 = ("J0", "J1", "J2", "J3", "J4", "J4p_" + Q7, "J4p_" + I8, "RD1", "J5", "J6")
NIGHT2 = ("J7", "J7p", "J8", "J9")
DET_N = 600  # J0: first 600 items in dev order, L1-a's slices
F0_BATCH = {Q7: 4, Q3: 4, I8: 2}
JOB_BATCH = {"J1": 8, "J2": 1, "J3": 1, "J5": 1, "J6": 1, "J8": 1, "J9": 1, "J7p": 1}  # J4, J4', J7 at F0_BATCH
SLOT = re.compile(r"^<slot")
LOG_ID = re.compile(r"(OPS|CC|PI)-\d{4}[A-Za-z0-9-]*")


# ------------------------------------------------------------------------------------------------ C18
def slices(ids: list, b: int) -> list[list]:
    """L1-a's fixed slices of the decode order (decode_hf_vlm.slices on the same list)."""
    return [ids[k:k + b] for k in range(0, len(ids), b)]


def draw(n: int, k: int, seed: int, method: str) -> list[int]:
    """Seeded draw of k of n indices, sorted. method is the manifest's registered call (slot)."""
    import numpy as np

    if method != "default_rng(seed).choice(n, k, replace=False), sorted":
        raise SystemExit(f"draw method {method!r} not registered")
    return sorted(int(x) for x in np.random.default_rng(seed).choice(n, k, replace=False))


def r00_slices(ids: list, batch: int, k: int, seed: int, method: str) -> list[list]:
    """R00: k of L1-a's FULL batch-4 slices (the short last slice is never drawn)."""
    full = [s for s in slices(ids, batch) if len(s) == batch]
    return [full[i] for i in draw(len(full), k, seed, method)]


# ------------------------------------------------------------------------------------------------ C16
def determinism(stored: dict, redecoded: dict, ids: list) -> dict:
    """Byte-equal answers on the J0 items; pass iff 0 differ."""
    if set(ids) - set(redecoded):
        raise SystemExit("J0 determinism: re-decoded items missing")
    diff = [q for q in ids if stored[q] != redecoded[q]]
    return {"n": len(ids), "differ": len(diff), "pass": not diff}


def night1_jobs(det: dict, third: str) -> list[str]:
    """Night 1 job list: J4' only on a backbone whose J0 check failed; J1 only if G4 is the third backbone."""
    jobs = ["J0", "J4p_" + I8] + (["J1"] if third == G4 else []) + ["J2", "J3", "J4"]  # I8's F0' always (CC-551)
    jobs += ["J4p_" + Q7] if not det[Q7]["pass"] else []
    return jobs + ["RD1", "J5", "J6"]


def project(speeds: dict, counts: dict, j0_h: float, jobs: list[str]) -> dict:
    """GPU-h per job = items x measured s/item (J0 = its own clock); plus night 1's model loads. A job whose smoke
    failed has no speed (None) and does not run, so it projects 0 h."""
    h = {j: (j0_h if j == "J0" else counts[j] * (speeds[j] or 0) / 3600) for j in jobs if j != "RD1"}
    return {"jobs": h, "total": sum(h.values()) + LOADS_H[1]}


def j3_cap_h(p: dict) -> float:
    """CC-548 R4 (deviation D-548a): J3's cap from J0's measured B-OCR speed, as section 7 does for every job with a
    stated speed (cap = 1.5 x plan; J3's row states none): 1.5 x J3's projected hours in the frozen projection p,
    never below the registered 0.3 h, never above what p leaves of the 12.0 h night after the other night-1 jobs."""
    h3 = p["jobs"].get("J3", 0.0)
    return max(CAP_H["J3"], min(1.5 * h3, NIGHT_CAP_H - (p["total"] - h3)))


def drop_order(speeds: dict, counts: dict, j0_h: float, jobs: list[str], j6_half: int, j5_third: int) -> dict:
    """Section 7: if night 1 projects above 12.0 h, J6 is cut to its seeded half first; then J5's third backbone
    moves to night 2. counts are item counts; j6_half / j5_third are the items left after each cut."""
    c = dict(counts)
    steps = []
    p = project(speeds, c, j0_h, jobs)
    if p["total"] > NIGHT_CAP_H:
        c["J6"] = j6_half
        steps.append("J6 -> seeded half")
        p = project(speeds, c, j0_h, jobs)
    if p["total"] > NIGHT_CAP_H:
        c["J5"] -= j5_third
        steps.append("J5 third backbone -> night 2")
        p = project(speeds, c, j0_h, jobs)
    return {"steps": steps, "counts": c, "projection": p, "over_cap": p["total"] > NIGHT_CAP_H}


# ------------------------------------------------------------------------------------------------ C15
def slots(o, path="") -> list[str]:
    """Every unfilled '<slot ...>' value under o (dotted paths)."""
    if isinstance(o, dict):
        return [s for k, v in o.items() for s in slots(v, f"{path}.{k}" if path else k)]
    if isinstance(o, list):
        return [s for i, v in enumerate(o) for s in slots(v, f"{path}[{i}]")]
    return [path] if isinstance(o, str) and SLOT.match(o) else []


SECTIONS = {"always": ("machine", "registries", "snapshots", "image_ops", "loc", "spanlock_distinct", "ledger_dev"),
            "bocr-smoke": ("bocr_smoke",),
            "J1": ("g4",), "J3": ("bocr",), "J5": ("bocr",), "J6": ("draws",), "J7": ("pv", "draws"),
            "J7p": ("pv", "draws"), "J8": (), "J9": ("mp",), "decide": ("pv", "ledger_train", "train_answers")}


def g4_cleared(m: dict) -> bool:
    """G4 is the third backbone only if GATES G3_gemma holds a LOG id and its four null hashes are filled."""
    g = m.get("g4") or {}
    return bool(LOG_ID.fullmatch(str(g.get("G3_gemma") or ""))) and \
        all(re.fullmatch(r"[0-9a-f]{64}", str(v or "")) for v in (g.get("hashes") or {"x": None}).values())


def third_backbone(m: dict) -> str:
    return G4 if g4_cleared(m) else Q3


def check_manifest(m: dict, jobs: list[str]) -> None:
    """Refuse while any slot of a section that these jobs need is unfilled."""
    need = set(SECTIONS["always"]) | {s for j in jobs for s in SECTIONS.get(j.split("_")[0], ())}
    if G4 in jobs or "J1" in jobs:
        need.add("g4")
    if "J9" in jobs and not m.get("vintext_cleared"):
        raise SystemExit("J9 refused: VinText is not cleared (ledger L-542a/b and its terms)")
    missing = [s for k in sorted(need) for s in (slots(m.get(k), k) if k in m else [k])]
    if missing:
        raise SystemExit(f"run manifest: {len(missing)} slot(s) unfilled, e.g. {missing[:6]}")


def stopped_status(out: Path, job: str) -> str | None:
    """The job's record status (DONE, CAP_STOP, OOM_STOP, SMOKE_FAIL, LOC_FAIL, FAULT) or None."""
    p = Path(out) / "records" / f"{job}.json"
    return json.loads(p.read_text())["status"] if p.exists() else None


def load_manifest(path: Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


LOCK_FREE = ("mp", "vintext_cleared")  # MARK-PROBE's keys: night 2 may fill them before J9 (CC-546)


def lock_manifest(out: Path, m: dict) -> None:
    """One run manifest per run: frozen at the first night, job or read of this output folder; every later one
    refuses a change outside LOCK_FREE."""
    body = {k: v for k, v in m.items() if k not in LOCK_FREE}
    f = Path(out) / "manifest_lock.json"
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(body, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    elif json.loads(f.read_text(encoding="utf-8")) != body:
        raise SystemExit("run manifest changed outside mp / vintext_cleared since this run started: refused")


# ------------------------------------------------------------------------------------------------ C14
NA = "NOT_ASSESSABLE"


def _net_ok(s) -> bool:
    return isinstance(s, dict) and "net" in s


def tonefix(inp: dict) -> dict:
    """Section 6.3, TONE-FIX. inp keys: kill_f (KILL_F | NO_KILL | NEEDS_PI), backbones [Q7, I8, third], floor
    {b: bool | None}, v1 {b: stats | NA}, h1 {"h1", "h1_lock", "v1_on_h1"}: stats | NA, pfreq {b: stats} | NA,
    bocr_diff {b: (lo, hi)} | NA, v4 stats | NA."""
    why = []
    if inp["kill_f"] == "KILL_F":
        return {"outcome": "KILL-F", "why": ["(d1') fires on 2 of 2 evaluable backbones"]}
    part = [b for b in inp["backbones"] if inp["floor"].get(b) is not False]
    na = [b for b in part if not _net_ok(inp["v1"].get(b)) or inp["floor"].get(b) is None]
    meet = [b for b in part if b not in na and margin(inp["v1"][b])]
    if len(meet) + len(na) < 2:
        return {"outcome": "KILL-1", "why": [f"V1 meets the margin on {meet}; not assessable {na}"]}
    h1 = inp["h1"]
    h1_na = h1 == NA or not all(_net_ok(h1.get(k)) for k in ("h1", "h1_lock", "v1_on_h1"))
    pf_na = inp["pfreq"] == NA or not all(_net_ok(inp["pfreq"].get(b)) for b in meet)
    if len(meet) >= 2:
        if not h1_na and 5 * max(h1["h1"]["net"], h1["h1_lock"]["net"]) >= 4 * h1["v1_on_h1"]["net"]:
            return {"outcome": "KILL-2", "why": ["H1 eraser: max(H1, H1-lock) >= 0.8 x V1 on H1's items"]}
        if not pf_na and sum(5 * inp["pfreq"][b]["net"] >= 4 * inp["v1"][b]["net"] for b in meet) >= 2:
            return {"outcome": "KILL-2", "why": ["P-FREQ eraser on 2 of the backbones where V1 met the margin"]}
    if len(meet) < 2:
        why.append(f"V1 meets the margin on {meet} only; not assessable {na}")
    if h1_na:
        why.append("H1 eraser not assessable")
    if pf_na:
        why.append("P-FREQ not computable or not assessable")
    assessed = [b for b in part if b not in na]
    if inp["bocr_diff"] == NA or any(b not in inp["bocr_diff"] for b in assessed):
        why.append("B-OCR not assessable")
    if inp["kill_f"] != "NO_KILL":
        why.append("KILL-F not evaluable on 2 backbones (never GO)")
    v4 = inp.get("v4")
    v4_enters = _net_ok(v4) and margin(v4)
    if why:
        return {"outcome": "NEEDS-PI", "why": why, "v4_enters": v4_enters}
    if sum(inp["bocr_diff"][b][0] <= 0 for b in assessed) >= 2:
        return {"outcome": "PIVOT-OCR (NEEDS-PI)", "why": ["CI of dV1 - dB-OCR includes or lies below 0 on >= 2"],
                "v4_enters": v4_enters}
    qwen_b = [b for b in meet if b in QWEN_BACKBONES and 100 * inp["v1"][b]["net"] >= inp["v1"][b]["n"]]
    return {"outcome": "GO, mechanism not identified" if qwen_b else "GO",
            "why": [f"V1 meets the margin on {meet}; no eraser fires; KILL-F does not fire"]
            + ([f"V1 >= +1.0 on Qwen backbone(s) {qwen_b}: principle B, end-task gain only"] if qwen_b else []),
            "v4_enters": v4_enters}


def phasevote(inp: dict) -> dict:
    """Section 6.3, PHASE-VOTE (Q7). inp: kill_f, run (bool), f0 {"n", "count"} | NA, f7, f28 (counts on eligible
    questions away from the border), f_ratio_hi, df4 {"lt1": (flips, n), "ge2": (flips, n)} | NA, vlock stats | NA."""
    if inp["kill_f"] == "KILL_F":
        return {"outcome": "KILL-F", "why": ["PV stopped by KILL-F"]}
    if not inp.get("run") or NA in (inp["f0"], inp["vlock"]) or inp.get("f7") is None:
        return {"outcome": "HOLD", "why": ["PV not assessable (not run, cap or out-of-memory stop)"]}
    if 200 * inp["f0"]["count"] > inp["f0"]["n"]:
        return {"outcome": "KILL", "why": ["K4: the R00 floor > 0.5% (the night counts as spent)"]}
    if 5 * inp["f28"] >= 4 * inp["f7"]:
        return {"outcome": "KILL", "why": ["K1: phase effect not detected over all items (F28 >= 0.8 x F7)"]}
    v = inp["vlock"]
    if 1000 * v["net"] < 3 * v["n"] or 200 * v["broken"] > v["right0"]:
        return {"outcome": "KILL", "why": ["K3: V-lock dEM < +0.3 or broken > 0.5%"]}
    d = inp["df4"]
    dok = (d != NA and d["lt1"][1] and d["ge2"][1] and d["lt1"][0] > 0
           and d["lt1"][0] * d["ge2"][1] >= 3 * d["ge2"][0] * d["lt1"][1])
    rok = 2 * inp["f28"] <= inp["f7"] and inp["f_ratio_hi"] < 0.8
    if dok and rok and margin(v) and inp["kill_f"] != "NO_KILL":
        return {"outcome": "HOLD", "why": ["GO conditions met, but KILL-F was not evaluable on 2 backbones (6.2: never GO)"]}
    if dok and rok and margin(v):
        return {"outcome": "GO (indicative, one backbone)",
                "why": ["DF4(u<1) >= 3 x DF4(u>=2); F28 <= 0.5 x F7, ratio CI hi < 0.8; V-lock meets the margin",
                        "F28 <= 0.5 x F7 is the only phase-specificity condition (no generic-ensemble eraser)"]}
    return {"outcome": "HOLD", "why": ["neither KILL nor GO"]}


def markprobe(inp: dict) -> dict:
    """Section 6.3, MARK-PROBE (Q7). inp: run, m1 (core.m1_read), m2 bool, r_a float | None, mp stats | NA."""
    if not inp.get("run"):
        return {"outcome": "NOT RUN", "why": ["J9 not run (vintext_cleared false in the run manifest, or the J9 body "
                                              "and its MARK-PROBE reads not yet written and read by a judge)"]}
    m1, ra, mp = inp["m1"], inp["r_a"], inp["mp"]
    if m1.get("K1"):
        return {"outcome": "KILL", "why": ["K1: a_probe - a_LM < +2 in every band with >= 300 instances"]}
    if ra is not None and ra < 1.3:
        return {"outcome": "KILL", "why": ["K2: R_A < 1.3 overall"]}
    if _net_ok(mp) and (1000 * mp["net"] < 3 * mp["n"] or 200 * mp["broken"] > mp["right0"]):
        return {"outcome": "KILL", "why": ["K3: dEM(MP) < +0.3 or broken > 0.5%"]}
    if m1.get("holds") and inp["m2"] and ra is not None and ra >= 1.3 and _net_ok(mp) and margin(mp):
        return {"outcome": "GO (indicative, one backbone)", "why": ["M-1, M-2, R_A >= 1.3, margin on Q7"]}
    return {"outcome": "HOLD", "why": ["neither KILL nor GO, or a read not assessable"]}
