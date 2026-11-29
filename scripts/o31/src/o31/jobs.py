"""Clocks and gates of the jobs that ERRATUM_O31_5 G-5 and ERRATUM_O31_7 E7-14 add after the G3 read (tier 1).

Every added job has its own launch.json and cap = ceil(1.3 x planned GPU-hours), wall time from that t0 (ERRATUM_O31_2
E7); K4 stops that job alone (STOP.json, exit 4, no resume without a ruling). Every added GPU job runs after the G3
read and only if K1 has not fired (G-5): the gate reads g3score.py's k1.json, whose sha the operator passes from the
G3-read record, and refuses unless it says NOT FIRED. A module job also needs modules.require_kept (CD-9).
Caps are the cap_h column of COMPUTE_ADDENDUM.tsv (E-B items), COMPUTE_ADDENDUM_E7.tsv (M7-M9) and the M3/M5 rows.
"""
from __future__ import annotations

import hashlib
import json
import os
import threading
import time
from pathlib import Path

from . import probe

#: job -> (cap_h, module or None); tier-1 jobs only (the tier-2 rows run in the T2 period, after the freeze commit)
JOBS = {
    "S0-two-t1": (1.0, None),          # E-B1 (c)
    "EB3-sft": (12.0, None),           # E-B3: SFT of the OP_25 and OP_75 students
    "EB3-t1-decodes": (2.0, None),     # E-B3: their tier-1 decodes
    "C-VCD-t1": (2.0, None),           # E-B4
    "C-DeCo-t1": (2.0, None),
    "C-SEN-vi-t1": (1.0, None),
    "EN-t1": (1.0, None),              # E-B4 English tier 1 on UIT-ViIC 231: C-SEN, S0, S2
    "EB5": (3.0, None),                # verifier rules on P-a and P-b
    "A8": (7.0, None),                 # E-B6: SFT + tier-1 decodes
    "M3": (2.0, "M3"),
    "M5-pool": (5.0, "M5"), "M5-clip": (1.0, "M5"), "M5-train": (4.0, "M5"), "M5-t1": (1.0, "M5"),
    "M7": (2.0, "M7"),  # ERRATUM_O31_8 E8-4 (was 1 h)
    "M8": (2.0, "M8"), "M9": (2.0, "M9"),
}


def sha(p) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def utc(t: float) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))


def write_once(path: Path, rec: dict) -> None:
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o444)
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(rec) + "\n")


def require_k1_not_fired(k1_json: Path, k1_sha: str, arm: str | None = None) -> dict:
    """G-5: the G3 read exists and K1 has not fired. With an arm, also PREREG §9 K3 ("that arm stops"): an arm that
    k1.json's K3_stopped lists is not decoded again (ruling CC-543)."""
    if sha(k1_json) != k1_sha:
        raise SystemExit("REFUSED k1.json differs from the sha of the G3-read record")
    rec = json.loads(Path(k1_json).read_text(encoding="utf-8"))
    if rec.get("rule") != "K1" or rec.get("fired") is not False:
        raise SystemExit(f"REFUSED K1 is {rec.get('status')!r}: no added GPU job runs (G-5)")
    if arm is not None and (not isinstance(rec.get("K3_stopped"), list) or arm in rec["K3_stopped"]):
        raise SystemExit(f"REFUSED K3 stopped {arm}, or k1.json has no K3 list (PREREG §9 K3: that arm stops)")
    return rec


def clock(root: Path, job: str) -> float:
    """Write root/launch.json once ({t0, job, cap_h}); later calls read it and refuse another job's clock."""
    if job not in JOBS:
        raise SystemExit(f"REFUSED unknown job {job!r}")
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    lf = root / "launch.json"
    if not lf.exists():
        t0 = time.time()
        try:
            write_once(lf, {"t0": t0, "t0_utc": utc(t0), "job": job, "cap_h": JOBS[job][0]})
        except FileExistsError:
            pass
    rec = json.loads(lf.read_text())
    if rec.get("job") != job or rec.get("cap_h") != JOBS[job][0]:
        raise SystemExit(f"REFUSED {lf} is not the clock of {job}")
    return rec["t0"]


def guarded(root: Path, job: str, step: str, fn):
    """Run one step of a job under its cap: STOP.json and exit 4 at the cap, before or during the step."""
    root = Path(root)
    probe._stopped(root)
    t0 = clock(root, job)
    cap = JOBS[job][0]
    left = t0 + cap * 3600 - time.time()
    if left <= 0:
        return probe.halt(root, 4, f"CAP_STOP before {step}: {job} cap {cap} h from launch.json t0")

    def hit():
        probe.halt(root, 4, f"CAP_STOP during {step}: {job} cap {cap} h from launch.json t0")
        os._exit(4)
    timer = threading.Timer(left, hit)
    timer.daemon = True
    timer.start()
    try:
        return fn()
    finally:
        timer.cancel()


def end(root: Path, job: str) -> dict:
    t0, t1 = clock(root, job), time.time()
    rec = {"job": job, "end": t1, "end_utc": utc(t1), "t0": t0, "wall_h": (t1 - t0) / 3600,
           "stopped": (Path(root) / probe.STOP).exists()}
    write_once(Path(root) / "end.json", rec)
    return rec
