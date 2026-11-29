"""Keep-or-drop answers for the optional modules and the investigator's E7-15 answer (ERRATUM_O31_7 E7-17 CD-9;
CODE_NEEDS_E7 C56; ERRATUM_O31_5 E-C, ERRATUM_O31_6 E6-5, ERRATUM_O31_7 E7-14 and E7-15).

A record counts only in the registered form
  {"decisions": {"M1": "keep"|"drop", ..., "M9": "keep"|"drop", "E7-15": "yes"|"no"},   (a key may be absent)
   "recorded_utc": "YYYY-MM-DDTHH:MM:SSZ" (from date -u), "given_by": {key: {"by": "investigator"|"agent", "ref": str}}}
and only if recorded_utc is earlier than the t0 of G3's launch.json (the time of the first G3 output for this check).
An answer counts only with its own given_by entry; "given_by" is this code's key for CD-9's "who gave it" (OPEN.txt).
Where two counting records differ on a key, the later recorded_utc counts. For E7-15 only an answer given by the
investigator counts; E7-15 without his counting "yes" is void. A module with no counting answer takes its default:
M3, M4, M5, M7, M8 and M9 kept; M1, M2 and M6 dropped.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

DEFAULTS = {"M1": "drop", "M2": "drop", "M3": "keep", "M4": "keep", "M5": "keep", "M6": "drop", "M7": "keep",
            "M8": "keep", "M9": "keep"}
E715 = "E7-15"
VALUES = {**{m: ("keep", "drop") for m in DEFAULTS}, E715: ("yes", "no")}
STAMP = "%Y-%m-%dT%H:%M:%SZ"


def g3_t0(launch_json: Path) -> float:
    rec = json.loads(Path(launch_json).read_text())
    if rec.get("job") != "G3":
        raise SystemExit("REFUSED not G3's launch.json")
    return float(rec["t0"])


def _when(rec: dict):
    try:
        return datetime.strptime(rec["recorded_utc"], STAMP).replace(tzinfo=timezone.utc).timestamp()
    except (KeyError, TypeError, ValueError):
        return None


def answers(records: list[dict], t0: float) -> dict:
    """{key: (value, recorded_utc, by)} from the records that count, the later record winning on a key."""
    got: dict = {}
    for rec in records:
        when = _when(rec)
        dec, who = rec.get("decisions"), rec.get("given_by")
        if when is None or when >= t0 or not isinstance(dec, dict) or not isinstance(who, dict):
            continue
        for k, v in dec.items():
            w = who.get(k)
            if k not in VALUES or v not in VALUES[k] or not isinstance(w, dict) \
                    or w.get("by") not in ("investigator", "agent") or not w.get("ref"):
                continue
            if k == E715 and w["by"] != "investigator":
                continue
            if k not in got or when > got[k][1]:
                got[k] = (v, when, w["by"])
    return got


def decisions(records: list[dict], t0: float) -> dict:
    """{M1..M9: {decision, cause}, "E7-15": {decision: "yes" | "void", cause}}."""
    got = answers(records, t0)
    out = {}
    for m, d in DEFAULTS.items():
        out[m] = {"decision": got[m][0], "cause": "record"} if m in got else {"decision": d, "cause": "default"}
    yes = got.get(E715, (None,))[0] == "yes"
    out[E715] = {"decision": "yes" if yes else "void",
                 "cause": "the investigator's record" if yes else "no counting yes of the investigator"}
    return out


def require_kept(module: str, records: list[dict], launch_json: Path) -> dict:
    """A module launcher's gate: refuses unless the module is kept."""
    if module not in DEFAULTS:
        raise SystemExit(f"REFUSED unknown module {module!r}")
    d = decisions(records, g3_t0(launch_json))[module]
    if d["decision"] != "keep":
        raise SystemExit(f"REFUSED {module} is dropped ({d['cause']}): its rows are not run")
    return d
