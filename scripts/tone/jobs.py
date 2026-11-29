"""Tone pilot GPU jobs (section 7) and the night runner. C06 re-read runner with a fixed batch per arm and
append-only resume, C13 B-OCR wrapper, and the job bodies J0-J9.

Every decode goes through the pinned decoder scripts/lb/decode_hf_vlm.py (sha e2de1881, loaded by path): its
load(), make_generate() and decode_slices(). A transformed image (D-HALF, phase, crop) enters only through HookProc,
which replaces the image of each message before the pinned processor sees it; V4's token mask enters only through
MaskNet, which adds one logits processor to net.generate. With no hook and no mask both are pass-through.

    python -I -B tone/run.py jobs night --n 1|2 --manifest M --stage S --repo R --out O
    python -I -B tone/run.py jobs run --job J [--backbone B] --manifest M --stage S --repo R --out O
    python -I -B tone/run.py jobs bocr-smoke --manifest M --out O        (B-OCR choice order, before any job)
    python -I -B tone/run.py jobs check-manifest --manifest M            (C15: refuses while any slot is unfilled)
    HF_HUB_OFFLINE=0 python -I -B tone/run.py jobs fetch --manifest M --stage S --repo R --out O   (network; token)
Exit codes of `run`: 0 done, 5 OOM_STOP, 6 SMOKE_FAIL (job type stopped before its first output), 7 LOC parse gate.
No answer or question text is printed; outputs hold ids, model answers and counts."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

from . import core, geom, mask, plan

DECODER_SHA = "e2de18811e2ffeb61ed72cb2399d41123e9a8f6ccd73a5ec35f778dcbe2f5ac4"
BN1 = ("manuscript/prereg/2026-10-19_b_n1_vi_leaderboard.json",
       "9ff02dc259258de1add426abd02131f2122e3476a81f9a076066ed6d74906134")
L1B_REG = ("prereg_l1b/l1b_registry.json", "cd210a7ca0f85b10c6f9ee95f8b737284f5029ef5f05c84d1ee760d18e7b96e3")
MAX_NEW = 48
H1_TILES = 13  # 12 tiles + a thumbnail on the 3468 x 4624 image
# CC-551: transformers 4.57.6's InternVLProcessor applies crop_to_patches True at call time over the snapshot's
# false, so I8's registered one 448 x 448 tile must be asked for at every F0-setting call.
I8_F0_EXTRA = {"crop_to_patches": False}
J4P_I8 = "J4p_internvl3_8b"  # I8's first pass F0' (CC-551): fresh, one tile, before the plan


def f0_extra(model: str) -> dict:
    """Call kwargs of a backbone at F0 settings: I8 one tile; Qwen and G4 none."""
    return dict(I8_F0_EXTRA) if model == plan.I8 else {}
LOC_GATE = (4, 5)  # LOC must parse a box for >= 80% of J0's 50 items
SPEED_N = 50
RC_OOM, RC_SMOKE, RC_LOC = 5, 6, 7
PKG = Path(__file__).resolve().parent


def utc() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _numpy_scalar(x):
    """json.dumps default (CC-555): called only for an object json cannot write. A numpy bool, integer or floating
    scalar becomes its exact Python value (.item()); anything else, an array included, still raises."""
    import numpy as np

    if isinstance(x, (np.bool_, np.integer, np.floating)):
        return x.item()
    raise TypeError(f"Object of type {type(x).__name__} is not JSON serializable")


def write_json(out: Path, body: dict) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.name + ".tmp")
    tmp.write_text(json.dumps(body, ensure_ascii=False, indent=1, sort_keys=True, default=_numpy_scalar) + "\n",
                   encoding="utf-8")
    tmp.replace(out)
    Path(str(out) + ".sha256").write_text(f"{core.sha(out)}  {out.name}\n", encoding="utf-8")


def record(out: Path, job: str, status: str, **kw) -> None:
    write_json(out / "records" / f"{job}.json", {"job": job, "status": status, "utc": utc(), **kw})


def code_shas() -> dict:
    return {p.name: core.sha(p) for p in sorted(PKG.glob("*.py"))}


# ------------------------------------------------------------------------------------------------ proxies (C06)
class HookProc:
    """Pass-through processor; hooks[k](image) replaces the image of message k; extra adds call kwargs (H1)."""

    def __init__(self, proc, extra: dict | None = None):
        self._p, self.hooks, self.extra = proc, None, dict(extra or {})

    def __getattr__(self, k):
        return getattr(self._p, k)

    def apply_chat_template(self, msgs, **kw):
        if self.hooks is not None:
            msgs = [[{**m, "content": [({**c, "image": h(c["image"])} if c.get("type") == "image" else c)
                                       for c in m["content"]]} for m in conv] for conv, h in zip(msgs, self.hooks,
                                                                                                 strict=True)]
        return self._p.apply_chat_template(msgs, **kw, **self.extra)


class MaskNet:
    """Pass-through model; make_lp(prompt_len) -> a logits processor added to generate (V4)."""

    def __init__(self, net):
        self._n, self.make_lp = net, None

    def __getattr__(self, k):
        return getattr(self._n, k)

    def generate(self, **kw):
        if self.make_lp is not None:
            from transformers import LogitsProcessorList

            kw["logits_processor"] = LogitsProcessorList([self.make_lp(kw["input_ids"].shape[1])])
        return self._n.generate(**kw)


def make_gen(D, proc, net, n_new: int, folder: Path, extra: dict | None = None):
    """generate(sl, texts, hooks=None, make_lp=None) over the pinned make_generate."""
    hp, mn = HookProc(proc, extra), MaskNet(net)
    base = D.make_generate(hp, mn, "", n_new, folder)

    def gen(sl, texts, hooks=None, make_lp=None):
        hp.hooks, mn.make_lp = hooks, make_lp  # set on every call, so a call without hooks never inherits them
        return base(sl, texts=texts)

    gen.proc, gen.net = hp, net
    return gen


# ------------------------------------------------------------------------------------------------ context
def load_by_path(name: str, path: Path, pin: str):
    if core.sha(path) != pin:
        raise SystemExit(f"{path.name}: sha256 differs from its pin")
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


class Ctx:
    def __init__(self, manifest: Path, stage: Path, repo: Path, out: Path):
        self.mpath, self.m = manifest, plan.load_manifest(manifest)
        self.stage, self.repo, self.out = stage, repo, out
        self.l1a, self.l1b = core.registered(stage)
        self.ids, self.img_of, self.file_of = core.dev_ids(stage)
        self.rows = {str(json.loads(x)["qa_id"]): json.loads(x)
                     for x in (stage / "data/questions.jsonl").read_text(encoding="utf-8").splitlines()}
        self.sizes = core.header_sizes(stage)
        self.third = plan.third_backbone(self.m)
        self._D = self._cur = None

    @property
    def D(self):
        if self._D is None:
            self._D = load_by_path("decode_hf_vlm", self.repo / "scripts/lb/decode_hf_vlm.py", DECODER_SHA)
        return self._D

    def item(self, q: str) -> tuple[str, str, str]:
        r = self.rows[q]
        return q, f"images/{r['file']}", r["image_sha256"]

    def items(self, ids) -> list[tuple]:
        return [self.item(q) for q in ids]

    def question(self, q: str) -> str:
        return self.rows[q]["question"]

    def spec(self, model: str) -> dict:
        if model == plan.G4:
            if not plan.g4_cleared(self.m):
                raise SystemExit("G4 refused: GATES G3_gemma or its four hashes are not filled")
            reg = json.loads(_pinned(self.stage / L1B_REG[0], L1B_REG[1]))["models"][model]
            for f, h in self.m["g4"]["hashes"].items():
                reg["files"][f]["hash"] = h
            return reg
        return json.loads(_pinned(self.repo / BN1[0], BN1[1]))["models"][model]

    def load(self, model: str):
        """Pinned packages, every snapshot file against its registry hash (C15), then the pinned loader."""
        D = self.D
        venv = json.loads(_pinned(self.repo / BN1[0], BN1[1]))["venv"]["packages"]
        if D.packages() != venv:
            raise SystemExit(f"packages {D.packages()} differ from the registry venv")
        m = self.spec(model)
        snap = Path(self.m["g4"]["snapshot"] if model == plan.G4 else self.m["snapshots"][model])
        D.check_snapshot(m, snap)
        proc, net = D.load(m, snap, "cuda:0")
        return m, proc, net

    def env(self) -> dict:
        """Library versions, GPU and CUDA of this process (recorded in every output)."""
        import torch

        return {"packages": self.D.packages(), "gpu": torch.cuda.get_device_name(0), "cuda": torch.version.cuda}

    def rule(self, model: str):
        """The processor size rule of a backbone as verified on the loaded processor in J0 (processor_rule)."""
        rules = json.loads((self.out / "J0" / "j0.json").read_text(encoding="utf-8"))["rules"]
        if model not in rules:
            raise SystemExit(f"{model}: no processor rule verified in J0")
        return geom.resized_fn(model, rules[model] or None)

    def model(self, model: str):
        """The loaded (spec, proc, net) of one backbone; switching backbones frees the previous one first, so a
        process never holds two models on the 24 GB card."""
        if self._cur is not None and self._cur[0] == model:
            return self._cur[1:]
        if self._cur is not None:
            import gc

            import torch

            self._cur = None
            gc.collect()
            torch.cuda.empty_cache()
        self._cur = (model, *self.load(model))
        return self._cur[1:]

    def stored(self, model: str) -> dict[str, str]:
        if model == plan.G4:
            return json.loads((self.out / "J1" / "j1_gemma3_4b.preds.json").read_text(encoding="utf-8"))["predictions"]
        if model == plan.I8:  # CC-551: the stored L1-a I8 pass was tiled; I8's first pass is F0' (J4')
            if plan.stopped_status(self.out, J4P_I8) != "DONE":
                raise SystemExit(f"{plan.I8}: its first pass F0' ({J4P_I8}) is not DONE")
            p = self.out / J4P_I8 / f"j4p_f0prime_{plan.I8}.preds.json"
            return json.loads(p.read_text(encoding="utf-8"))["predictions"]
        return core.stored_preds(self.stage, model)

    def eligible(self, model: str) -> list[str]:
        a = self.stored(model)
        return [q for q in self.ids if core.eligible(self.l1a, self.l1b, a[q])]

    def pil_size(self, q: str) -> tuple[int, int]:
        h, w = self.sizes[self.file_of[q]]
        return h, w


def _pinned(path: Path, pin: str) -> str:
    if core.sha(path) != pin:
        raise SystemExit(f"{path.name}: sha256 differs from its pin")
    return path.read_text(encoding="utf-8")


# ------------------------------------------------------------------------------------------------ C06 runner
def decode(ctx: Ctx, gen, model: str, spec: dict, run_id: str, items: list, batch: int, prompt: str,
           hooks=None, make_lp=None, job: str = "", n_new: int = MAX_NEW) -> dict:
    """One registered arm: fixed slices at the arm's batch, resumable (decode_hf_vlm.decode_slices, same run key),
    written once with its sha256 sidecar. hooks(q) -> image hook of item q."""
    if batch != expected_batch(job, model):
        raise SystemExit(f"{run_id}: batch {batch} is not the registered batch of {job}")
    D, out = ctx.D, ctx.out / job / f"{run_id}.preds.json"
    texts = lambda sl: [prompt.format(q=ctx.question(q)) for q, _f, _h in sl]
    g = lambda sl: gen(sl, texts(sl), hooks=[hooks(q) for q, _f, _h in sl] if hooks else None,
                       make_lp=make_lp(sl) if make_lp else None)
    kw = {"max_new_tokens": n_new, "do_sample": False, "num_beams": 1}
    key = D.run_key(core.sha(ctx.mpath), {"run_id": run_id, "code": code_shas()}, spec, kw, prompt, items)
    started = utc()
    out.parent.mkdir(parents=True, exist_ok=True)
    res = D.decode_slices(items, batch, g, Path(str(out) + ".partial.jsonl"), key, log=lambda *a, **k: None)
    body = {"schema": "vsps.tone_decode.v1", "run_id": run_id, "job": job, "model": model, "batch": batch,
            "hub_id": spec.get("hub_id"), "revision": spec.get("revision"), "manifest_sha256": core.sha(ctx.mpath),
            "prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest(), "code_sha256": code_shas(),
            "generate_kwargs": kw, "started_utc": started, "finished_utc": utc(), "n": len(res), "env": ctx.env(),
            "generation_config": gen.net.generation_config.to_diff_dict(),
            "processor_kwargs": spec.get("processor_kwargs"), "processor_extra": gen.proc.extra,
            "ids": [r["image_id"] for r in res], "predictions": {r["image_id"]: r["caption"] for r in res},
            "hit_max": {r["image_id"]: r["hit_max"] for r in res}}
    write_json(out, body)
    return body


def expected_batch(job: str, model: str) -> int:
    j = job.split("_")[0]
    if j in ("J4", "J4p", "J7", "J0det"):
        return plan.F0_BATCH[model]
    if j == "R00":
        return 4
    return plan.JOB_BATCH[j]


# ------------------------------------------------------------------------------------------------ hooks
def dhalf_hook(model: str, resample: str):
    def h(img):
        hh, ww = geom.half_target(model, img.height, img.width)
        return img.resize((ww, hh), geom.pil_resample(resample))
    return h


def phase_hook(dx: int, dy: int, mode: str):
    def h(img):
        hw = (img.height, img.width)
        px, py = geom.phase_px(dx, dy, hw, geom.smart_resize(*hw))
        return geom.phase_shift(img, px, py, mode)
    return h


def crop_hook(box, rule, resample: str, scale: bool = True):
    def h(img):
        c = geom.make_crop(img, box, rule, resample, scale)
        if c is None:
            raise SystemExit("a crop item without a usable box reached the decoder")
        return c
    return h


def boxes(ctx: Ctx) -> dict:
    """LOC boxes in original pixels from J2's raw outputs (None = no box)."""
    raw = json.loads((ctx.out / "J2" / "j2_loc.preds.json").read_text(encoding="utf-8"))["predictions"]
    L = ctx.m["loc"]
    out = {}
    for q, t in raw.items():
        hw = ctx.pil_size(q)
        out[q] = None if min(hw) <= 0 else geom.loc_box(t, L["coord_convention"], L["multi_box_rule"], hw,
                                                        geom.smart_resize(*hw))
    return out


# ------------------------------------------------------------------------------------------------ jobs
def loc_prompt(ctx: Ctx) -> str:
    L = ctx.m["loc"]
    if hashlib.sha256(L["prompt_text"].encode()).hexdigest() != L["prompt_sha256"] or L["prompt_text"].count("{q}") != 1:
        raise SystemExit("LOC prompt text differs from its sha256 or has no single {q} slot")
    return L["prompt_text"]


def j_decode_full(ctx, job, model, run_id, ids, hooks=None, extra=None):
    spec, proc, net = ctx.model(model)
    gen = make_gen(ctx.D, proc, net, MAX_NEW, ctx.stage, f0_extra(model) if extra is None else extra)
    return decode(ctx, gen, model, spec, run_id, ctx.items(ids), expected_batch(job, model), ctx.l1a.PROMPT,
                  hooks=hooks, job=job)


def job_j1(ctx):
    return j_decode_full(ctx, "J1", plan.G4, "j1_gemma3_4b", ctx.ids)


def job_j2(ctx):
    spec, proc, net = ctx.model(plan.Q7)
    n = int(ctx.m["loc"]["max_new_tokens"])
    gen = make_gen(ctx.D, proc, net, n, ctx.stage)
    return decode(ctx, gen, plan.Q7, spec, "j2_loc", ctx.items(ctx.ids), 1, loc_prompt(ctx), job="J2", n_new=n)


def job_j4(ctx):
    r = ctx.m["image_ops"]["dhalf_resample"]
    for b in (plan.Q7, plan.I8):
        j_decode_full(ctx, "J4", b, f"j4_dhalf_{b}", ctx.ids, hooks=lambda q, b=b: dhalf_hook(b, r))


def job_j4p(ctx, b):
    return j_decode_full(ctx, f"J4p_{b}", b, f"j4p_f0prime_{b}", ctx.ids)


def crop_items(ctx, model, bx):
    """Eligible items with a box whose scaled crop passes the size rule with O-09's pilot rule (no side below the
    factor); the others keep a (image_ops.unusable_crop) and are counted by the read."""
    if ctx.m["image_ops"]["unusable_crop"] != "keep a, counted":
        raise SystemExit(f"image_ops.unusable_crop {ctx.m['image_ops']['unusable_crop']!r} not implemented")
    rs = ctx.rule(model)
    return [q for q in ctx.eligible(model) if bx.get(q) is not None and geom.crop_usable(bx[q], ctx.pil_size(q), rs)]


def job_j5(ctx, backbones):
    bx, r = boxes(ctx), ctx.m["image_ops"]["crop_resample"]
    smoke = json.loads((ctx.out / "J0" / "j0.json").read_text(encoding="utf-8"))["smoke"]
    for b in backbones:
        if b == plan.G4 and plan.stopped_status(ctx.out, "J1") != "DONE":
            continue  # no G4 first pass: G4's arms are NOT_ASSESSABLE
        if smoke.get(f"J5_{b}") != "ok":
            record(ctx.out, f"J5_{b}", "SMOKE_FAIL", smoke=smoke.get(f"J5_{b}"))
            continue  # this backbone's V1 arm is NOT_ASSESSABLE; the other backbones still run
        ids, rs = crop_items(ctx, b, bx), ctx.rule(b)
        j_decode_full(ctx, "J5", b, f"j5_v1_{b}", ids, hooks=lambda q, rs=rs: crop_hook(bx[q], rs, r))


def h1_items(ctx) -> list[str]:
    """Eligible I8 items whose vertical factor 448 / H is below 1 (header sizes; a 0 x 0 header is left out)."""
    return [q for q in ctx.eligible(plan.I8) if ctx.pil_size(q)[0] > geom.I8_TILE]


H1_EXTRA = {"crop_to_patches": True, "max_patches": 12}


def job_j6(ctx, ids):
    return j_decode_full(ctx, "J6", plan.I8, "j6_h1", ids, extra=H1_EXTRA)


def job_j7(ctx):
    mode = ctx.m["image_ops"]["phase_pad_mode"]
    for name in ("P70", "P07", "P77", "G28"):
        dx, dy = geom.PHASES[name]
        j_decode_full(ctx, "J7", plan.Q7, f"j7_{name}", ctx.ids, hooks=lambda q, dx=dx, dy=dy: phase_hook(dx, dy, mode))
    d = ctx.m["draws"]
    sl = plan.r00_slices(ctx.ids, 4, 250, core.SEED_DRAW, d["r00_method"])
    j_decode_full(ctx, "R00", plan.Q7, "j7_R00", [q for s in sl for q in s])


def job_j7p(ctx):
    mode, ids = ctx.m["image_ops"]["phase_pad_mode"], ctx.eligible(plan.Q7)
    for name in ("P00", "P70", "P07", "P77", "G28"):
        dx, dy = geom.PHASES[name]
        j_decode_full(ctx, "J7p", plan.Q7, f"j7p_{name}", ids, hooks=lambda q, dx=dx, dy=dy: phase_hook(dx, dy, mode))
    d = ctx.m["draws"]
    if d["r00_batch1_items"] != "r00_method over Q7's eligible items, k = 1000":
        raise SystemExit(f"draws.r00_batch1_items {d['r00_batch1_items']!r} not implemented")
    pick = plan.draw(len(ids), 1000, core.SEED_DRAW, d["r00_method"])
    j_decode_full(ctx, "J7p", plan.Q7, "j7p_R00", [ids[i] for i in pick])


def job_j8(ctx):
    spec, proc, net = ctx.model(plan.Q7)
    gen = make_gen(ctx.D, proc, net, MAX_NEW, ctx.stage)
    tb = mask.token_bytes(proc.tokenizer)
    mask.check_round_trip(proc.tokenizer, tb, [ctx.stored(plan.Q7)[q] for q in ctx.ids[:200]])
    trie, a = mask.vocab_trie(tb), ctx.stored(plan.Q7)
    eos = net.generation_config.eos_token_id
    eos = set(eos if isinstance(eos, list) else [eos])
    bx, r = boxes(ctx), ctx.m["image_ops"]["crop_resample"]
    ids = crop_items(ctx, plan.Q7, bx)
    lp = lambda sl: (lambda p: mask.LAMask([mask.segments(ctx.l1a, ctx.l1b, a[q]) for q, _f, _h in sl], tb, trie,
                                           eos, p))
    rs = ctx.rule(plan.Q7)
    return decode(ctx, gen, plan.Q7, spec, "j8_v4", ctx.items(ids), 1, ctx.l1a.PROMPT,
                  hooks=lambda q: crop_hook(bx[q], rs, r), make_lp=lp, job="J8")


# ------------------------------------------------------------------------------------------------ C13 B-OCR
def die_with_parent():
    """preexec_fn for the B-OCR adapter child: SIGKILL when the job process dies (CC-548 R5). A cap stop kills only
    the job process (run_job's timeout), so without it the adapter would run on, holding the GPU, under the next job.
    prctl is looked up here, in the parent; the forked child only calls it (no import or lookup after the fork)."""
    import ctypes

    prctl = ctypes.CDLL(None, use_errno=True).prctl
    return lambda: prctl(1, 9)  # PR_SET_PDEATHSIG = 1, SIGKILL = 9


def bocr_call(spec: dict, tasks: dict, work: Path) -> dict:
    """Run the pinned B-OCR adapter in its OWN venv (spec: python, path, sha256), so the decode venv keeps its frozen
    packages. Contract: <python> -I -B <adapter> TASKS.json OUT.json, TASKS = {"words": [image paths],
    "read": {key: image path}}, OUT = {"words": {path: [[quad, text], ...]}, "read": {key: text}}."""
    ad = Path(spec["path"])
    if core.sha(ad) != spec["sha256"]:
        raise SystemExit(f"{ad.name}: B-OCR adapter sha256 differs from the manifest")
    work.mkdir(parents=True, exist_ok=True)
    t, o = work / "bocr_tasks.json", work / "bocr_out.json"
    t.write_text(json.dumps(tasks), encoding="utf-8")
    o.unlink(missing_ok=True)
    subprocess.run([spec["python"], "-I", "-B", str(ad), str(t), str(o)], check=True,
                   env={**os.environ, "HF_HUB_OFFLINE": "1"}, preexec_fn=die_with_parent())
    res = json.loads(o.read_text(encoding="utf-8"))
    if set(res.get("words", {})) != set(tasks.get("words", [])) or set(res.get("read", {})) != set(tasks.get("read", {})):
        raise SystemExit("B-OCR adapter output does not answer every task")
    return res


def bocr_lock(l1a, a: str, read: str, distinct: str) -> str:
    """B-OCR's reading of the crop through SPAN-LOCK against a."""
    return core.span_lock(l1a, a, read, distinct)


def matched_height(l1a, a: str, words: list, rule: str) -> float | None:
    """Line height (axis-aligned) of the B-OCR word box whose skeleton equals K(a); rule for several matches is the
    manifest's slot (none | first)."""
    ka = core.skel(l1a, a)
    hit = [w for w in words if core.skel(l1a, w[1]) == ka and ka]
    if not hit or (len(hit) > 1 and rule == "none"):
        return None
    if len(hit) > 1 and rule != "first":
        raise SystemExit(f"height multi-match rule {rule!r} not registered")
    ys = [p[1] for p in hit[0][0]]
    return max(ys) - min(ys)


def bocr_tasks(ctx, ids, bx, work: Path) -> tuple[dict, dict]:
    """Word boxes on the images of ids, and the padded crop of each id's box written as PNG (lossless) for read."""
    from PIL import Image

    if ctx.m["bocr"]["crop_scale"] != "s = 1":
        raise SystemExit(f"bocr.crop_scale {ctx.m['bocr']['crop_scale']!r} not implemented")
    files = sorted({ctx.file_of[q] for q in ids}, key=lambda f: int(f[:-4]))
    (work / "crops").mkdir(parents=True, exist_ok=True)
    read, key_of = {}, {}
    for q in ids:
        if bx.get(q) is None:
            continue
        img = Image.open(ctx.stage / "images" / ctx.file_of[q]).convert("RGB")
        c = geom.make_crop(img, bx[q], None, ctx.m["image_ops"]["crop_resample"], scale=False)
        if c is not None:
            c.save(work / "crops" / f"{q}.png")
            read[q] = str(work / "crops" / f"{q}.png")
    words = [str(ctx.stage / "images" / f) for f in files]
    key_of.update({str(ctx.stage / "images" / f): f for f in files})
    return {"words": words, "read": read}, key_of


def job_j3(ctx):
    bx = boxes(ctx)
    work = ctx.out / "J3" / "work"
    tasks, key_of = bocr_tasks(ctx, ctx.ids, bx, work)
    res = bocr_call(ctx.m["bocr"]["adapter"], tasks, work)
    shutil.rmtree(work / "crops")
    write_json(ctx.out / "J3" / "j3_bocr.json", {"schema": "vsps.tone_bocr.v1", "choice": ctx.m["bocr"]["choice"],
                                                 "pin": ctx.m["bocr"]["pin"],
                                                 "words": {key_of[k]: v for k, v in res["words"].items()},
                                                 "crops": res["read"], "finished_utc": utc()})


def bocr_smoke(m: dict, out: Path) -> None:
    """Fixed order of B05: each candidate adapter (its own venv) reads a synthetic rendered Vietnamese line; the
    result per candidate is recorded. The operator fills bocr.choice by B05's rule; nothing here chooses."""
    from PIL import Image, ImageDraw, ImageFont

    plan.check_manifest(m, ["bocr-smoke"])
    b = m["bocr_smoke"]
    work = out / "bocr_smoke"
    work.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (900, 90), "white")
    ImageDraw.Draw(img).text((10, 15), b["smoke_text"], fill="black", font=ImageFont.truetype(b["smoke_font"], 48))
    img.save(work / "line.png")
    res = []
    for cand in b["candidates"]:
        try:
            got = bocr_call(cand, {"words": [], "read": {"line": str(work / "line.png")}}, work)["read"]["line"]
            res.append({"name": cand["name"], "runs": True, "read_equals_line": got == b["smoke_text"]})
        except (Exception, SystemExit) as e:  # noqa: BLE001  a failing candidate is recorded, the next one is tried
            res.append({"name": cand["name"], "runs": False, "error": type(e).__name__})
    write_json(out / "records" / "bocr_smoke.json", {"order": [c["name"] for c in b["candidates"]], "results": res})


# ------------------------------------------------------------------------------------------------ J0
def processor_checks(ctx: Ctx) -> dict:
    """C17 + host checks before any GPU output: smart_resize equals the pinned processor's function on every header
    size; header sizes equal the image files' sizes."""
    from PIL import Image
    from transformers.models.qwen2_vl import image_processing_qwen2_vl as qp

    sizes = [hw for hw in ctx.sizes.values() if min(hw) > 0]
    ref = [hw for hw in sizes if geom._size(geom.smart_resize, *hw) is None]
    half = [geom.half_target(plan.Q7, *hw) for hw in sizes if hw not in ref]
    ref += [hw for hw in half if geom._size(geom.smart_resize, *hw) is None]
    if ref:  # check_smart_resize counts "both refuse" as equal; a refused staged size would crash J4 or boxes()
        raise SystemExit(f"Q7's processor refuses {len(ref)} staged header size(s) or half target(s), e.g. {ref[:3]}")
    n = geom.check_smart_resize(qp.smart_resize, sizes + half, factor=28, min_pixels=geom.QWEN_MINP,
                                max_pixels=geom.QWEN_MAXP)
    bad = [f for f, hw in ctx.sizes.items() if min(hw) > 0 and Image.open(ctx.stage / "images" / f).size[::-1] != hw]
    if bad:
        raise SystemExit(f"{len(bad)} image(s) differ from their header size")
    return {"smart_resize_sizes_checked": n, "header_sizes_equal_files": len(sizes)}


def grid_check(gen, model: str, img) -> None:
    """The loaded processor's own grid on img equals geom's rule (Qwen: image_grid_thw x 14; I8: one tile)."""
    enc = gen.proc._p.apply_chat_template([[{"role": "user", "content": [{"type": "image", "image": img},
                                                                         {"type": "text", "text": "x"}]}]],
                                          add_generation_prompt=True, tokenize=True, return_dict=True,
                                          return_tensors="pt", **gen.proc.extra)
    if model in (plan.Q7,):
        t = enc["image_grid_thw"][0].tolist()
        if (t[1] * 14, t[2] * 14) != geom.smart_resize(img.height, img.width):
            raise SystemExit(f"{model}: processor grid {t} differs from smart_resize")
    elif model == plan.I8:
        want = H1_TILES if gen.proc.extra.get("crop_to_patches") else 1
        if enc["pixel_values"].shape[0] != want:
            raise SystemExit(f"{model}: {enc['pixel_values'].shape[0]} tiles, registered {want}")


PROBE_SIZES = ((28, 28), (27, 100), (100, 27), (20, 300), (40, 40), (56, 400), (300, 400), (512, 512), (700, 1000),
               (1000, 700), (2000, 3000), (4624, 3468), (30, 6100), (6100, 30))


def processor_rule(gen, model: str) -> dict:
    """The size rule of the loaded processor: Qwen family = smart_resize with (patch x merge, min_pixels,
    max_pixels) read from the loaded image processor; I8 / G4 = one fixed view. Verified on PROBE_SIZES against the
    processor's own output (refusals included); refuses on any mismatch."""
    from PIL import Image

    ip = gen.proc._p.image_processor
    cfg = {}
    if model in (plan.Q7, plan.Q3):
        vals = {k: getattr(ip, k, None) for k in ("patch_size", "merge_size", "min_pixels", "max_pixels")}
        if None in vals.values():
            raise SystemExit(f"{model}: image processor lacks {[k for k, v in vals.items() if v is None]}")
        cfg = {"factor": vals["patch_size"] * vals["merge_size"], "min_pixels": vals["min_pixels"],
               "max_pixels": vals["max_pixels"], "patch": vals["patch_size"]}
    rule = geom.resized_fn(model, cfg or None, pilot=False)  # the processor's own rule; O-09 is the pilot's (CC-550)
    bad = []
    for h, w in PROBE_SIZES:
        try:
            o = ip(images=[Image.new("RGB", (w, h), (128, 128, 128))], return_tensors="pt", **gen.proc.extra)
            got = (tuple(int(x) * cfg["patch"] for x in o["image_grid_thw"][0].tolist()[1:]) if cfg
                   else tuple(int(x) for x in o["pixel_values"].shape[-2:]))
        except Exception:  # noqa: BLE001  the processor refuses this size
            got = "refused"
        want = geom._size(rule, h, w) or "refused"
        if got != (want if want == "refused" else tuple(want)):
            bad.append(((h, w), got, want))
    if bad:
        raise SystemExit(f"{model}: processor size rule differs from geom on {bad[:3]}")
    return cfg


LOC_SYN_HW, LOC_SYN_WORD, LOC_SYN_XY = (1400, 2800), "CHỢ BẾN THÀNH", (1500, 900)


def loc_convention_check(ctx, lg) -> dict:
    """CC-546: one synthetic 1400 x 2800 image (Q7's processor resizes it to 700 x 1428) with one rendered line at a
    known box; LOC's box, mapped by the manifest's convention, must overlap it with IoU >= 0.5. Reads no dev data."""
    from PIL import Image, ImageDraw, ImageFont

    img = Image.new("RGB", LOC_SYN_HW[::-1], "white")
    d = ImageDraw.Draw(img)
    font = ImageFont.truetype(ctx.m["bocr_smoke"]["smoke_font"], 120)
    d.text(LOC_SYN_XY, LOC_SYN_WORD, fill="black", font=font)
    truth = d.textbbox(LOC_SYN_XY, LOC_SYN_WORD, font=font)
    try:
        t = lg([ctx.item(ctx.ids[0])], [loc_prompt(ctx).format(q="Tên của chợ là gì?")], hooks=[lambda _im: img])[0][0]
    except Exception as e:  # noqa: BLE001  any failure fails the check (fail-closed)
        return {"iou": None, "error": type(e).__name__}
    L = ctx.m["loc"]
    b = geom.loc_box(t, L["coord_convention"], L["multi_box_rule"], LOC_SYN_HW, geom.smart_resize(*LOC_SYN_HW))
    if b is None:
        return {"iou": None, "box": None, "truth": list(truth)}
    ix = max(0, min(b[2], truth[2]) - max(b[0], truth[0])) * max(0, min(b[3], truth[3]) - max(b[1], truth[1]))
    un = (b[2] - b[0]) * (b[3] - b[1]) + (truth[2] - truth[0]) * (truth[3] - truth[1]) - ix
    return {"iou": ix / un, "box": [round(x) for x in b], "truth": list(truth)}


def free_cuda() -> None:
    """Release the CUDA cache after a failed smoke, so fragmentation cannot fail a later smoke of the same model."""
    import gc

    import torch

    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()


def is_oom(e: BaseException) -> bool:
    import torch

    return isinstance(e, torch.cuda.OutOfMemoryError)


def job_j0(ctx: Ctx) -> None:
    """Processor checks, then per backbone: its verified size rule, smokes at full size on the longest input at each
    job's registered batch, 50 items per job type for speed, and the 600-item determinism checks on Q7 (batch 4) and
    I8 (batch 2). The B-OCR smoke and speed run in B-OCR's own venv."""
    from PIL import Image

    rec = {"checks": processor_checks(ctx), "smoke": {}, "speed_s": {}, "det": {}, "rules": {}}
    big = max((f for f, hw in ctx.sizes.items()), key=lambda f: ctx.sizes[f][0] * ctx.sizes[f][1])
    q_big = next(q for q in ctx.ids if ctx.file_of[q] == big)
    q_long = max(ctx.ids, key=lambda q: len(ctx.question(q)))
    img_big = Image.open(ctx.stage / "images" / big).convert("RGB")
    whole = (0, 0, img_big.width, img_big.height)
    cr, dr, pm = (ctx.m["image_ops"][k] for k in ("crop_resample", "dhalf_resample", "phase_pad_mode"))
    P = ctx.l1a.PROMPT

    def smoke(name, gen, n, prompt, hook=None, make_lp=None):
        sl = [ctx.item(q_big)] * n
        try:
            gen(sl, [prompt.format(q=ctx.question(q_long))] * n, hooks=[hook] * n if hook else None,
                make_lp=make_lp(sl) if make_lp else None)
            rec["smoke"][name] = "ok"
            return
        except BaseException as e:  # noqa: BLE001  OOM or any error: this job type stops before its output
            rec["smoke"][name] = "OOM" if is_oom(e) else f"FAIL {type(e).__name__}"
        free_cuda()  # CC-546 W9: after the failed call's frames are released, before the next smoke

    def speed(name, gen, ids, batch, prompt, hooks=None):
        if rec["smoke"].get(name) != "ok":  # CC-552: a failed smoke stops its job type (section 7): no speed, no raise
            return
        t0 = time.time()
        try:
            for s in plan.slices(ctx.items(ids[:SPEED_N]), batch):
                gen(s, [prompt.format(q=ctx.question(q)) for q, _f, _h in s],
                    hooks=[hooks(q) for q, _f, _h in s] if hooks else None)
        except BaseException as e:  # noqa: BLE001  CC-552: OOM after a passed smoke = that job type NOT_ASSESSABLE
            if not is_oom(e):
                raise
            rec["smoke"][name] = "OOM in J0 speed"
            free_cuda()
            return
        rec["speed_s"][name] = (time.time() - t0) / max(1, min(SPEED_N, len(ids)))

    try:  # B-OCR (J3) smoke on the largest image and its whole-image crop, then speed on 50 images and crops
        t0, work = time.time(), ctx.out / "J0" / "bocr"
        whole_box = {q_big: whole}
        bocr_call(ctx.m["bocr"]["adapter"], bocr_tasks(ctx, [q_big], whole_box, work)[0], work)
        rec["smoke"]["J3"] = "ok"
        t0 = time.time()
        ids50 = ctx.ids[:SPEED_N]
        bocr_call(ctx.m["bocr"]["adapter"], bocr_tasks(ctx, ids50, {q: (0, 0, *ctx.pil_size(q)[::-1]) for q in ids50},
                                                       work)[0], work)
        rec["speed_s"]["J3"] = (time.time() - t0) / SPEED_N
    except (Exception, SystemExit) as e:  # noqa: BLE001  B-OCR smoke failure stops J3 only
        rec["smoke"]["J3"] = f"FAIL {type(e).__name__}"
    boxes50 = {}
    for model in dict.fromkeys([plan.Q7, plan.I8, ctx.third]):
        spec, proc, net = ctx.model(model)
        gen = make_gen(ctx.D, proc, net, MAX_NEW, ctx.stage, f0_extra(model))
        try:
            rec["rules"][model] = processor_rule(gen, model)
        except SystemExit:
            if model == plan.Q7:
                raise  # D-HALF, LOC and the phases all use Q7's frame: the run stops
            rec["smoke"][f"J5_{model}"] = "FAIL processor size rule"
        if model == plan.Q7 and rec["rules"][model] != {"factor": geom.QWEN_FACTOR, "min_pixels": geom.QWEN_MINP,
                                                        "max_pixels": geom.QWEN_MAXP, "patch": 14}:
            raise SystemExit(f"Q7's loaded processor rule {rec['rules'][model]} is not L1-a's budget")
        rule = geom.resized_fn(model, rec["rules"].get(model) or None)
        if model in (plan.Q7, plan.I8):
            grid_check(gen, model, img_big)
            smoke(f"J4_{model}", gen, plan.F0_BATCH[model], P, hook=dhalf_hook(model, dr))
            res = getattr(gen.proc._p.image_processor, "resample", None)
            if res is None or int(res) != int(geom.pil_resample(dr)):
                rec["smoke"][f"J4_{model}"] = "FAIL the processor's own resample differs from image_ops.dhalf_resample"
            smoke(f"J4p_{model}", gen, plan.F0_BATCH[model], P)
        if model == plan.G4:
            smoke("J1", gen, 8, P)
            speed("J1", gen, ctx.ids, 8, P)
        if model in rec["rules"]:
            smoke(f"J5_{model}", gen, 1, P, hook=crop_hook(whole, rule, cr))
        if model == plan.Q7:
            smoke("J7", gen, 4, P, hook=phase_hook(28, 28, pm))
            smoke("J7p", gen, 1, P, hook=phase_hook(7, 7, pm))
            lg = make_gen(ctx.D, proc, net, int(ctx.m["loc"]["max_new_tokens"]), ctx.stage)
            smoke("J2", lg, 1, loc_prompt(ctx))
            if rec["smoke"]["J2"] == "ok":  # CC-552: LOC's convention check only after a passed smoke
                rec["loc_convention"] = loc_convention_check(ctx, lg)
                if rec["loc_convention"]["iou"] is None or rec["loc_convention"]["iou"] < 0.5:
                    rec["smoke"]["J2"] = f"FAIL LOC convention check {rec['loc_convention']}"
            tb = mask.token_bytes(proc.tokenizer)
            a = ctx.stored(plan.Q7)
            mask.check_round_trip(proc.tokenizer, tb, [a[q] for q in ctx.ids[:200]])
            a_long = max(ctx.eligible(plan.Q7), key=lambda q: len(a[q]))
            trie = mask.vocab_trie(tb)
            eos = net.generation_config.eos_token_id
            eos = set(eos if isinstance(eos, list) else [eos])
            smoke("J8", gen, 1, P, hook=crop_hook(whole, rule, cr),
                  make_lp=lambda sl: (lambda p: mask.LAMask([mask.segments(ctx.l1a, ctx.l1b, a[a_long])], tb, trie,
                                                            eos, p)))
            if rec["smoke"]["J2"] == "ok":  # CC-552: LOC speed and parse gate only when J2 can run (else J2 stops)
                t0 = time.time()
                raw = {}
                for s in plan.slices(ctx.items(ctx.ids[:SPEED_N]), 1):
                    raw.update({q: r[0] for (q, _f, _h), r in zip(s, lg(s, [loc_prompt(ctx).format(q=ctx.question(q))
                                                                            for q, _f, _h in s]))})
                rec["speed_s"]["J2"] = (time.time() - t0) / SPEED_N
                L = ctx.m["loc"]
                got = {q: geom.loc_box(t, L["coord_convention"], L["multi_box_rule"], ctx.pil_size(q),
                                       geom.smart_resize(*ctx.pil_size(q))) for q, t in raw.items()}
                rec["loc_parse"] = {"n": len(got), "parsed": sum(v is not None for v in got.values())}
                if LOC_GATE[1] * rec["loc_parse"]["parsed"] < LOC_GATE[0] * len(got):
                    write_json(ctx.out / "J0" / "j0.json", rec)
                    raise SystemExit(RC_LOC)
                boxes50 = {q: b for q, b in got.items() if b is not None}
        if model == plan.I8:
            hg = make_gen(ctx.D, proc, net, MAX_NEW, ctx.stage, H1_EXTRA)
            grid_check(hg, model, img_big)
            smoke("J6", hg, 1, P)
            speed("J6", hg, [q for q in ctx.ids if geom.I8_TILE < ctx.pil_size(q)[0]], 1, P)  # F0' not yet decoded
        if model in rec["rules"]:
            el = set(ctx.eligible(plan.Q7 if model in (plan.G4, plan.I8) else model))  # no G4 / I8 first pass yet
            bxq = [q for q, bq in boxes50.items() if q in el and geom.crop_usable(bq, ctx.pil_size(q), rule)]
            speed(f"J5_{model}", gen, bxq, 1, P, hooks=lambda q, rule=rule: crop_hook(boxes50[q], rule, cr))
            if model == plan.Q7:
                speed("J8", gen, bxq, 1, P, hooks=lambda q, rule=rule: crop_hook(boxes50[q], rule, cr))
        if model in (plan.Q7, plan.I8):
            b = plan.F0_BATCH[model]
            speed(f"J4_{model}", gen, ctx.ids, b, P, hooks=lambda q, model=model: dhalf_hook(model, dr))
            if rec["smoke"].get(f"J4p_{model}") != "ok":  # CC-552: no F0-setting decode after a failed F0 smoke;
                # 'pass' False sends Q7 to J4' and J7' (both then stop at their own failed smoke) and R-d1' reads
                # this backbone as not assessable
                rec["det"][model] = {"n": 0, "differ": None, "pass": False, "not_run": "J4p smoke failed"}
            else:
                t0 = time.time()
                det = decode(ctx, gen, model, spec, f"j0_det_{model}", ctx.items(ctx.ids[:plan.DET_N]), b, P,
                             job=f"J0det_{model}")
                rec["speed_s"][f"F0_{model}"] = (time.time() - t0) / plan.DET_N
                # I8: the re-decode is at F0' settings (one tile) against the tiled L1-a file, so it is descriptive
                # only and selects nothing (CC-551); it gives J4' I8's speed and smoke.
                rec["det"][model] = plan.determinism(core.stored_preds(ctx.stage, model), det["predictions"],
                                                     ctx.ids[:plan.DET_N])
        gen = lg = hg = net = proc = None  # noqa: F841  drop local references so ctx.model can free this backbone
    rec["n_boxes50"] = len(boxes50)
    write_json(ctx.out / "J0" / "j0.json", rec)


def j0_plan(ctx: Ctx, j0_h: float) -> dict:
    """C16 from J0's record: jobs of night 1, the projection and the drop order (the J6 half drawn now, before any
    output is read). G4's J5 count is projected at 4,585 (its first pass does not exist before J1)."""
    rec = json.loads((ctx.out / "J0" / "j0.json").read_text(encoding="utf-8"))
    jobs = plan.night1_jobs(rec["det"], ctx.third)
    s = rec["speed_s"]
    i8 = plan.stopped_status(ctx.out, J4P_I8) == "DONE"  # CC-551: I8's arms need its F0'
    # CC-552: a backbone with no J0 J5 speed (failed smoke), or G4 with no J1 speed (no first pass), projects no J5
    runs_j5 = lambda b: f"J5_{b}" in s and (b != plan.G4 or s.get("J1") is not None)
    elig = {b: (0 if not runs_j5(b) else len(ctx.ids) if b == plan.G4 else 0 if b == plan.I8 and not i8
                else len(ctx.eligible(b))) for b in (plan.Q7, plan.I8, ctx.third)}
    h1 = h1_items(ctx) if i8 else []
    if ctx.m["draws"]["j6_half_k"] != "floor(n/2)":
        raise SystemExit(f"draws.j6_half_k {ctx.m['draws']['j6_half_k']!r} not implemented")
    half = [h1[i] for i in plan.draw(len(h1), len(h1) // 2, core.SEED_DRAW, ctx.m["draws"]["j6_half_method"])]
    j5s = [s[f"J5_{b}"] for b in elig if f"J5_{b}" in s]
    j4 = [s.get(f"J4_{b}") for b in (plan.Q7, plan.I8)]  # CC-552: a failed smoke leaves no speed; J4 then stops
    speeds = {"J1": s.get("J1"), "J2": s.get("J2"), "J3": s.get("J3"), "J4": None if None in j4 else sum(j4) / 2,
              "J5": sum(j5s) / len(j5s) if j5s else None, "J6": s.get("J6"),
              f"J4p_{plan.Q7}": s.get(f"F0_{plan.Q7}"), J4P_I8: gpu_used(ctx.out, 1, J4P_I8) / len(ctx.ids)}
    counts = {"J1": len(ctx.ids), "J2": len(ctx.ids), "J3": len(ctx.ids), "J4": 2 * len(ctx.ids),
              "J5": sum(elig.values()), "J6": len(h1), **{f"J4p_{b}": len(ctx.ids) for b in (plan.Q7, plan.I8)}}
    d = plan.drop_order(speeds, counts, j0_h, jobs, len(half), elig[ctx.third])
    moved = "J5 third backbone -> night 2" in d["steps"]
    out = {"jobs": jobs, "drop": d, "j6_items": half if "J6 -> seeded half" in d["steps"] else h1,
           "j5_backbones": [plan.Q7] + ([plan.I8] if i8 else []) + ([] if moved else [ctx.third]),
           "j5_night2": [ctx.third] if moved else [], "pv_mode": "J7" if rec["det"][plan.Q7]["pass"] else "J7p"}
    write_json(ctx.out / "plan.json", out)
    return out


# ------------------------------------------------------------------------------------------------ night runner
def gpu_used(out: Path, n: int, job: str | None = None) -> float:
    """GPU seconds used in night n (one clock file per night), or by one job of it over all its attempts."""
    f = out / f"gpu_seconds_n{n}.tsv"
    rows = [x.split("\t") for x in f.read_text().splitlines()] if f.exists() else []
    return sum(float(r[1]) for r in rows if job is None or r[0] == job)


PREREQ = {"J3": "J2", "J5": "J2", "J5+n2": "J2", "J8": "J2",  # jobs that need J2's LOC boxes (CC-546)
          "J6": J4P_I8}  # H1's items and reads need I8's F0' (CC-551)


def run_job(a, job: str, backbone: str | None = None) -> str:
    """One job as a child process under min(its cap, the night's GPU-h left); CAP_STOP writes a STOP file."""
    out = a.out
    if plan.stopped_status(out, job) in ("DONE", "CAP_STOP", "OOM_STOP", "SMOKE_FAIL", "LOC_FAIL", "SKIPPED"):
        return plan.stopped_status(out, job)
    need = PREREQ.get(job)
    if need and plan.stopped_status(out, need) != "DONE":
        record(out, job, "SKIPPED", why=f"{need} is not DONE: this job's arms are NOT_ASSESSABLE")
        return "SKIPPED"
    left = plan.NIGHT_CAP_H * 3600 - gpu_used(out, a.n)
    job_h = plan.CAP_H[job.split("+")[0]]
    pf = out / "plan.json"
    if job == "J3" and pf.exists():  # CC-548 R4: J3's cap from J0's measured speed (plan.json, written once)
        job_h = plan.j3_cap_h(json.loads(pf.read_text(encoding="utf-8"))["drop"]["projection"])
    cap = min(job_h * 3600 - gpu_used(out, a.n, job), left)
    if cap <= 0:
        record(out, job, "CAP_STOP", why="night cap 12.0 GPU-h reached before the job")
        return "CAP_STOP"
    cmd = [sys.executable, "-I", "-B", str(PKG / "run.py"), "jobs", "run", "--job", job, "--manifest", str(a.manifest),
           "--stage", str(a.stage), "--repo", str(a.repo), "--out", str(out)] + (["--backbone", backbone] if backbone else [])
    env = {**os.environ, "HF_HUB_OFFLINE": "1"}
    t0 = time.time()
    try:
        rc = subprocess.run(cmd, env=env, timeout=cap).returncode
    except subprocess.TimeoutExpired:
        rc = None
    with (out / f"gpu_seconds_n{a.n}.tsv").open("a") as fh:
        fh.write(f"{job}\t{time.time() - t0:.1f}\n")
    if rc is None:
        (out / f"STOP_{job}").write_text(utc() + "\n")
        record(out, job, "CAP_STOP", cap_h=cap / 3600)
        return "CAP_STOP"
    if rc == 0:
        record(out, job, "DONE")
        return "DONE"
    if rc == RC_OOM:
        return "OOM_STOP"
    if rc == RC_SMOKE:
        return "SMOKE_FAIL"
    if rc == RC_LOC:
        record(out, job, "LOC_FAIL")
        return "LOC_FAIL"
    record(out, job, "FAULT", rc=rc)
    return "FAULT"


def night(a) -> None:
    m = plan.load_manifest(a.manifest)
    out = a.out
    (out / "records").mkdir(parents=True, exist_ok=True)
    ctx = Ctx(a.manifest, a.stage, a.repo, out)
    env = ctx.env()
    if env["gpu"] != m["machine"]["gpu_name"]:
        raise SystemExit(f"GPU {env['gpu']!r} is not the manifest's M_TONE GPU {m['machine']['gpu_name']!r}")
    plan.lock_manifest(out, m)
    write_json(out / f"night{a.n}_start.json", {"manifest_sha256": core.sha(a.manifest), "code_sha256": code_shas(),
                                                "third": ctx.third, "env": env, "utc": utc()})
    if a.n == 1:
        plan.check_manifest(m, ["J0", "J2", "J3", "J4", "J5", "J6", "J7", "J8", "decide"]
                            + (["J1"] if ctx.third == plan.G4 else []))
        st = run_job(a, "J0")
        if st != "DONE":
            raise SystemExit(f"J0 {st}: the run stops (fail-closed)")
        pf = out / "plan.json"  # written once, from J0's own clock; a resumed night never re-plans
        if not pf.exists() and run_job(a, J4P_I8) == "FAULT":  # CC-551: F0' before the plan (I8's eligible items)
            raise SystemExit(f"{J4P_I8} FAULT: the night stops")
        p = json.loads(pf.read_text(encoding="utf-8")) if pf.exists() else j0_plan(ctx, gpu_used(out, 1, "J0") / 3600)
        for job in p["jobs"][1:]:
            if job == "RD1":
                from . import read

                f = out / "RD1.json"
                kf = json.loads(f.read_text(encoding="utf-8"))["kill_f"] if f.exists() else read.rd1(ctx)
                if kf == "KILL_F":
                    break  # J5 to J8 are not run; J9 still runs (night 2)
                continue
            st = run_job(a, job)
            if st in ("FAULT", "LOC_FAIL"):
                raise SystemExit(f"{job} {st}: the night stops")
    else:
        p = json.loads((out / "plan.json").read_text(encoding="utf-8"))
        rd1 = json.loads((out / "RD1.json").read_text(encoding="utf-8")) if (out / "RD1.json").exists() else None
        killf = rd1 is not None and rd1["kill_f"] == "KILL_F"
        jobs = ([] if killf else [p["pv_mode"], "J8"] + (["J5+n2"] if p["j5_night2"] else [])) + \
            (["J9"] if m.get("vintext_cleared") else [])
        plan.check_manifest(m, [j.split("+")[0] for j in jobs])
        for job in jobs:
            st = run_job(a, job)
            if st == "FAULT":
                raise SystemExit(f"{job} FAULT: the night stops")
    write_json(out / f"night{a.n}_end.json", {"utc": utc(), "manifest_sha256": core.sha(a.manifest)})


def run(a) -> None:
    ctx = Ctx(a.manifest, a.stage, a.repo, a.out)
    plan.lock_manifest(a.out, ctx.m)
    j = a.job
    p = json.loads((a.out / "plan.json").read_text(encoding="utf-8")) if (a.out / "plan.json").exists() else {}
    smoke = json.loads((a.out / "J0" / "j0.json").read_text(encoding="utf-8"))["smoke"] if j != "J0" else {}
    need = {"J1": ["J1"], "J2": ["J2"], "J4": [f"J4_{plan.Q7}", f"J4_{plan.I8}"], "J5": [], "J6": ["J6"], "J7": ["J7"], "J7p": ["J7p"], "J8": ["J8"]}
    need.update({f"J4p_{b}": [f"J4p_{b}"] for b in (plan.Q7, plan.I8)})
    need["J5+n2"] = []  # J5's smoke is checked per backbone inside job_j5
    need["J3"] = ["J3"]
    if any(smoke.get(s) != "ok" for s in need.get(j, [])):
        record(a.out, j, "SMOKE_FAIL", smoke={s: smoke.get(s) for s in need[j]})
        raise SystemExit(RC_SMOKE)
    body = {"J0": lambda: job_j0(ctx), "J1": lambda: job_j1(ctx), "J2": lambda: job_j2(ctx), "J3": lambda: job_j3(ctx),
            "J4": lambda: job_j4(ctx), "J5": lambda: job_j5(ctx, p["j5_backbones"]),
            "J5+n2": lambda: job_j5(ctx, p["j5_night2"]), "J6": lambda: job_j6(ctx, p["j6_items"]),
            "J7": lambda: job_j7(ctx), "J7p": lambda: job_j7p(ctx), "J8": lambda: job_j8(ctx),
            **{f"J4p_{b}": (lambda b=b: job_j4p(ctx, b)) for b in (plan.Q7, plan.I8)}}
    if j == "J9":
        raise SystemExit("J9 refused: MARK-PROBE's feature extraction needs the mp slots and VinText (OPEN.txt)")
    try:
        body[j]()
    except BaseException as e:  # noqa: BLE001  only an out-of-memory error becomes OOM_STOP; the rest re-raise
        if isinstance(e, SystemExit) or not is_oom(e):
            raise
        record(a.out, j, "OOM_STOP", why="out-of-memory after a passed smoke; partial output is not read")
        raise SystemExit(RC_OOM) from None


def fetch(a) -> None:
    """The pinned snapshot files of the night's backbones (the only networked step; HF token from the environment,
    set from stdin by the operator, never written), then the registry hash check of every file."""
    if os.environ.get("HF_HUB_OFFLINE") != "0" or not os.environ.get("HF_TOKEN"):
        raise SystemExit("fetch needs HF_HUB_OFFLINE=0 and HF_TOKEN in the environment (read from stdin)")
    ctx = Ctx(a.manifest, a.stage, a.repo, a.out)
    for model in dict.fromkeys([plan.Q7, plan.I8, ctx.third]):
        snap = Path(ctx.m["g4"]["snapshot"] if model == plan.G4 else ctx.m["snapshots"][model])
        ctx.D.fetch({"models": {model: ctx.spec(model)}}, model, snap)


def check_manifest_cmd(a) -> None:
    m = plan.load_manifest(a.manifest)
    n1 = ["J0", "J2", "J3", "J4", "J5", "J6", "J7", "J8"] + (["J1"] if plan.third_backbone(m) == plan.G4 else [])
    plan.check_manifest(m, n1 + ["decide"])
    print(f"manifest ok for night 1, night 2 and the decision; third backbone {plan.third_backbone(m)}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=("night", "run", "bocr-smoke", "fetch", "check-manifest"))
    ap.add_argument("--n", type=int, choices=(1, 2))
    ap.add_argument("--job")
    ap.add_argument("--backbone")
    for k in ("manifest", "stage", "repo", "out"):
        ap.add_argument(f"--{k}", type=Path)
    a = ap.parse_args()
    if a.cmd == "fetch":
        return fetch(a)
    if os.environ.get("HF_TOKEN"):
        raise SystemExit("HF_TOKEN is set: only the fetch step may hold the token (unset it)")
    if os.environ.get("HF_HUB_OFFLINE") != "1":
        raise SystemExit("HF_HUB_OFFLINE=1 is required in every process")
    if a.cmd == "check-manifest":
        return check_manifest_cmd(a)
    if a.cmd == "bocr-smoke":
        return bocr_smoke(plan.load_manifest(a.manifest), a.out)
    (night if a.cmd == "night" else run)(a)


if __name__ == "__main__":
    main()
