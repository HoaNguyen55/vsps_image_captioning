"""The G3 read (prereg §5, §6, §7 tier 1, §9 K1; ERRATUM_O31_5 G-2): the tier-1 object rows of S0, S1, S2 (OP*) and
A-1 (OP_mid) on KTVIC test 558 and UIT-ViIC test 231 from the seed-42 G3 decodes, the registered dev statistics on
the shared index matrix, and the stop rule K1. CPU; captions stay where the decodes are; outputs are numbers.

Gold (prereg §3.3; G-2: K1 and the registered rows keep the registered gold):
- UIT-ViIC: COCO-80 classes with an instance (data/uitviic/instance_gold.json, the repo file at 071c8dc, crowd
  included) union the classes the frozen matcher (extract.mentions) finds in the image's Vietnamese references.
  Mentions: extract.mentions on the caption (matcher v2).
- KTVIC: the 113-noun lexicon (rescap.chair.objects_in) on the five references, as their plain union (object_prf's R
  and P, K0's funnel): ERRATUM_O31_KG KG-1 (ruling CC-538). The CHAIR-vi hypernym form ("chair_vi") stays coded for
  tests only.
Counts per caption (§5): distinct classes; R = 100 sum TP / sum |G|; h = sum FP / N (metrics.aggregate, unchanged).
K1 (§9): fires iff rho < 0.30 on both sets, or D's point estimate > 0 on both sets (seed 42). Where R_S0 - R_S1 <= 0
on a set (or a ratio is undefined), the rho clause counts as met on that set and the set is recorded
(ERRATUM_O31_KG KG-2, ruling CC-538). H3.d on KTVIC is development only, no rule (CC-538 N1).
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

from . import REUSED, decode, extract, metrics, repo, vcoco

SETS = {"ktvic": ("data/lb/sets/ktvic_test.tsv", 558), "uit": ("data/lb/sets/uitviic_test.tsv", 231)}
SYSTEMS = ("S0", "S1", "S2", "A-1")  # G3's decodes; S2 = the OP* student, A-1 = the OP_mid student
K1_SYSTEMS = SYSTEMS[:3]  # the rows K1 reads; A-1 runs last and is NOT RUN after a K4 stop of G3 (ERRATUM_O31_8 E8-3)
UIT_GOLD = ("data/uitviic/instance_gold.json", "278d15b97e3eeb9496a0282bb91deb365117becf24d174fbb1e0507203b12ea4")
KTVIC_READINGS = ("plain", "chair_vi")
KTVIC_GOLD = "plain"  # ERRATUM_O31_KG KG-1 (ruling CC-538)
K1_RHO, K1_D = 0.30, 0.0


def sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def items_of(set_name: str, path: Path) -> list:
    rel, n = SETS[set_name]
    if sha(path) != REUSED[rel]:
        raise SystemExit(f"REFUSED the {set_name} list is not the pinned {rel}")
    items = decode.read_items(Path(path))
    if len(items) != n:
        raise SystemExit(f"REFUSED the {set_name} list has {len(items)} rows, not {n}")
    return items


def read_preds(paths: dict[str, Path], items: list) -> dict[str, dict]:
    """{system: {image id: caption}} in list order; each preds.json equals its .sha256 sidecar (vcoco.read_decode)."""
    if set(paths) not in (set(SYSTEMS), set(K1_SYSTEMS)):
        raise SystemExit(f"REFUSED the G3 read needs the decodes of {', '.join(SYSTEMS)} (A-1 only after a K4 stop)")
    run = [s for s in SYSTEMS if s in paths]
    got = {s: vcoco.read_decode(Path(paths[s]), items) for s in run}
    return {s: {i: got[s][i] for i, _f, _h in items} for s in run}


def references(path: Path, ids: list[str]) -> dict[str, list[str]]:
    """{image id: [reference captions]} from a COCO-form file (evaluate.references form); every id needs one."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    refs: dict[str, list[str]] = {}
    for ann in data.get("annotations", []):
        if ann.get("caption"):
            refs.setdefault(str(ann["image_id"]), []).append(ann["caption"])
    missing = [i for i in ids if not refs.get(i)]
    if missing:
        raise SystemExit(f"REFUSED {len(missing)} images of the list have no reference caption")
    return {i: refs[i] for i in ids}


def uit_instances(path: Path) -> dict[str, set]:
    if sha(path) != UIT_GOLD[1]:
        raise SystemExit(f"REFUSED the UIT-ViIC instance gold is not {UIT_GOLD[0]} at 071c8dc")
    return {k: set(v["coco"]) for k, v in json.loads(Path(path).read_text(encoding="utf-8")).items()}


# ------------------------------------------------------------------ mention and gold sets
def ktvic_mentions(caption: str, reading: str) -> list[str]:
    repo()
    from rescap.chair import canonical, objects_in

    found = list(dict.fromkeys(objects_in(caption)))
    return list(dict.fromkeys(canonical(n) or n for n in found)) if reading == "chair_vi" else found


def ktvic_gold(refs: list[str], reading: str) -> set:
    repo()
    from rescap.chair import _gold_objects, objects_in

    return set(_gold_objects(refs)) if reading == "chair_vi" else set().union(*[set(objects_in(r)) for r in refs])


def uit_gold(refs: list[str], instances: set) -> set:
    return set(instances).union(*[{m["cls"] for m in extract.mentions(r)} for r in refs])


# ------------------------------------------------------------------ per-image columns
UIT_GOLD_FORMS = ("union", "instances")  # union: §3.3, registered rows and K1; instances: G-2 added rows, E-B7 PR-1


def columns(set_name: str, preds: dict[str, dict], refs: dict[str, list[str]], instances: dict | None = None,
            reading: str | None = None, gold_form: str = "union") -> dict:
    """Per-image counts of every system (m, tp, fp, g in system order) and H3's CMP columns (S2 vs S1).
    UIT-ViIC gold_form "union" is the registered gold; "instances" (COCO-80 instances only) is G-2's form for the
    added rows, labelled so wherever it is used."""
    if set_name == "ktvic":
        if reading not in KTVIC_READINGS:
            raise SystemExit(f"REFUSED the KTVIC gold reading {reading!r} is not one of KTVIC_READINGS "
                             "(ERRATUM_O31_KG KG-1)")
        men = lambda c: ktvic_mentions(c, reading)  # noqa: E731
        gold = {i: ktvic_gold(r, reading) for i, r in refs.items()}
    else:
        if instances is None:
            raise SystemExit("REFUSED UIT-ViIC needs its instance gold")
        if gold_form not in UIT_GOLD_FORMS:
            raise SystemExit(f"REFUSED UIT-ViIC gold form {gold_form!r}")
        men = extract.ordered_classes
        gold = {i: uit_gold(r, instances.get(i, set())) if gold_form == "union" else set(instances.get(i, set()))
                for i, r in refs.items()}
    ids = list(refs)
    if set(preds) not in (set(SYSTEMS), set(K1_SYSTEMS)) or any(list(p) != ids for p in preds.values()):
        raise SystemExit("REFUSED every system needs one decode of exactly the list's images, in list order")
    run = [s for s in SYSTEMS if s in preds]
    order = {s: {i: men(preds[s][i]) for i in ids} for s in run}
    cols: dict = {"ids": ids, "gold_form": gold_form if set_name == "uit" else reading}
    for s in run:
        c = [metrics.counts(set(order[s][i]), gold[i]) for i in ids]
        for k in ("m", "tp", "fp", "g"):
            cols[f"{k}_{s}"] = [x[k] for x in c]
    cm = [metrics.cmp_counts(order["S2"][i], order["S1"][i], gold[i]) for i in ids]
    cols["cmp_x"], cols["cmp_y"], cols["cmp_k"] = ([x[j] for x in cm] for j in range(3))
    return cols


def rows(cols: dict) -> dict:
    """Per system: n, R, h, P, F1, CHAIR_i, CHAIR_s and mean mentioned classes per caption (§5)."""
    out = {}
    for s in (s for s in SYSTEMS if f"m_{s}" in cols):
        r = [{k: cols[f"{k}_{s}"][j] for k in ("m", "tp", "fp", "g")} for j in range(len(cols["ids"]))]
        out[s] = {**metrics.aggregate(r), "objects_per_caption": sum(x["m"] for x in r) / len(r)}
    return out


def stats(cols: dict, b: int = metrics.B_MAIN, seed: int = metrics.SEED_MAIN) -> dict:
    """The registered dev statistics on this set's shared index matrix (B 10,000, seed 20261127): dR21, gap01, rho, D
    and H3's CMP difference, each with its point, percentile CI and undefined-replicate count."""
    keep = [f"{k}_{s}" for s in ("S0", "S1", "S2") for k in ("tp", "g", "fp")] + ["cmp_x", "cmp_y", "cmp_k"]
    point, reps = metrics.bootstrap({k: np.asarray(cols[k], float) for k in keep}, b, seed)
    out = {}
    for k in ("vi.dR21", "vi.gap01", "vi.rho", "vi.D", "H3.d"):
        lo, hi, und = metrics.ci(reps[k])
        out[k] = {"point": point[k], "ci95": [lo, hi], "undefined": und}
    out["H3.d"]["label"] = "development, no rule (H3 is a tier-3 member; CC-538 N1)"
    return out


def k1(ktvic: dict, uit: dict) -> dict:
    """§9 K1 from the two sets' point estimates (seed 42)."""
    sets = {"ktvic": ktvic, "uit": uit}
    gap = {k: v["vi.gap01"]["point"] for k, v in sets.items()}
    rho = {k: v["vi.rho"]["point"] for k, v in sets.items()}
    d = {k: v["vi.D"]["point"] for k, v in sets.items()}
    d_fires = all(x > K1_D for x in d.values())
    rho_ok = {k: gap[k] > 0 and rho[k] == rho[k] for k in sets}
    rho_met = {k: not rho_ok[k] or rho[k] < K1_RHO for k in sets}  # ERRATUM_O31_KG KG-2: undefined rho meets the clause
    rho_fires = all(rho_met.values())
    fired, status = (True, "FIRED") if d_fires or rho_fires else (False, "NOT FIRED")
    return {"rule": "K1", "fired": fired, "status": status, "rho": rho, "gap": gap, "D": d,
            "rho_undefined": [k for k in sets if not rho_ok[k]], "rho_clause": rho_fires, "D_clause": d_fires}
