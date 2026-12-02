#!/usr/bin/env python3
"""A-FAM push to the run host by a named allowlist (PREREG Section 13.3; laptop side, never pushed itself).

The push copies only the files named in the registration's push_allowlist (rows 1-19b), the images named in the three
manifests (row 20), the 13 snapshot files and SHA256SUMS (row 21) and the pre-decode record with its sidecar (row 22),
file by file: never a folder, a git tree, a clone or an archive. Every staged path is first matched against
custody.never_on_run_host, the one list that the helper, the PC count check and SELFTEST S6 all read (never_list);
any match refuses the whole push, even for a path added to the allowlist by mistake.

  python3 -I -B push_family.py stage --reg R (--commit C --repo REPO | --src DIR) --dest STAGE
        [--images NCS_DATA --snapshot S --record REC --record-sha256 H]
        writes STAGE/{tree,ncs-data,snapshot}/... and STAGE/PUSH_SHA256SUMS (checked on the host with sha256sum -c)
  python3 -I -B push_family.py count-never --reg R --root TREE        counts only (PREREG 13.2, PC check)
  python3 -I -B push_family.py never-superset --reg R --required LIST.json --out g1_never_list.json   (G1 item 17)
  python3 -I -B push_family.py archive --files F ... --to DIR          moves files, writes DIR/ARCHIVE_LIST.json
"""
from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

TREE, IMAGES, SNAP = "tree", "ncs-data/datasets", "snapshot"


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def never_list(reg: dict) -> dict:
    """The registration's custody.never_on_run_host: {paths, components, names, name_except} (globs)."""
    return reg["custody"]["never_on_run_host"]


def never_reason(rel: str, nl: dict) -> str | None:
    """Why a repo-relative path may never reach a run host: an exact path or path glob, a path component glob
    (case-insensitive, the file name included; '*gold*' is one), or a file-name glob (case-insensitive) unless the
    name is one of this study's own outputs (name_except)."""
    parts = rel.split("/")
    for pat in nl["paths"]:
        if fnmatch.fnmatchcase(rel, pat):
            return f"path {pat}"
    for pat in nl["components"]:
        if any(fnmatch.fnmatchcase(c.lower(), pat.lower()) for c in parts):
            return f"component {pat}"
    name = parts[-1].lower()
    if not any(fnmatch.fnmatchcase(name, e.lower()) for e in nl["name_except"]):
        for pat in nl["names"]:
            if fnmatch.fnmatchcase(name, pat.lower()):
                return f"name {pat}"
    return None


def manifest_rows(text: str) -> list[tuple[str, str, str]]:
    rows = [tuple(line.split("\t")) for line in text.splitlines()]
    if any(len(r) != 3 for r in rows):
        raise SystemExit("manifest is not three tab columns")
    return rows


def stage(reg: dict, reg_path: Path, dest: Path, read, images: Path | None = None, snapshot: Path | None = None,
          record: Path | None = None, record_sha: str | None = None) -> dict:
    """read(rel) -> bytes of the repo file at the registered commit. Returns {staged relpath: sha256}."""
    nl = never_list(reg)
    if dest.exists():
        raise SystemExit(f"refused: {dest} exists")
    staged: dict[str, str] = {}

    def put(rel_dest: str, data: bytes, check_rel: str) -> None:
        why = never_reason(check_rel, nl)
        if why:
            raise SystemExit(f"refused: {check_rel} is never pushed ({why})")
        out = dest / rel_dest
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(data)
        staged[rel_dest] = sha256_bytes(data)

    reg_bytes = Path(reg_path).read_bytes()
    for row in reg["push_allowlist"]:
        rel = row["path"]
        if rel.endswith("/") or rel in ("", "."):
            raise SystemExit(f"refused: allowlist row {row['row']} names a folder")
        why = never_reason(rel, nl)
        if why:
            raise SystemExit(f"refused: allowlist row {row['row']} {rel} is never pushed ({why})")
        data = reg_bytes if row.get("self") else read(rel)
        if not row.get("self") and sha256_bytes(data) != row["sha256"]:
            raise SystemExit(f"refused: allowlist row {row['row']} {rel} differs from its pin")
        put(f"{TREE}/{rel}", data, rel)
    if images is not None:  # row 20: the images named in the three manifests (rows 16-18)
        for ds, spec in reg["datasets"].items():
            for _i, f, h in manifest_rows(read(spec["manifest"]["path"]).decode("utf-8")):
                data = (images / spec["image_dir"] / f).read_bytes()
                if sha256_bytes(data) != h:
                    raise SystemExit(f"refused: image {ds}/{f} differs from its manifest sha256")
                put(f"{IMAGES}/{spec['image_dir']}/{f}", data, f"datasets/{spec['image_dir']}/{f}")
    if snapshot is not None:  # rows 21 and 22, bound to the pre-decode record
        data = Path(record).read_bytes()
        if sha256_bytes(data) != record_sha:
            raise SystemExit("refused: the pre-decode record differs from the licence sha256")
        rec = json.loads(data)
        for e in rec["files"]:
            b = (snapshot / e["path"]).read_bytes()
            if sha256_bytes(b) != e["sha256"]:
                raise SystemExit(f"refused: snapshot file {e['path']} differs from the record")
            put(f"{SNAP}/{e['path']}", b, e["path"])
        sums = (snapshot / "SHA256SUMS").read_bytes()
        if sums != rec["SHA256SUMS"].encode("utf-8"):
            raise SystemExit("refused: snapshot SHA256SUMS differs from the record")
        put(f"{SNAP}/SHA256SUMS", sums, "SHA256SUMS")
        rel = reg["model"]["checksum_manifest"]["from_record"]
        put(f"{TREE}/{rel}", data, rel)
        put(f"{TREE}/{rel}.sha256", Path(str(record) + ".sha256").read_bytes(), rel + ".sha256")
    (dest / "PUSH_SHA256SUMS").write_text("".join(f"{h}  {p}\n" for p, h in sorted(staged.items())),
                                         encoding="utf-8")
    return staged


def count_never(reg: dict, root: Path) -> dict:
    """PREREG 13.2: by count only, the entries of an existing tree that match never_on_run_host (names only)."""
    nl = never_list(reg)
    counts: dict[str, int] = {}
    for d, dirs, files in os.walk(root):
        for name in dirs + files:
            rel = os.path.relpath(os.path.join(d, name), root).replace(os.sep, "/")
            why = never_reason(rel, nl)
            if why:
                counts[why] = counts.get(why, 0) + 1
    return {"total": sum(counts.values()), "by_rule": counts}


def never_superset(reg: dict, required: dict) -> dict:
    """G1 item 17: every required entry ({paths, components, names}: the v3 never-pushed list and the UML "never"
    rows) is an entry of the list, and every audit_hook.refuse_paths file is an exact path of it."""
    nl = never_list(reg)
    missing = [f"{k}: {x}" for k in ("paths", "components", "names") for x in required.get(k, []) if x not in nl[k]]
    missing += [f"refuse_paths: {p}" for p in reg["audit_hook"]["refuse_paths"] if p not in nl["paths"]]
    return {"n_required": sum(len(v) for v in required.values()), "missing": missing, "superset": not missing}


def archive(files: list[Path], to: Path) -> dict:
    """Amendments and restart (PREREG Section 10): move files to an archive folder, listed with their sha256."""
    to.mkdir(parents=True, exist_ok=True)
    listing = []
    for f in files:
        h = sha256_bytes(Path(f).read_bytes())
        target = to / Path(f).name
        if target.exists():
            raise SystemExit(f"refused: {target} exists")
        shutil.move(str(f), target)
        listing.append({"file": Path(f).name, "sha256": h})
    lst = to / "ARCHIVE_LIST.json"
    old = json.loads(lst.read_text(encoding="utf-8"))["archived"] if lst.exists() else []
    lst.write_text(json.dumps({"archived": old + listing, "updated_utc": time.strftime(
        "%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, indent=1) + "\n", encoding="utf-8")
    return {"n": len(listing), "archived": listing}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("stage")
    s.add_argument("--reg", type=Path, required=True)
    s.add_argument("--dest", type=Path, required=True)
    s.add_argument("--commit")
    s.add_argument("--repo", type=Path)
    s.add_argument("--src", type=Path)
    s.add_argument("--images", type=Path)
    s.add_argument("--snapshot", type=Path)
    s.add_argument("--record", type=Path)
    s.add_argument("--record-sha256")
    c = sub.add_parser("count-never")
    c.add_argument("--reg", type=Path, required=True)
    c.add_argument("--root", type=Path, required=True)
    n = sub.add_parser("never-superset")
    n.add_argument("--reg", type=Path, required=True)
    n.add_argument("--required", type=Path, required=True)
    n.add_argument("--out", type=Path, required=True)
    r = sub.add_parser("archive")
    r.add_argument("--files", type=Path, nargs="+", required=True)
    r.add_argument("--to", type=Path, required=True)
    a = ap.parse_args()
    if a.cmd == "archive":
        print(json.dumps(archive(a.files, a.to)))
        return
    reg = json.loads(a.reg.read_text(encoding="utf-8"))
    if a.cmd == "stage":
        if bool(a.commit) == bool(a.src):
            ap.error("give --commit (with --repo) or --src")

        def read(rel: str) -> bytes:
            if a.src:
                return (a.src / rel).read_bytes()
            p = subprocess.run(["git", "-C", str(a.repo), "show", f"{a.commit}:{rel}"], capture_output=True)
            if p.returncode:
                raise SystemExit(f"refused: {rel} is not in commit {a.commit}")
            return p.stdout

        st = stage(reg, a.reg, a.dest, read, a.images, a.snapshot, a.record, a.record_sha256)
        print(json.dumps({"staged_files": len(st), "PUSH_SHA256SUMS": sha256_bytes(
            (a.dest / "PUSH_SHA256SUMS").read_bytes())}))
    elif a.cmd == "count-never":
        print(json.dumps(count_never(reg, a.root)))
    else:
        rep = never_superset(reg, json.loads(a.required.read_text(encoding="utf-8")))
        a.out.write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8")
        print(json.dumps({"superset": rep["superset"], "missing": len(rep["missing"])}))
        sys.exit(0 if rep["superset"] else 1)


if __name__ == "__main__":
    main()
