#!/usr/bin/env python3
"""A-FAM decoder (Paper A; registration manuscript/prereg/2026-12-02_a_fam/, PREREG Sections 4, 5, 6, 10, 13.4, 14.1).

Aya-Vision-8B (CohereLabs/aya-vision-8b @ d7601ac8) zero-shot captions for one registered run, batch 1, greedy or
sampled. Every setting comes from the registration JSON (schema vsps.a_family_prereg.v1); the reused helpers are
called unchanged: decode_hf_vlm (load, check_snapshot, manifest_items, packages, make_generate for parity only) and
decode_qwen3vl (prompt_text, generation_kwargs, decode_items, open_partial, run_key, sha256_file, utc). No function
that runs git is called; git_head is a job input string.

Laptop (after G1, after the investigator's Q1 answer; the token never leaves the laptop):
  HF_HUB_DISABLE_TELEMETRY=1 python3 -I -B decode_family.py fetch --reg R --snapshot S < ~/.cache/huggingface/token
  python3 -I -B decode_family.py snapshot-record --reg R --snapshot S --source reused|fetched --out REC
Run host (only the named allowlist is there; HF_HUB_OFFLINE=1, HF_TOKEN and HUGGING_FACE_HUB_TOKEN unset):
  python3 -I -B decode_family.py check-snapshot --reg R --snapshot S --record REC --record-sha256 H
  python3 -I -B decode_family.py selftest [--cpu] [--reg R]          P4 (tiny random model) / S10 (--cpu)
  python3 -I -B decode_family.py list-steps --reg R
  python3 -I -B decode_family.py step --name STEP [--only RUN ...] --reg R --snapshot S --record REC
        --record-sha256 H --out-dir D --git-head G --code-sums PUSH_SHA256SUMS
        STEP is a registered queue step (first_slice, t0, sampled_slice, t05, t08, two, detailed320); a slice step
        decodes the first n manifest images of its runs and ends with a planned stop (a segment, not a KS3 stop).
Outputs: <out-dir>/af_aya_<set>-<mode>-T<0|05|08>.preds.json + .sha256; partial files <output>.partial.jsonl;
segments <output>.segments.jsonl (one start line per uninterrupted stretch, one end line when it ends cleanly).
"""
from __future__ import annotations

import argparse
import copy
import getpass
import hashlib
import json
import os
import platform
import re
import sys
import tempfile
import time
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "scripts/evaluate.py").exists())
sys.path[:0] = [str(ROOT), str(ROOT / "scripts/lb"), str(ROOT / "scripts/g2b")]
import decode_hf_vlm as hv  # noqa: E402  pinned LB decoder, reused unchanged
import decode_qwen3vl as dq  # noqa: E402  pinned G2-B decoder, reused unchanged

REG_SCHEMA = "vsps.a_family_prereg.v1"
SCHEMA = "vsps.a_family_decode.v1"
RECORD_SCHEMA = "vsps.a_family_snapshot.v1"
DATA = Path(os.environ.get("NCS_DATA", "/root/ncs-data"))
TOKEN_VARS = ("HF_TOKEN", "HUGGING_FACE_HUB_TOKEN")
SUMS_LINE = re.compile(r"([0-9a-f]{64})  (\S[^\n]*)")
PROV_FIELDS = ("schema", "prereg_id", "prereg_sha256", "decoder_sha256", "run_id", "backbone", "revision", "dataset",
               "prompt_mode", "temperature", "sequences_per_image", "max_new_tokens", "top_p", "top_k", "seed",
               "packages", "snapshot_SHA256SUMS", "n_images", "prompt_text_sha256", "batch_size", "manifest_sha256",
               "venv_freeze_sha256", "python_version", "generation_config", "generation_config_sha256",
               "generate_kwargs", "template_first", "template_first_sha256", "git_head", "code_SHA256SUMS_sha256",
               "snapshot_record_sha256", "machine_id", "gpu", "resumed", "segments", "started_utc", "finished_utc")


class PlannedStop(Exception):
    pass


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def jdump(obj) -> str:
    return json.dumps(obj, sort_keys=True, ensure_ascii=False)


# ------------------------------------------------------------------------------------------------ registration
def load_af_reg(path: Path) -> dict:
    """The A-FAM registration (the G2-B and LB loaders both refuse it, PREREG 14.1)."""
    reg = json.loads(Path(path).read_text(encoding="utf-8"))
    if reg.get("schema") != REG_SCHEMA:
        raise SystemExit(f"{path}: not the A-FAM registration")
    ids = [r["run_id"] for r in reg["runs"]]
    if len(ids) != len(set(ids)):
        raise SystemExit(f"{path}: duplicate run ids")
    for r in reg["runs"]:
        if r["dataset"] not in reg["datasets"] or r["prompt_mode"] not in reg["decode"]["max_new_tokens"] \
                or r["sequences_per_image"] != 1:
            raise SystemExit(f"{path}: run {r['run_id']} names an unregistered set or mode, or is not one caption")
        prompt_for(reg, r["prompt_mode"])
    return reg


def af_run_spec(reg: dict, run_id: str) -> dict:
    for r in reg["runs"]:
        if r["run_id"] == run_id:
            return r
    raise SystemExit(f"{run_id}: not a registered run")


def prompt_for(reg: dict, mode: str, evaluate_py: Path | None = None) -> str:
    """decode.prompts[mode] (prompt_of for detailed320) read from evaluate.py PROMPTS through dq.prompt_text."""
    if mode not in reg["decode"]["prompts"]:
        raise SystemExit(f"prompt mode {mode!r} has no decode.prompts entry")
    key = reg["decode"]["prompts"][mode].get("prompt_of", mode)
    return dq.prompt_text(reg, key) if evaluate_py is None else dq.prompt_text(reg, key, evaluate_py)


def gen_kwargs(reg: dict, run: dict) -> dict:
    """decode_qwen3vl.generation_kwargs plus num_beams=1 (the decode_hf_vlm.make_generate form)."""
    return {**dq.generation_kwargs(reg, run), "num_beams": 1}


def check_env() -> None:
    if os.environ.get("HF_HUB_OFFLINE") != "1" or any(v in os.environ for v in TOKEN_VARS):
        raise SystemExit("refused: decoding needs HF_HUB_OFFLINE=1 and no HF_TOKEN / HUGGING_FACE_HUB_TOKEN")


# ------------------------------------------------------------------------------------------------ snapshot binding
def sums_text(pairs) -> str:
    """SHA256SUMS byte form (PREREG Section 4): sorted by path, '<sha256>  <path>\\n', nothing else."""
    return "".join(f"{h}  {p}\n" for p, h in sorted(pairs))


def parse_sums(text: str) -> list[tuple[str, str]]:
    out = []
    for line in text.split("\n")[:-1]:
        m = SUMS_LINE.fullmatch(line)
        if not m:
            raise SystemExit("binding (iv): SHA256SUMS line not in the registered byte form")
        out.append((m.group(2), m.group(1)))
    return out


def bind_snapshot_record(reg: dict, reg_sha: str, record: Path, licence_sha: str, sums_file: Path | None = None):
    """PREREG Section 4 checks (i)-(vi); then model.checksum_manifest.sha256 is set in memory only."""
    cm = reg["model"]["checksum_manifest"]
    if not cm.get("from_record"):
        return cm.get("sha256")  # scope: a registration without from_record is used as it stands
    data = Path(record).read_bytes()
    side = Path(str(record) + ".sha256")
    got = sha256_bytes(data)
    if not side.is_file() or got != licence_sha or side.read_text(encoding="utf-8").split()[:1] != [got]:
        raise SystemExit("binding (i): record bytes differ from the licence sha256 or from the sidecar")
    rec = json.loads(data)
    if rec.get("schema") != RECORD_SCHEMA or rec.get("prereg_sha256") != reg_sha:
        raise SystemExit("binding (ii): record registration sha256 differs from the loaded registration")
    pins = reg["model"]["registry_block"]["files"]
    ents = {e["path"]: e for e in rec["files"]}
    if set(ents) != set(pins) or len(rec["files"]) != len(pins):
        raise SystemExit("binding (iii): record entries differ from model.registry_block.files")
    for p, e in ents.items():
        pin = pins[p]
        have = e["sha256"] if pin["kind"] == "sha256" else e.get("git_blob_sha1")
        if e.get("pin") != pin or have != pin["hash"]:
            raise SystemExit(f"binding (iii): entry {p} differs from its registered pin")
    text = rec["SHA256SUMS"]
    pairs = parse_sums(text)
    if text != sums_text(pairs) or {p for p, _ in pairs} != set(pins) \
            or sha256_bytes(text.encode("utf-8")) != rec["SHA256SUMS_sha256"]:
        raise SystemExit("binding (iv): SHA256SUMS text not in the byte form, or its sha256 differs")
    if sums_file is not None and Path(sums_file).read_bytes() != text.encode("utf-8"):
        raise SystemExit("binding (v): the snapshot's SHA256SUMS file differs from the record")
    if sums_text((p, e["sha256"]) for p, e in ents.items()) != text:
        raise SystemExit("binding (vi): SHA256SUMS text differs from the record's own entries")
    cm["sha256"] = rec["SHA256SUMS_sha256"]
    return cm["sha256"]


def check_snapshot_af(reg: dict, reg_sha: str, snapshot: Path, record: Path, licence_sha: str) -> str:
    """Both pin checks: the 13 registered pins on the files, then the pre-decode record binding with (v)."""
    hv.check_snapshot(reg["model"]["registry_block"], snapshot)
    return bind_snapshot_record(reg, reg_sha, record, licence_sha, Path(snapshot) / "SHA256SUMS")


def disclosed_defaults(snapshot: Path) -> dict:
    """Fields of the snapshot's generation_config.json that differ from the transformers default (PREREG Section 5)."""
    import transformers

    raw = json.loads((Path(snapshot) / "generation_config.json").read_text(encoding="utf-8"))
    default = transformers.GenerationConfig().to_dict()
    return {"transformers": transformers.__version__,
            "fields": {k: v for k, v in sorted(raw.items()) if k != "transformers_version"
                       and default.get(k, "<absent from the default>") != v}}


def write_with_sidecar(path: Path, text: str) -> str:
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(path)
    h = dq.sha256_file(path)
    Path(str(path) + ".sha256").write_text(f"{h}  {path.name}\n", encoding="utf-8")
    return h


def snapshot_record(reg_path: Path, snapshot: Path, out: Path, source: str, defaults=disclosed_defaults) -> str:
    """Laptop, after G1: SHA256SUMS in the byte form and g1s_snapshot.json + sidecar; S4b result in field s4b."""
    reg = load_af_reg(reg_path)
    reg_sha = dq.sha256_file(reg_path)
    if out.exists():
        raise SystemExit(f"refused: {out} exists (written once)")
    pins = reg["model"]["registry_block"]["files"]
    hv.check_snapshot(reg["model"]["registry_block"], snapshot)
    ents = [{"path": p, "pin": pins[p], "sha256": dq.sha256_file(snapshot / p),
             "git_blob_sha1": hv.git_blob_sha1(snapshot / p) if pins[p]["kind"] == "git_blob" else None}
            for p in sorted(pins)]
    text = sums_text((e["path"], e["sha256"]) for e in ents)
    sums = snapshot / "SHA256SUMS"
    if sums.exists() and sums.read_bytes() != text.encode("utf-8"):
        raise SystemExit(f"refused: {sums} exists with other bytes; move it away")
    sums.write_bytes(text.encode("utf-8"))
    rec = {"schema": RECORD_SCHEMA, "prereg_sha256": reg_sha, "revision": reg["model"]["revision"],
           "files": ents, "SHA256SUMS": text, "SHA256SUMS_sha256": sha256_bytes(text.encode("utf-8")),
           "disclosed_defaults": defaults(snapshot), "snapshot_source": source, "created_utc": dq.utc(), "s4b": None}
    h = write_with_sidecar(out, json.dumps(rec, indent=1, ensure_ascii=False) + "\n")
    # S4b on the written record: pins, SHA256SUMS regenerated from the files, binding (i)-(vi)
    regen = sums_text((p, dq.sha256_file(snapshot / p)) for p in pins)
    mem = copy.deepcopy(reg)
    val = check_snapshot_af(mem, reg_sha, snapshot, out, h)
    on_disk_null = json.loads(Path(reg_path).read_text(encoding="utf-8"))["model"]["checksum_manifest"]["sha256"]
    s4b = {"pins_13": True, "regenerated_equals_record": regen == text, "binding_i_to_vi": val == rec[
        "SHA256SUMS_sha256"], "registration_file_unchanged": dq.sha256_file(reg_path) == reg_sha and on_disk_null is None}
    s4b["pass"] = all(s4b.values())
    rec["s4b"] = s4b
    out.unlink()
    Path(str(out) + ".sha256").unlink()
    h = write_with_sidecar(out, json.dumps(rec, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps({"record": str(out), "sha256": h, "s4b_pass": s4b["pass"], "n_files": len(ents)}))
    if not s4b["pass"]:
        raise SystemExit("S4b failed")
    return h


def fetch_with_stdin_token(reg: dict, snapshot: Path, token_prompt: bool) -> None:
    """One line from standard input (or getpass) as token=; never argv, env, a file or a log (PREREG 13.4)."""
    if any(v in os.environ for v in TOKEN_VARS):
        raise SystemExit("refused: a token variable is set in the environment")
    from huggingface_hub import snapshot_download

    tok = getpass.getpass("") if token_prompt else sys.stdin.readline().strip()
    if not tok:
        raise SystemExit("no token on standard input")
    block = reg["model"]["registry_block"]
    try:
        snapshot_download(reg["model"]["hub_id"], revision=reg["model"]["revision"], local_dir=snapshot,
                          allow_patterns=sorted(block["files"]), token=tok)
    finally:
        del tok
    print(f"{hv.check_snapshot(block, snapshot)} pinned files ok")


# ------------------------------------------------------------------------------------------------ partial files
def repair_partial(part: Path) -> int:
    """Drop a torn last line (decode_qwen3vl.open_partial refuses it); a corrupt middle line refuses. Returns rows."""
    if not part.exists():
        return 0
    lines = part.read_text(encoding="utf-8").splitlines()
    for n, line in enumerate(lines[1:], 1):
        try:
            json.loads(line)
        except json.JSONDecodeError:
            if n != len(lines) - 1:
                raise SystemExit(f"{part}: corrupt line {n}") from None
            part.write_text("\n".join(lines[:n]) + "\n", encoding="utf-8")
            return n - 1
    return max(len(lines) - 1, 0)


def seg_path(out: Path) -> Path:
    return Path(str(out) + ".segments.jsonl")


def seg_append(path: Path, rec: dict) -> None:
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec) + "\n")
        fh.flush()
        os.fsync(fh.fileno())


def segments_from(lines: list[dict], n_rows: int) -> list[dict]:
    """Segments from start/end lines: a start with no end ended unplanned at the next start's first image - 1 (or at
    the last decoded row)."""
    segs: list[dict] = []
    for rec in lines:
        if rec["event"] == "start":
            if segs and segs[-1]["last_index"] is None:
                segs[-1]["last_index"] = rec["first_index"] - 1
            segs.append({"first_index": rec["first_index"], "last_index": None, "machine_id": rec["machine_id"],
                         "gpu": rec["gpu"], "started_utc": rec["started_utc"], "finished_utc": None,
                         "planned_stop": False})
        elif segs and segs[-1]["last_index"] is None:
            segs[-1].update(last_index=rec["last_index"], finished_utc=rec["finished_utc"],
                            planned_stop=rec["planned_stop"])
    if segs and segs[-1]["last_index"] is None:
        segs[-1]["last_index"] = n_rows
    return segs


def read_segments(out: Path, n_rows: int) -> list[dict]:
    p = seg_path(out)
    lines = [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []
    return segments_from(lines, n_rows)


def decode_loop(items, image_sha, gen, out: Path, key: str, rng, where: dict, stop_after: int | None,
                planned: bool, log=print) -> tuple[list[dict] | None, list[dict], bool]:
    """decode_qwen3vl.decode_items over items (or items[:stop_after], with the full list's run key), bracketed by
    segment lines. Returns (rows or None after a slice stop, segments, resumed)."""
    part = Path(str(out) + ".partial.jsonl")
    resumed = part.exists()
    done = repair_partial(part)
    seg = seg_path(out)
    seg_append(seg, {"event": "start", "first_index": done + 1, **where, "started_utc": dq.utc()})
    todo = items if stop_after is None else items[:stop_after]
    ok = False
    try:
        rows = dq.decode_items(todo, image_sha, gen, part, key, rng, log=log)
        ok = True
    finally:
        n = repair_partial(part)
        slice_end = ok and len(todo) < len(items)
        seg_append(seg, {"event": "end", "last_index": n, "finished_utc": dq.utc(),
                         "planned_stop": bool(slice_end and planned)})
    segs = read_segments(out, n)
    return (None if len(todo) < len(items) else rows), segs, resumed


# ------------------------------------------------------------------------------------------------ generation
def make_generate_kw(proc, net, prompt: str, kwargs: dict, folder: Path, image_sha: dict):
    """The decode_hf_vlm.make_generate form, one image per call, with the registered keywords. Returns
    ([caption], {n_tokens, hit_max, eos_found, gen_s}) for decode_items' opaque n_tokens slot (PREREG Section 5):
    n_tokens = generated tokens before the first EOS (EOS excluded), the cap when no EOS; hit_max <=> n_tokens = cap."""
    import torch
    from PIL import Image

    eos = net.generation_config.eos_token_id
    eos = set(eos if isinstance(eos, list) else [eos])
    cap = kwargs["max_new_tokens"]

    def generate(_i, f):
        t0 = time.monotonic()
        if dq.sha256_file(folder / f) != image_sha[f]:
            raise SystemExit(f"{folder / f}: sha256 differs from the manifest")
        msgs = [[{"role": "user", "content": [{"type": "image", "image": Image.open(folder / f).convert("RGB")},
                                              {"type": "text", "text": prompt}]}]]
        enc = proc.apply_chat_template(msgs, add_generation_prompt=True, tokenize=True, return_dict=True,
                                       return_tensors="pt", padding=True).to(net.device, net.dtype)
        with torch.no_grad():
            ids = net.generate(**enc, **kwargs)
        row = ids[0, enc["input_ids"].shape[1]:].tolist()
        k = next((j for j, t in enumerate(row) if t in eos), None)
        text = proc.decode(row[:len(row) if k is None else k + 1], skip_special_tokens=True).strip()
        n = len(row) if k is None else k
        return [text], {"n_tokens": n, "hit_max": n == cap, "eos_found": k is not None,
                        "gen_s": round(time.monotonic() - t0, 3)}

    return generate


def template_first(proc, prompt: str) -> str:
    msgs = [{"role": "user", "content": [{"type": "image"}, {"type": "text", "text": prompt}]}]
    return proc.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)


def af_provenance(reg: dict, reg_sha: str, run: dict, kwargs: dict, prompt: str, n_images: int, info: dict) -> dict:
    """PREREG Section 5 provenance (own schema; never decode_qwen3vl.provenance, which hashes G2-B and runs git)."""
    sampled = kwargs["do_sample"]
    gc = info["generation_config"]
    segs = info["segments"]
    return {"schema": SCHEMA, "prereg_id": reg["prereg_id"], "prereg_sha256": reg_sha,
            "decoder_sha256": dq.sha256_file(Path(__file__)), "run_id": run["run_id"],
            "backbone": reg["model"]["hub_id"], "revision": reg["model"]["revision"], "dataset": run["dataset"],
            "prompt_mode": run["prompt_mode"], "temperature": run["temperature"],
            "sequences_per_image": run["sequences_per_image"], "max_new_tokens": kwargs["max_new_tokens"],
            "top_p": kwargs.get("top_p") if sampled else None, "top_k": kwargs.get("top_k") if sampled else None,
            "seed": reg["design_constants"]["sampling_seed"]["value"] if sampled else None,
            "packages": info["packages"], "snapshot_SHA256SUMS": info["snapshot_SHA256SUMS"], "n_images": n_images,
            "prompt_text_sha256": sha256_bytes(prompt.encode("utf-8")), "batch_size": 1,
            "manifest_sha256": info["manifest_sha256"], "venv_freeze_sha256": os.environ.get("VSPS_VENV_FREEZE_SHA256"),
            "python_version": platform.python_version(), "generation_config": gc,
            "generation_config_sha256": sha256_bytes(jdump(gc).encode("utf-8")), "generate_kwargs": kwargs,
            "template_first": info["template_first"],
            "template_first_sha256": sha256_bytes(info["template_first"].encode("utf-8")),
            "git_head": info["git_head"], "code_SHA256SUMS_sha256": info["code_sums_sha256"],
            "snapshot_record_sha256": info["record_sha256"], "machine_id": segs[-1]["machine_id"],
            "gpu": segs[-1]["gpu"], "resumed": info["resumed"], "segments": segs,
            "started_utc": segs[0]["started_utc"], "finished_utc": dq.utc()}


def validate_af_output(text: str) -> None:
    d = json.loads(text)
    missing = [k for k in PROV_FIELDS if k not in d]
    caps = d.get("predictions", {})
    per = {k: d.get(k, {}) for k in ("image_sha256", "n_tokens", "hit_max", "eos_found")}
    ok = all(isinstance(c, str) for c in caps.values()) and all(set(v) == set(caps) for v in per.values()) \
        and all(isinstance(per["eos_found"][i], bool) and isinstance(per["hit_max"][i], bool)
                and isinstance(per["n_tokens"][i], int)
                and per["hit_max"][i] == (per["n_tokens"][i] == d.get("max_new_tokens")) for i in caps)
    if missing or not ok or len(caps) != d.get("n_images") or d.get("schema") != SCHEMA:
        raise SystemExit(f"output fails its schema: missing {missing}, per-image fields ok {ok}, n {len(caps)}")


def write_af_output(out: Path, prov: dict, rows: list[dict]) -> str:
    """The G2-B preds.json form under the own schema, plus eos_found and gen_s per image; sha256 sidecar."""
    body = {**prov, "predictions": {r["image_id"]: r["captions"][0] for r in rows},
            "image_sha256": {r["image_id"]: r["image_sha256"] for r in rows},
            **{k: {r["image_id"]: r["n_tokens"][k] for r in rows} for k in ("n_tokens", "hit_max", "eos_found",
                                                                              "gen_s")}}
    text = json.dumps(body, ensure_ascii=False, indent=1) + "\n"
    validate_af_output(text)
    return write_with_sidecar(out, text)


# ------------------------------------------------------------------------------------------------ GPU run
def decode_af_run(reg: dict, reg_path: Path, run_id: str, a, stop_after: int | None, planned: bool) -> None:
    import torch

    check_env()
    reg_sha = dq.sha256_file(reg_path)
    if dq.sha256_file(Path(__file__)) != reg["decoder"]["sha256"]:
        raise SystemExit("this decoder's sha256 differs from the registration's decoder pin (KD)")
    run = af_run_spec(reg, run_id)
    have = hv.packages()
    if have != reg["model"]["venv"]["packages"]:
        raise SystemExit(f"package versions {have} differ from the registration (KD)")
    snap = check_snapshot_af(reg, reg_sha, a.snapshot, a.record, a.record_sha256)
    prompt = prompt_for(reg, run["prompt_mode"])
    kwargs = gen_kwargs(reg, run)
    rows3 = hv.manifest_items(reg, run["dataset"])
    items, image_sha = [(i, f) for i, f, _ in rows3], {f: h for _, f, h in rows3}
    proc, net = hv.load(reg["model"]["registry_block"], a.snapshot, "cuda:0")
    gen = make_generate_kw(proc, net, prompt, kwargs, DATA / "datasets" / reg["datasets"][run["dataset"]][
        "image_dir"], image_sha)
    rng = None
    if kwargs["do_sample"]:
        seed = reg["design_constants"]["sampling_seed"]["value"]
        rng = {"seed": lambda: torch.manual_seed(seed), "get": lambda: torch.cuda.get_rng_state().numpy().tobytes(),
               "set": lambda b: torch.cuda.set_rng_state(torch.frombuffer(bytearray(b), dtype=torch.uint8))}
    out = a.out_dir / f"{run_id}.preds.json"
    if out.exists():
        raise SystemExit(f"{out} exists")
    key = dq.run_key(reg_sha, run, kwargs, prompt, items)
    where = {"machine_id": os.environ.get("VSPS_MACHINE_ID"), "gpu": torch.cuda.get_device_name(0)}
    rows, segs, resumed = decode_loop(items, image_sha, gen, out, key, rng, where, stop_after, planned)
    if rows is None:
        print(json.dumps({"run": run_id, "slice_stop_after": stop_after, "planned_stop": planned}))
        return
    info = {"generation_config": net.generation_config.to_diff_dict(), "packages": have, "snapshot_SHA256SUMS": snap,
            "manifest_sha256": dq.sha256_file(ROOT / reg["datasets"][run["dataset"]]["manifest"]["path"]),
            "template_first": template_first(proc, prompt), "git_head": a.git_head,
            "code_sums_sha256": dq.sha256_file(a.code_sums), "record_sha256": dq.sha256_file(a.record),
            "segments": segs, "resumed": resumed}
    write_af_output(out, af_provenance(reg, reg_sha, run, kwargs, prompt, len(items), info), rows)
    print(f"wrote {out}")


def queue_step(reg: dict, name: str) -> dict:
    for s in reg["queue"]:
        if s["step"] == name:
            return s
    raise SystemExit(f"{name}: not a registered queue step")


def run_step(reg: dict, reg_path: Path, a) -> None:
    s = queue_step(reg, a.name)
    runs = s["runs"] if not a.only else a.only
    if not set(runs) <= set(s["runs"]) or (s.get("per_c1") and not a.only):
        raise SystemExit(f"step {a.name}: --only must name runs of this step (required for a C1 step)")
    for rid in runs:
        decode_af_run(reg, reg_path, rid, a, s.get("stop_after"), bool(s.get("planned_stop")))


# ------------------------------------------------------------------------------------------------ self-test
def selftest(reg_path: Path | None, cpu: bool) -> int:
    """S10 (--cpu, in a tree built from the allowlist alone) and P4 (tiny random model; skipped without torch)."""
    opened: list[str] = []
    procs: list = []
    sys.addaudithook(lambda ev, args: opened.append(os.fsdecode(args[0])) if ev == "open" and isinstance(
        args[0], (str, bytes, os.PathLike)) else procs.append(args) if ev == "subprocess.Popen" else None)
    ok: list[str] = []

    def check(name, cond):
        if not cond:
            raise AssertionError(name)
        ok.append(name)

    def refused(name, fn):
        try:
            fn()
        except SystemExit:
            ok.append(name)
            return
        raise AssertionError(name)

    tmp_root = tempfile.mkdtemp(prefix="af_selftest_")
    t = Path(tmp_root)
    if reg_path:
        reg = load_af_reg(reg_path)
        check("registration loads; every run's prompt sha-checked against evaluate.py",
              all(prompt_for(reg, m) for m in reg["decode"]["prompts"]))
        check("decoder pin equals this file", dq.sha256_file(Path(__file__)) == reg["decoder"]["sha256"])
    fake = {"decode": {"max_new_tokens": {"short": 60, "detailed320": 320},
                       "prompts": {"short": {"text_sha256": "8870589c4a32307cbbeb68e363490007682237c0b5a3a1ee7e21cb91fce93886"},
                                   "detailed": {"text_sha256": "0addb5dd720e4f24" + "0" * 48},
                                   "detailed320": {"text_sha256": "x", "prompt_of": "detailed"}}}}
    check("short prompt through the lookup", prompt_for(fake, "short").startswith("Mô tả bức ảnh này bằng MỘT câu"))
    refused("a prompt sha mismatch through prompt_of is refused", lambda: prompt_for(fake, "detailed320"))
    refused("a mode with no decode.prompts entry is refused", lambda: prompt_for(fake, "two"))
    # binding on a synthetic 13-file snapshot
    snap = t / "snap"
    snap.mkdir()
    pins = {}
    for k in range(13):
        name = f"f{k:02d}.{'safetensors' if k < 5 else 'json'}"
        (snap / name).write_bytes(f"synthetic {k}".encode())
        pins[name] = {"kind": "sha256", "hash": dq.sha256_file(snap / name)} if k < 5 else \
            {"kind": "git_blob", "hash": hv.git_blob_sha1(snap / name)}
    reg_s = {"schema": REG_SCHEMA, "prereg_id": "synthetic", "runs": [], "datasets": {}, "decode": fake["decode"],
             "model": {"hub_id": "x/y", "revision": "0" * 40, "registry_block": {"files": pins},
                       "checksum_manifest": {"sha256": None, "from_record": "g1s_snapshot.json", "rule": "r"}}}
    rp = t / "reg.json"
    rp.write_text(json.dumps(reg_s), encoding="utf-8")
    rec = t / "g1s_snapshot.json"
    h = snapshot_record(rp, snap, rec, "fetched", defaults=lambda _s: {"fields": {}})
    mem = copy.deepcopy(reg_s)
    check("snapshot-record + binding (i)-(vi) set the in-memory value only",
          check_snapshot_af(mem, dq.sha256_file(rp), snap, rec, h) == mem["model"]["checksum_manifest"]["sha256"]
          and json.loads(rp.read_text())["model"]["checksum_manifest"]["sha256"] is None)
    check("SHA256SUMS byte form: 13 sorted lines, two spaces, final newline",
          (snap / "SHA256SUMS").read_text().count("\n") == 13 and (snap / "SHA256SUMS").read_text().endswith(".json\n"))
    refused("binding refuses a wrong licence sha", lambda: bind_snapshot_record(copy.deepcopy(reg_s), dq.sha256_file(
        rp), rec, "0" * 64))
    # partial repair, segments, output schema (no model)
    part = t / "x.preds.json.partial.jsonl"
    part.write_text('{"run_key": "k"}\n{"image_id": "1"}\n{"image_id": "2', encoding="utf-8")
    check("a torn last partial line is dropped", repair_partial(part) == 1 and part.read_text().count("\n") == 2)
    part.write_text('{"run_key": "k"}\n{"imag\n{"image_id": "2"}\n', encoding="utf-8")
    refused("a corrupt middle partial line refuses", lambda: repair_partial(part))
    segs = segments_from([{"event": "start", "first_index": 1, "machine_id": "m", "gpu": "g", "started_utc": "a"},
                          {"event": "end", "last_index": 3, "finished_utc": "b", "planned_stop": True},
                          {"event": "start", "first_index": 4, "machine_id": "m", "gpu": "g", "started_utc": "c"},
                          {"event": "start", "first_index": 5, "machine_id": "m2", "gpu": "g2", "started_utc": "d"}], 6)
    check("segments: planned end kept, a start without end ends unplanned before the next start",
          [(s["first_index"], s["last_index"], s["planned_stop"]) for s in segs] == [(1, 3, True), (4, 4, False),
                                                                                      (5, 6, False)])
    if not cpu:
        try:
            import torch  # noqa: F401
            import transformers  # noqa: F401
        except ImportError:
            raise SystemExit("P4 needs torch and transformers (venv-lb); use --cpu for the S10 closure test")
        ok += selftest_tiny_af(t)
    else:
        try:
            import torch  # noqa: F401
            import transformers  # noqa: F401
            ok += selftest_tiny_af(t)
        except ImportError:
            ok.append("SKIP tiny model (torch/transformers not installed): S10 closure only")
    import shutil

    shutil.rmtree(tmp_root)
    allowed = [str(ROOT), sys.prefix, sys.base_prefix, sys.exec_prefix, tempfile.gettempdir(), "/dev/", "/proc/",
               "/sys/", "/etc/"]
    outside = sorted({p for p in opened if not any(os.path.realpath(p).startswith(a) or p.startswith(a)
                                                   for a in allowed)})
    check(f"no file opened outside the tree, the Python install and the temp folder ({outside[:5]})", not outside)
    check("no subprocess started (no git)", not procs)
    print("\n".join("PASS " + n for n in ok) + f"\nopened files: {len(set(opened))}\nselftest ok")
    return 0


def tiny_model(t: Path):
    """The decode_hf_vlm.selftest_tiny construction: a tiny random LLaVA saved to disk, loaded through hv.load."""
    import torch
    import transformers as tf
    from tokenizers import Tokenizer, models, pre_tokenizers

    torch.manual_seed(0)
    words = ["<unk>", "<pad>", "<s>", "</s>", "<image>", "USER:", "ASSISTANT:"] + [f"w{i}" for i in range(57)]
    tk = Tokenizer(models.WordLevel({w: i for i, w in enumerate(words)}, unk_token="<unk>"))
    tk.pre_tokenizer = pre_tokenizers.WhitespaceSplit()
    tok = tf.PreTrainedTokenizerFast(tokenizer_object=tk, unk_token="<unk>", pad_token="<pad>", bos_token="<s>",
                                     eos_token="</s>", additional_special_tokens=["<image>"],
                                     model_input_names=["input_ids", "attention_mask"])
    tpl = ("{% for m in messages %}USER: {% for c in m['content'] %}{% if c['type'] == 'image' %}<image> {% else %}"
           "{{ c['text'] }} {% endif %}{% endfor %}{% endfor %}{% if add_generation_prompt %}ASSISTANT:{% endif %}")
    proc = tf.LlavaProcessor(image_processor=tf.CLIPImageProcessor(size={"shortest_edge": 28},
                                                                     crop_size={"height": 28, "width": 28}),
                             tokenizer=tok, patch_size=14, vision_feature_select_strategy="default",
                             chat_template=tpl, num_additional_image_tokens=1)
    cfg = tf.LlavaConfig(
        vision_config=tf.CLIPVisionConfig(hidden_size=16, intermediate_size=32, num_hidden_layers=2,
                                          num_attention_heads=2, image_size=28, patch_size=14, projection_dim=16),
        text_config=tf.LlamaConfig(vocab_size=len(words), hidden_size=32, intermediate_size=64, num_hidden_layers=2,
                                   num_attention_heads=4, num_key_value_heads=2, max_position_embeddings=256,
                                   pad_token_id=1, bos_token_id=2, eos_token_id=3),
        image_token_index=4, vision_feature_select_strategy="default", vision_feature_layer=-1)
    net = tf.LlavaForConditionalGeneration(cfg)
    net.generation_config.pad_token_id, net.generation_config.eos_token_id = 1, 3
    net.save_pretrained(t / "tiny")
    proc.save_pretrained(t / "tiny")
    return hv.load({"processor_kwargs": {}, "attn_implementation": "sdpa", "dtype": "float32"}, t / "tiny", "cpu")


def selftest_tiny_af(t: Path) -> list[str]:
    """SELFTEST P4 (a)-(i) on the tiny model, CPU."""
    import torch
    from PIL import Image

    out: list[str] = []

    def check(name, cond):
        if not cond:
            raise AssertionError(name)
        out.append(name)

    proc, net = tiny_model(t)
    (t / "img").mkdir()
    rows3 = []
    for i in range(6):
        Image.new("RGB", (40 + 9 * i, 30 + 5 * i), (40 * i, 120, 200 - 30 * i)).save(t / f"img/{i}.png")
        rows3.append((str(i), f"{i}.png", dq.sha256_file(t / f"img/{i}.png")))
    items, image_sha = [(i, f) for i, f, _ in rows3], {f: h for _, f, h in rows3}
    prompt, cap = "w5 w6 w7", 6
    greedy = {"max_new_tokens": cap, "do_sample": False, "num_beams": 1}
    g = make_generate_kw(proc, net, prompt, greedy, t / "img", image_sha)
    a1, a2 = [g(i, f) for i, f in items], [g(i, f) for i, f in items]
    check("P4(a) greedy batch 1 twice gives the same captions", [x[0] for x in a1] == [x[0] for x in a2])

    def parity(tag):  # both closures read the EOS set when they are made, so make them after any change
        mg, gk = hv.make_generate(proc, net, prompt, cap, t / "img"), make_generate_kw(proc, net, prompt, greedy,
                                                                                         t / "img", image_sha)
        ref = [mg([r])[0] for r in rows3]
        mine = [gk(i, f) for i, f in items]
        same = all(m[0][0] == r[0] and m[1]["hit_max"] == r[2] for m, r in zip(mine, ref))
        counts = all(m[1]["n_tokens"] + m[1]["eos_found"] == r[1] and
                     m[1]["n_tokens"] == (r[1] - 1 if m[1]["eos_found"] else r[1]) for m, r in zip(mine, ref))
        flags = all(m[1]["hit_max"] == (not m[1]["eos_found"]) == (m[1]["n_tokens"] == cap) for m in mine)
        check(f"P4(b,f) parity with make_generate ({tag}): captions, hit_max, n_tokens(+EOS) and eos_found",
              same and counts and flags)
        return mine

    parity("registered EOS")
    tok2 = net.generation_config.eos_token_id
    enc = proc.apply_chat_template([[{"role": "user", "content": [{"type": "image", "image": Image.open(
        t / "img/0.png").convert("RGB")}, {"type": "text", "text": prompt}]}]], add_generation_prompt=True,
        tokenize=True, return_dict=True, return_tensors="pt", padding=True)
    with torch.no_grad():
        ids = net.generate(**enc, **greedy)[0, enc["input_ids"].shape[1]:].tolist()
    net.generation_config.eos_token_id = [3, ids[min(2, len(ids) - 1)]]
    mine = parity("a generated token added to the EOS set")
    check("P4(f) an EOS inside the cap was exercised", any(m[1]["eos_found"] for m in mine))
    net.generation_config.eos_token_id = tok2
    g320 = make_generate_kw(proc, net, prompt, {**greedy, "max_new_tokens": 2 * cap}, t / "img", image_sha)
    check("P4(g) the greedy longer-cap caption begins with the shorter-cap caption",
          all(g320(i, f)[0][0].startswith(g(i, f)[0][0]) for i, f in items))
    # (c) sampled, seeded, stopped after 3 of 6 (planned) and resumed equals uninterrupted
    sampled = {"max_new_tokens": cap, "do_sample": True, "temperature": 0.8, "top_p": 0.95, "top_k": 0,
               "num_return_sequences": 1, "num_beams": 1}
    gs = make_generate_kw(proc, net, prompt, sampled, t / "img", image_sha)
    rng = {"seed": lambda: torch.manual_seed(42), "get": lambda: torch.get_rng_state().numpy().tobytes(),
           "set": lambda b: torch.set_rng_state(torch.frombuffer(bytearray(b), dtype=torch.uint8))}
    where = {"machine_id": "m", "gpu": "cpu"}
    quiet = hv.quiet
    one, _, _ = decode_loop(items, image_sha, gs, t / "one.preds.json", "k", rng, where, None, False, log=quiet)
    r0, _, _ = decode_loop(items, image_sha, gs, t / "two.preds.json", "k", rng, where, 3, True, log=quiet)
    torch.manual_seed(999)
    two, segs, resumed = decode_loop(items, image_sha, gs, t / "two.preds.json", "k", rng, where, None, False,
                                     log=quiet)
    check("P4(c) sampled run stopped after 3 of 6 and resumed equals one pass (captions and RNG state)",
          r0 is None and resumed and [r["captions"] for r in one] == [r["captions"] for r in two]
          and one[-1]["rng_after"] == two[-1]["rng_after"])
    check("P4(c) two segments: images 1-3 planned_stop true, 4-6 finished; no unplanned stop",
          [(s["first_index"], s["last_index"], s["planned_stop"]) for s in segs] == [(1, 3, True), (4, 6, False)])
    # (d), (e)
    part = t / "two.preds.json.partial.jsonl"
    with part.open("a", encoding="utf-8") as fh:
        fh.write('{"image_id": "x", "capt')
    check("P4(d) a torn last partial line is dropped", repair_partial(part) == 6)
    try:
        dq.open_partial(part, "other")
        raise AssertionError("P4(e)")
    except SystemExit:
        out.append("P4(e) a partial file with another run key is refused")
    # (h), (i) output and provenance
    procs: list = []
    sys.addaudithook(lambda ev, args: procs.append(ev) if ev == "subprocess.Popen" else None)
    run = {"run_id": "af_aya_cv295-short-T08", "dataset": "cv295", "prompt_mode": "short", "temperature": 0.8,
           "sequences_per_image": 1}
    reg = {"prereg_id": "synthetic", "model": {"hub_id": "x/y", "revision": "0" * 40},
           "design_constants": {"sampling_seed": {"value": 42}}}
    info = {"generation_config": net.generation_config.to_diff_dict(), "packages": hv.packages(),
            "snapshot_SHA256SUMS": "s" * 64, "manifest_sha256": "m" * 64, "template_first": template_first(
                proc, prompt), "git_head": "job-input-head", "code_sums_sha256": "c" * 64, "record_sha256": "r" * 64,
            "segments": segs, "resumed": True}
    prov = af_provenance(reg, "p" * 64, run, sampled, prompt, len(items), info)
    check("P4(i) provenance holds every Section 5 field; git_head is the job input; no subprocess (git)",
          all(k in prov for k in PROV_FIELDS) and prov["git_head"] == "job-input-head" and not procs
          and prov["gpu"] == "cpu" and len(prov["segments"]) == 2)
    h = write_af_output(t / "out.preds.json", prov, two)
    check("P4(h) output with eos_found per image passes validate_af_output; sidecar equals the file",
          (t / "out.preds.json.sha256").read_text().split()[0] == h)
    d = json.loads((t / "out.preds.json").read_text(encoding="utf-8"))
    d.pop("eos_found")
    try:
        validate_af_output(json.dumps(d))
        raise AssertionError("P4(h) refuse")
    except SystemExit:
        out.append("P4(h) a record without eos_found is refused")
    try:
        import score_g2b  # noqa: F401  laptop / PC test tree only; not on a run host
        caps = score_g2b.read_captions(t / "out.preds.json")
        check("P4(h) read back by score_g2b.read_captions", caps == {r["image_id"]: r["captions"][0] for r in two})
    except ImportError:
        out.append("SKIP P4(h) read-back: score_g2b is not on this host (S7(g) covers it on the laptop side)")
    return out


# ------------------------------------------------------------------------------------------------ main
def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fetch")
    f.add_argument("--reg", type=Path, required=True)
    f.add_argument("--snapshot", type=Path, required=True)
    f.add_argument("--token-prompt", action="store_true")
    r = sub.add_parser("snapshot-record")
    r.add_argument("--reg", type=Path, required=True)
    r.add_argument("--snapshot", type=Path, required=True)
    r.add_argument("--source", choices=("reused", "fetched"), required=True)
    r.add_argument("--out", type=Path, required=True)
    c = sub.add_parser("check-snapshot")
    s = sub.add_parser("step")
    s.add_argument("--name", required=True)
    s.add_argument("--only", nargs="*")
    s.add_argument("--out-dir", type=Path, required=True)
    s.add_argument("--git-head", required=True)
    s.add_argument("--code-sums", type=Path, required=True)
    for p in (c, s):
        p.add_argument("--reg", type=Path, required=True)
        p.add_argument("--snapshot", type=Path, required=True)
        p.add_argument("--record", type=Path, required=True)
        p.add_argument("--record-sha256", required=True)
    q = sub.add_parser("list-steps")
    q.add_argument("--reg", type=Path, required=True)
    t = sub.add_parser("selftest")
    t.add_argument("--reg", type=Path)
    t.add_argument("--cpu", action="store_true")
    a = ap.parse_args()
    if a.cmd == "fetch":
        fetch_with_stdin_token(load_af_reg(a.reg), a.snapshot, a.token_prompt)
    elif a.cmd == "snapshot-record":
        snapshot_record(a.reg, a.snapshot, a.out, a.source)
    elif a.cmd == "check-snapshot":
        reg = load_af_reg(a.reg)
        v = check_snapshot_af(reg, dq.sha256_file(a.reg), a.snapshot, a.record, a.record_sha256)
        print(f"13 pinned files ok; binding (i)-(vi) ok; SHA256SUMS sha256 {v}")
    elif a.cmd == "list-steps":
        for st in load_af_reg(a.reg)["queue"]:
            print(st["step"], *st["runs"])
    elif a.cmd == "step":
        run_step(load_af_reg(a.reg), a.reg, a)
    else:
        sys.exit(selftest(a.reg, a.cpu))


if __name__ == "__main__":
    main()
