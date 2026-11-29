"""Saved-source rule of E-B4 / E-B5 (CODE_NEEDS C09, C12 saver; also M5's batch-size rule).

A comparator setting is read only from saved files: each file is saved with its sha256 (SOURCES.sha256 in its
folder), and each value is recorded with its file and 1-based line, checked against the saved bytes. The saved
repository governs; where it gives no value, the saved paper governs; a value in neither -> NOT RUN. A governing
source that gives more than one value with none marked as the default -> NOT RUN (CC-526 B4). No value is chosen here.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

MANIFEST = "SOURCES.sha256"
NOT_RUN = "NOT RUN"


def save(url: str, folder: Path, name: str) -> str:  # pragma: no cover - network; run only on instruction
    """Fetch url to folder/name (refusing to overwrite) and append its sha256 to the folder manifest."""
    import urllib.request

    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    dst = folder / name
    if dst.exists():
        raise SystemExit(f"REFUSED {dst} exists")
    with urllib.request.urlopen(url, timeout=60) as r:  # noqa: S310 - https sources named by the erratum
        data = r.read()
    dst.write_bytes(data)
    sha = hashlib.sha256(data).hexdigest()
    with open(folder / MANIFEST, "a", encoding="utf-8") as fh:
        fh.write(f"{sha}  {name}\n")
    return sha


def check_manifest(folder: Path) -> dict[str, str]:
    """{file: sha256} of the folder manifest; refuses a missing manifest or any file that differs from it."""
    folder = Path(folder)
    if not (folder / MANIFEST).exists():
        raise SystemExit(f"REFUSED {folder} has no {MANIFEST}")
    out = {}
    for line in (folder / MANIFEST).read_text(encoding="utf-8").splitlines():
        sha, name = line.split(None, 1)
        if hashlib.sha256((folder / name).read_bytes()).hexdigest() != sha:
            raise SystemExit(f"REFUSED {name} differs from its saved sha256")
        out[name] = sha
    return out


def value_at(folder: Path, name: str, line: int, text: str) -> dict:
    """A recorded value: `text` must occur on line `line` of the saved file `name` (listed in the manifest)."""
    shas = check_manifest(folder)
    if name not in shas:
        raise SystemExit(f"REFUSED {name} is not a saved file")
    lines = (Path(folder) / name).read_text(encoding="utf-8", errors="replace").splitlines()
    if not 1 <= line <= len(lines) or text not in lines[line - 1]:
        raise SystemExit(f"REFUSED {name}:{line} does not contain the recorded value")
    return {"file": name, "line": line, "text": text, "file_sha256": shas[name]}


def governing(setting: str, repo_vals: list[dict], paper_vals: list[dict]) -> dict:
    """repo_vals / paper_vals: [{value, default: bool, where: value_at record}] for one setting.
    The repository governs, else the paper; none -> NOT RUN; several distinct values with not exactly one marked
    default -> NOT RUN."""
    for source, vals in (("repository", repo_vals), ("paper", paper_vals)):
        if not vals:
            continue
        distinct = {json.dumps(v["value"], sort_keys=True) for v in vals}
        if len(distinct) == 1:
            return {"setting": setting, "status": "SET", "value": vals[0]["value"], "source": source,
                    "where": [v["where"] for v in vals]}
        marked = [v for v in vals if v.get("default")]
        if len({json.dumps(v["value"], sort_keys=True) for v in marked}) == 1:
            return {"setting": setting, "status": "SET", "value": marked[0]["value"], "source": source,
                    "where": [v["where"] for v in marked]}
        return {"setting": setting, "status": NOT_RUN, "source": source,
                "reason": f"the saved {source} gives {len(distinct)} values and marks no single default"}
    return {"setting": setting, "status": NOT_RUN, "reason": "no value in the saved repository or paper"}
