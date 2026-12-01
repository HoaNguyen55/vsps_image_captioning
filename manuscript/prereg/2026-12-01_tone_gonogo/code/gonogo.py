"""TONE GO/NO-GO driver (REG_GONOGO.md). One question: does regrouping the patches at Qwen2.5-VL's merger, with the
pixels and the encoder output held fixed, move the model's six-way decision on the Vietnamese tone mark?

Sub-commands (all fail closed; every JSON file is written with plain Python types, allow_nan=False, atomically):
  selftest                      CPU only, tiny random-weight model built from the pinned config files; mutants
  smoke  --model DIR            30 images, all three conditions, every check; writes smoke/smoke.json (PASS or FAIL)
  run    --model DIR            3,888 images x 3 conditions, resumable per family shard; refuses without a PASS smoke
Common options: --stim DIR (the extracted stimulus tar), --out DIR (default: the package's out/).

Conditions (REG section 2): k = 0 natural grouping; k = 1 regrouped by one patch row; k = 2 control (regrouped by
two patch rows = one whole token row: the same 2 x 2 groups as natural, translated). The regrouping is done by a
forward pre-hook on `visual.merger` (transformers 4.57.6, models/qwen2_5_vl/modeling_qwen2_5_vl.py,
Qwen2_5_VLPatchMerger.forward l.118 and Qwen2_5_VisionTransformerPretrainedModel.forward l.406-464: window order l.429, merger call l.460, reverse order l.461-462)."""
import argparse
import hashlib
import json
import math
import os
import sys
import time
import traceback
import unicodedata as ud

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
PROMPT = "Transcribe the text in the image exactly. Answer with the text only."
CONDS = (0, 1, 2)
SIZES = (8, 10, 12)
GRID = 38                       # 532 px / 14 px patches
N_EXPECTED = 3888
MODEL_REV = "cc594898137f460bfe9f0759e9844b3ce807cfb5"
PINS = {"torch": "2.5.1", "transformers": "4.57.6", "accelerate": "1.15.0"}
SCORE_TOL = 0.05                # nats, cached prefix against full sequence (smoke)
IDENT_TOL = 1e-3                # nats, hook k = 0 against no hook (smoke)
EMB_TOL = 1e-2                  # relative, k = 2 embeddings against natural translated by one token row (smoke)
PIX_TOL = 2.0 / 255.0           # pixel identity of the processor output, in [0, 1] units
MAX_HOURS, MAX_MEM_GB = 9.0, 22.5
SMOKE_FAMILIES = 5              # 5 sextets = 30 images
FAMILY_ORDER_SEED = 20261205


# ----------------------------------------------------------------------------------------------- plain-type JSON
def plain(o):
    """Refuse any value that is not a plain Python type (no numpy, no torch, no NaN or inf)."""
    if isinstance(o, bool) or o is None or isinstance(o, str) or isinstance(o, int):
        return o
    if isinstance(o, float):
        if not math.isfinite(o):
            raise ValueError("non-finite float")
        return o
    if isinstance(o, (list, tuple)):
        return [plain(x) for x in o]
    if isinstance(o, dict):
        return {str(k): plain(v) for k, v in o.items()}
    raise TypeError(f"not a plain type: {type(o).__name__}")


def write_json(path, obj):
    txt = json.dumps(plain(obj), allow_nan=False, ensure_ascii=False, sort_keys=True)
    assert json.loads(txt) == plain(obj)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(txt)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)
    sha = hashlib.sha256(txt.encode("utf-8")).hexdigest()
    with open(path + ".sha256.tmp", "w") as fh:
        fh.write(sha + "\n")
    os.replace(path + ".sha256.tmp", path + ".sha256")
    return sha


def read_json_checked(path):
    """A JSON file counts only if its sha sidecar matches; otherwise None (it is redone or refused)."""
    try:
        txt = open(path, encoding="utf-8").read()
        sha = open(path + ".sha256").read().strip()
    except OSError:
        return None
    if hashlib.sha256(txt.encode("utf-8")).hexdigest() != sha:
        return None
    return json.loads(txt)


def file_sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def git_blob_sha1(p):
    b = open(p, "rb").read()
    return hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()


# ----------------------------------------------------------------------------------------------- stimuli
def load_stimuli(stim):
    """The 3,888 manifest rows with their six variants (families_vi.tsv) and PNG paths."""
    fam = {}
    for line in open(os.path.join(stim, "families_vi.tsv"), encoding="utf-8").read().splitlines()[1:]:
        f = line.split("\t")
        fam[f[0]] = [ud.normalize("NFC", v) for v in f[6].split(" ")]
    lines = open(os.path.join(stim, "manifest_gonogo.tsv"), encoding="utf-8").read().splitlines()
    cols = lines[1].split("\t")
    ix = {c: i for i, c in enumerate(cols)}
    recs = []
    for line in lines[2:]:
        f = line.split("\t")
        b = f[ix["family"]]
        recs.append({"id": f[ix["id"]], "family": b, "tone": int(f[ix["tone"]]), "font": f[ix["font"]],
                     "h": int(f[ix["h"]]), "png": os.path.join(stim, "png", f[ix["png"]]),
                     "array_sha256": f[ix["array_sha256"]], "variants": fam[b]})
    if len(recs) != N_EXPECTED or len({r["id"] for r in recs}) != N_EXPECTED:
        raise SystemExit("STIM_REFUSED: manifest does not hold 3,888 unique rows")
    if any(len(r["variants"]) != 6 or len(set(r["variants"])) != 6 for r in recs):
        raise SystemExit("STIM_REFUSED: a family without six distinct variants")
    return recs


def load_image(rec):
    """Open the PNG, check its array sha against the manifest (STOP_STIM otherwise), return an RGB PIL image."""
    import numpy as np
    from PIL import Image
    im = Image.open(rec["png"])
    a = np.array(im)
    if a.shape != (532, 532) or a.dtype != np.uint8 or \
            hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest() != rec["array_sha256"]:
        raise RuntimeError("STOP_STIM: " + rec["id"])
    if not (a[-28:] == 255).all():
        raise RuntimeError("STOP_STIM (fill rows not white): " + rec["id"])
    return im.convert("RGB"), a


# ----------------------------------------------------------------------------------------------- regrouping
def regroup(x, window_index, H, W, k):
    """The merger input x (S = H*W patch rows, window order of 2x2 merge units, as produced at l.427-429 of the pinned
    vision forward) is re-indexed so that the merger groups the patch grid shifted up by k patch rows:
      1. undo the window order: units_raster = units_window[argsort(window_index)];
      2. unfold the units to the H x W patch grid (inner order: patch row a, then patch column b, as the processor
         writes them: image_processing_qwen2_vl.py, transpose(0, 3, 6, 4, 7, 2, 1, 5, 8));
      3. shift: grid' = cat(grid[k:], grid[H-k:]) along rows (the k bottom rows are repeated; on these stimuli the
         bottom 28 px are white, checked per image);
      4. fold back to 2x2 units and re-apply the window order.
    k = 0 is the identity; k = 2 moves every unit up by one whole token row; k = 1 changes which patch rows are grouped.
    Nothing is recomputed: only rows of x are re-indexed."""
    import torch
    D = x.shape[-1]
    if k == 0:
        return x
    units_win = x.reshape(-1, 4, D)
    units_raster = units_win[torch.argsort(window_index)]
    grid = units_raster.reshape(H // 2, W // 2, 2, 2, D).permute(0, 2, 1, 3, 4).reshape(H, W, D)
    grid = torch.cat([grid[k:], grid[H - k:]], dim=0)
    units = grid.reshape(H // 2, 2, W // 2, 2, D).permute(0, 2, 1, 3, 4).reshape(-1, 4, D)
    return units[window_index].reshape(-1, D)


class Regrouper:
    """Forward pre-hook on visual.merger. state['k'] is the condition of the next forward; state['grid'] its grid_thw."""

    def __init__(self, visual):
        self.visual = visual
        self.k = 0
        self.grid = None
        self.captured = None
        self.handle = visual.merger.register_forward_pre_hook(self.hook)

    def hook(self, module, args):
        x = args[0]
        if self.grid is None:
            raise RuntimeError("Regrouper: grid not set")
        win, _ = self.visual.get_window_index(self.grid)
        win = win.to(x.device)
        t, h, w = (int(v) for v in self.grid[0])
        if (t, h, w) != (1, GRID, GRID) or x.shape[0] != h * w:
            raise RuntimeError("STOP_PROC: unexpected grid in the merger input")
        y = regroup(x, win, h, w, self.k)
        self.captured = y.detach()
        return (y,) + tuple(args[1:])

    def remove(self):
        self.handle.remove()


def shift_tokens_up(emb, n=1):
    """Image embeddings in raster token order (19 x 19 x D) moved up by n token rows, last row repeated: what the
    control k = 2 must reproduce from the natural embeddings."""
    import torch
    g = emb.reshape(GRID // 2, GRID // 2, -1)
    g = torch.cat([g[n:], g[GRID // 2 - n:]], dim=0)
    return g.reshape(emb.shape)


# ----------------------------------------------------------------------------------------------- processor and scores
def build_inputs(processor, image):
    msgs = [{"role": "user", "content": [{"type": "image"}, {"type": "text", "text": PROMPT}]}]
    text = processor.apply_chat_template(msgs, add_generation_prompt=True, tokenize=False)
    return processor(text=[text], images=[image], return_tensors="pt")


def expected_pixel_values(processor, a):
    """The processor's output recomputed by hand from the grey array (layout of the slow Qwen2VLImageProcessor):
    used to assert that the processor neither resizes nor reorders, which the regroup's unit layout relies on."""
    import numpy as np
    ip = processor.image_processor
    img = np.repeat(a[None].astype(np.float64) / 255.0, 3, axis=0)                      # (3, H, W)
    mean = np.array(ip.image_mean)[:, None, None]
    std = np.array(ip.image_std)[:, None, None]
    img = (img - mean) / std
    p = np.stack([img, img])                                                              # temporal 2
    gh = gw = GRID
    p = p.reshape(1, 2, 3, gh // 2, 2, 14, gw // 2, 2, 14).transpose(0, 3, 6, 4, 7, 2, 1, 5, 8)
    return p.reshape(gh * gw, 3 * 2 * 14 * 14), std.min()


def check_processor(processor, inputs, a):
    import numpy as np
    thw = inputs["image_grid_thw"].tolist()
    if thw != [[1, GRID, GRID]]:
        raise RuntimeError(f"STOP_PROC: image_grid_thw {thw}")
    exp, smin = expected_pixel_values(processor, a)
    got = inputs["pixel_values"].double().numpy()
    if got.shape != exp.shape or np.abs(got - exp).max() * smin > PIX_TOL:
        raise RuntimeError("STOP_PROC: pixel identity")


def answer_ids(tokenizer, variant):
    eot = tokenizer.convert_tokens_to_ids("<|im_end|>")
    return tokenizer(variant, add_special_tokens=False)["input_ids"] + [eot]


def score_image(model, processor, rg, image, a, variants, k, mode, ans):
    """Six teacher-forced scores log q(v | x) = sum of the log-probabilities of v's canonical (NFC) tokens and the
    end-of-turn token, for condition k. mode 'cached': one prefill, then each variant from the cached prefix
    (cropped back after each); mode 'full': one full forward per variant."""
    import torch
    inputs = build_inputs(processor, image)
    check_processor(processor, inputs, a)
    dev = model.device
    inputs = {kk: v.to(dev) for kk, v in inputs.items()}
    rg.k, rg.grid = k, inputs["image_grid_thw"]
    P = inputs["input_ids"].shape[1]
    out = []
    with torch.no_grad():
        if mode == "cached":
            o = model(**inputs, use_cache=True, logits_to_keep=1)
            lp0 = torch.log_softmax(o.logits[0, -1].float(), -1)
            cache = o.past_key_values
            for ids in ans:
                s = float(lp0[ids[0]])
                if len(ids) > 1:
                    cont = torch.tensor([ids[:-1]], device=dev)
                    L = cont.shape[1]
                    c = model(input_ids=cont, past_key_values=cache, use_cache=True,
                              cache_position=torch.arange(P, P + L, device=dev),
                              attention_mask=torch.ones(1, P + L, dtype=torch.long, device=dev))
                    lp = torch.log_softmax(c.logits[0].float(), -1)
                    s += float(sum(lp[t, ids[t + 1]] for t in range(L)))
                    cache.crop(P)
                out.append(s)
        else:
            for ids in ans:
                full = torch.cat([inputs["input_ids"], torch.tensor([ids], device=dev)], 1)
                att = torch.ones_like(full)
                o = model(input_ids=full, attention_mask=att, pixel_values=inputs["pixel_values"],
                          image_grid_thw=inputs["image_grid_thw"], use_cache=False, logits_to_keep=len(ids) + 1)
                lp = torch.log_softmax(o.logits[0].float(), -1)
                out.append(float(sum(lp[t, ids[t]] for t in range(len(ids)))))
    rg.grid = None
    if not all(math.isfinite(s) for s in out):
        raise RuntimeError("STOP_NUM: non-finite score")
    return out


def record(rec, k, scores):
    pred = max(range(6), key=lambda i: scores[i])
    return {"id": rec["id"], "family": rec["family"], "tone": rec["tone"], "font": rec["font"], "h": rec["h"],
            "cond": k, "scores": [float(s) for s in scores], "pred": pred, "correct": bool(pred == rec["tone"])}


# ----------------------------------------------------------------------------------------------- environment, model
def check_env(require_gpu):
    import accelerate
    import torch
    import transformers
    got = {"torch": torch.__version__.split("+")[0], "transformers": transformers.__version__,
           "accelerate": accelerate.__version__}
    if got != PINS:
        raise SystemExit(f"ENV_REFUSED: {got} != {PINS}")
    env = dict(got, torch_full=torch.__version__, python=sys.version.split()[0])
    if require_gpu:
        if not torch.cuda.is_available():
            raise SystemExit("ENV_REFUSED: no CUDA device")
        env["gpu"] = torch.cuda.get_device_name(0)
        env["cuda"] = torch.version.cuda
        torch.backends.cuda.matmul.allow_tf32 = False
        torch.backends.cudnn.allow_tf32 = False
    try:
        from importlib.metadata import distributions
        frz = sorted(f"{d.metadata['Name']}=={d.version}" for d in distributions())
        env["pip_freeze_sha256"] = hashlib.sha256("\n".join(frz).encode()).hexdigest()
    except Exception as e:                       # recorded, not silently dropped
        env["pip_freeze_sha256"] = "unavailable: " + type(e).__name__
    return env


def check_model_files(model_dir):
    """Every file of the pinned revision listed in model_meta/model_files_Q7.tsv must exist in model_dir with the listed
    LFS sha256 (weights) or git blob sha1 (small files)."""
    rows = open(os.path.join(PKG, "model_meta", "model_files_Q7.tsv")).read().splitlines()[1:]
    bad = []
    for line in rows:
        name, size, lfs, blob = line.split("\t")
        if name in (".gitattributes", "README.md"):
            continue
        p = os.path.join(model_dir, name)
        if not os.path.exists(p):
            bad.append(name + " missing")
        elif lfs and file_sha(p) != lfs:
            bad.append(name + " sha256")
        elif not lfs and git_blob_sha1(p) != blob:
            bad.append(name + " blob")
    if bad:
        raise SystemExit("MODEL_REFUSED: " + "; ".join(bad))
    return len(rows)


def load_model(model_dir):
    import torch
    from transformers import AutoProcessor, Qwen2_5_VLForConditionalGeneration
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    model = Qwen2_5_VLForConditionalGeneration.from_pretrained(
        model_dir, torch_dtype=torch.bfloat16, attn_implementation="sdpa", local_files_only=True,
        device_map="cuda").eval()
    processor = AutoProcessor.from_pretrained(model_dir, use_fast=False, local_files_only=True)
    if type(processor.image_processor).__name__ != "Qwen2VLImageProcessor":
        raise SystemExit("MODEL_REFUSED: image processor is not the slow class")
    if model.config._attn_implementation != "sdpa" or model.dtype != torch.bfloat16:
        raise SystemExit("MODEL_REFUSED: attention or dtype")
    return model, processor


def family_order(recs):
    import random
    fams = sorted({r["family"] for r in recs})
    random.Random(FAMILY_ORDER_SEED).shuffle(fams)
    return fams


def code_sha():
    return hashlib.sha256(open(os.path.abspath(__file__), "rb").read()).hexdigest()


# ----------------------------------------------------------------------------------------------- smoke
def smoke_images(recs):
    """5 sextets, deterministic: the first 5 families of the seeded order, sizes 8, 10, 12, 8, 12, fonts rotating."""
    fams = family_order(recs)[:SMOKE_FAMILIES]
    fonts = ["NotoSans", "NotoSerif", "DejaVuSans", "DejaVuSans", "NotoSans"]
    sizes = [8, 10, 12, 8, 12]
    out = []
    for b, fn, h in zip(fams, fonts, sizes):
        out += sorted([r for r in recs if r["family"] == b and r["font"] == fn and r["h"] == h], key=lambda r: r["tone"])
    assert len(out) == 30
    return out


def run_checks(model, processor, recs, tok_ans):
    """The smoke's checks on any model (the real one on the GPU, the tiny one in selftest). Returns a dict of plain
    values and a list of failures."""
    import torch
    rg = Regrouper(model.model.visual)
    fails, res, t_img = [], {"identity_max": 0.0, "score_max": 0.0, "argmax_disagree": 0, "emb_ctrl_rel": 0.0,
                             "emb_k1_rel_min": 1e9}, []
    t_full = []
    recs_out = []
    try:
        for r in recs:
            image, a = load_image(r)
            ans = tok_ans(r["variants"])
            # identity: hook k = 0 against the hook removed
            rg.remove()
            base = score_image(model, processor, _NoHook(), image, a, r["variants"], 0, "cached", ans)
            rg = Regrouper(model.model.visual)
            for k in CONDS:
                t0 = time.time()
                sc = score_image(model, processor, rg, image, a, r["variants"], k, "cached", ans)
                t_img.append(time.time() - t0)
                if k == 0:
                    res["identity_max"] = max(res["identity_max"], max(abs(x - y) for x, y in zip(sc, base)))
                t1 = time.time()
                full = score_image(model, processor, rg, image, a, r["variants"], k, "full", ans)
                t_full.append(time.time() - t1)
                res["score_max"] = max(res["score_max"], max(abs(x - y) for x, y in zip(sc, full)))
                res["argmax_disagree"] += int(max(range(6), key=lambda i: sc[i]) != max(range(6), key=lambda i: full[i]))
                recs_out.append(record(r, k, sc))
            # embeddings: control = natural translated by one token row; k = 1 differs
            emb = {}
            inputs = build_inputs(processor, image)
            for k in CONDS:
                rg.k, rg.grid = k, inputs["image_grid_thw"].to(model.device)
                with torch.no_grad():
                    emb[k] = model.model.visual(inputs["pixel_values"].to(model.device, model.model.visual.dtype),
                                                grid_thw=inputs["image_grid_thw"].to(model.device)).float()
                rg.grid = None
            ref = shift_tokens_up(emb[0])
            nrm = float(ref.norm())
            res["emb_ctrl_rel"] = max(res["emb_ctrl_rel"], float((emb[2] - ref).norm()) / nrm)
            res["emb_k1_rel_min"] = min(res["emb_k1_rel_min"], float((emb[1] - ref).norm()) / nrm,
                                        float((emb[1] - emb[0]).norm()) / float(emb[0].norm()))
    finally:
        rg.remove()
    if res["identity_max"] > IDENT_TOL:
        fails.append("IDENTITY_FAIL")
    if res["emb_ctrl_rel"] > EMB_TOL:
        fails.append("CONTROL_EMB_FAIL")
    if res["emb_k1_rel_min"] <= EMB_TOL:
        fails.append("REGROUP_NO_CHANGE")
    res["mode"] = "cached" if (res["score_max"] <= SCORE_TOL and res["argmax_disagree"] == 0) else "full"
    res["sec_per_image_condition_mean"] = sum(t_img) / len(t_img)
    res["sec_per_image_condition_full_mean"] = sum(t_full) / len(t_full)
    return res, fails, recs_out


class _NoHook:
    k, grid = 0, None


def cmd_smoke(a):
    import torch
    env = check_env(require_gpu=not a.dry)
    nfiles = 0 if a.dry else check_model_files(a.model)
    recs = load_stimuli(a.stim)
    sm = smoke_images(recs)
    os.makedirs(os.path.join(a.out, "smoke"), exist_ok=True)
    t0 = time.time()
    model, processor = tiny_model() if a.dry else load_model(a.model)
    load_s = time.time() - t0
    tok_ans = lambda vs: [answer_ids(processor.tokenizer, v) for v in vs]
    status, fails, res, recs_out = "FAIL", [], {}, []
    try:
        if not a.dry:
            torch.cuda.reset_peak_memory_stats()
        res, fails, recs_out = run_checks(model, processor, sm, tok_ans)
        # resume check: the smoke records written as two shards, re-read, equal
        half = len(recs_out) // 2
        p1, p2 = os.path.join(a.out, "smoke", "part1.json"), os.path.join(a.out, "smoke", "part2.json")
        write_json(p1, recs_out[:half])
        write_json(p2, recs_out[half:])
        if read_json_checked(p1) + read_json_checked(p2) != plain(recs_out):
            fails.append("WRITER_FAIL")
        peak = 0.0 if a.dry else torch.cuda.max_memory_allocated() / 2 ** 30
        res["peak_mem_gb"] = peak
        sec = res["sec_per_image_condition_mean" if res["mode"] == "cached" else "sec_per_image_condition_full_mean"]
        res["projected_run_hours"] = (sec * N_EXPECTED * len(CONDS) + load_s) / 3600
        if peak > MAX_MEM_GB:
            fails.append("MEM_ABORT")
        if res["projected_run_hours"] > MAX_HOURS:
            fails.append("TIME_ABORT")
        status = "PASS" if not fails else "FAIL"
    except Exception:
        fails.append("SMOKE_CRASH: " + traceback.format_exc(limit=3).replace("\n", " | ")[-800:])
    write_json(os.path.join(a.out, "smoke", "smoke.json"),
               {"status": status, "fails": fails, "checks": res, "env": env, "model_files_checked": nfiles,
                "model_revision": MODEL_REV, "load_seconds": load_s, "code_sha256": code_sha(), "dry": bool(a.dry),
                "smoke_ids": [r["id"] for r in sm]})
    print("SMOKE", status, fails, {k: res.get(k) for k in ("mode", "projected_run_hours", "peak_mem_gb")})
    return 0 if status == "PASS" else 2


# ----------------------------------------------------------------------------------------------- run
def cmd_run(a):
    env = check_env(require_gpu=not a.dry)
    sm = read_json_checked(os.path.join(a.out, "smoke", "smoke.json"))
    if sm is None or sm.get("status") != "PASS" or sm.get("code_sha256") != code_sha() or \
            bool(sm.get("dry")) != bool(a.dry):
        raise SystemExit("RUN_REFUSED: no PASS smoke for this code")
    if not a.dry:
        check_model_files(a.model)
    recs = load_stimuli(a.stim)
    fams = family_order(recs)
    if a.dry:                                   # laptop dry run: tiny random model, the first N families only
        fams = fams[:a.dry_families]
        recs = [r for r in recs if r["family"] in set(fams)]
    rdir = os.path.join(a.out, "run")
    os.makedirs(rdir, exist_ok=True)
    meta_p = os.path.join(rdir, "meta.json")
    meta = read_json_checked(meta_p)
    if meta is None:
        meta = {"expected_ids": sorted(r["id"] for r in recs), "conds": list(CONDS), "mode": sm["checks"]["mode"],
                "smoke_sha256": open(os.path.join(a.out, "smoke", "smoke.json.sha256")).read().strip(),
                "code_sha256": code_sha(), "env": env, "model_revision": MODEL_REV, "started": time.time(),
                "dry": bool(a.dry)}
        write_json(meta_p, meta)
    elif meta["code_sha256"] != code_sha() or meta["env"] != env:
        raise SystemExit("RUN_REFUSED: resume with other code or another environment")
    state_p = os.path.join(rdir, "state.json")
    prior = read_json_checked(state_p)
    if prior is not None and prior.get("state") == "DONE":
        raise SystemExit("RUN_REFUSED: the run is DONE; it is never run again")
    inv_p = os.path.join(rdir, "invocations.json")
    inv = read_json_checked(inv_p)
    if inv is None and os.path.exists(inv_p):
        raise SystemExit("RUN_REFUSED: invocations.json fails its sidecar")
    inv = (inv or []) + [{"started": time.time(), "prior_state": None if prior is None else prior.get("state"),
                          "shards_present": sum(read_json_checked(os.path.join(rdir, f"shard_{i:02d}.json"))
                                                is not None for i in range(len(fams)))}]
    write_json(inv_p, inv)
    model, processor = tiny_model() if a.dry else load_model(a.model)
    rg = Regrouper(model.model.visual)
    write_json(state_p, {"state": "RUNNING"})
    try:
        for i, b in enumerate(fams):
            sp = os.path.join(rdir, f"shard_{i:02d}.json")
            if read_json_checked(sp) is not None:
                continue
            out = []
            for r in sorted([r for r in recs if r["family"] == b], key=lambda r: r["id"]):
                image, arr = load_image(r)
                ans = [answer_ids(processor.tokenizer, v) for v in r["variants"]]
                for k in CONDS:
                    out.append(record(r, k, score_image(model, processor, rg, image, arr, r["variants"], k,
                                                        meta["mode"], ans)))
            write_json(sp, out)
            print(f"shard {i + 1}/72 family {b}: {len(out)} records", flush=True)
        write_json(state_p, {"state": "DONE", "ended": time.time()})
    except Exception:
        tb = traceback.format_exc(limit=4)
        st = "STOP_NUM" if "STOP_NUM" in tb else "STOP_STIM" if "STOP_STIM" in tb else \
            "STOP_PROC" if "STOP_PROC" in tb else "S_CRASH"
        write_json(state_p, {"state": st, "traceback": tb[-1500:]})
        print("RUN STOPPED:", st)
        return 3
    finally:
        rg.remove()
    print("RUN DONE")
    return 0


# ----------------------------------------------------------------------------------------------- selftest (CPU)
def tiny_model():
    """A random-weight Qwen2.5-VL built from the pinned config with small sizes: same window size, patch, merge size and
    full-attention pattern type; the real tokenizer and processor files (model_meta/small)."""
    import torch
    from transformers import AutoProcessor, Qwen2_5_VLConfig, Qwen2_5_VLForConditionalGeneration
    small = os.path.join(PKG, "model_meta", "small")
    cfg = json.load(open(os.path.join(small, "config.json")))
    cfg.update(hidden_size=64, intermediate_size=128, num_hidden_layers=2, num_attention_heads=4,
               num_key_value_heads=2, max_window_layers=2)
    cfg["vision_config"].update(depth=3, hidden_size=32, intermediate_size=64, num_heads=2, out_hidden_size=64,
                                fullatt_block_indexes=[1])
    cfg["rope_scaling"] = {"type": "mrope", "mrope_section": [2, 3, 3]}
    torch.manual_seed(0)
    config = Qwen2_5_VLConfig(**{k: v for k, v in cfg.items() if k not in ("architectures", "transformers_version")})
    config._attn_implementation = "sdpa"
    model = Qwen2_5_VLForConditionalGeneration(config).float().eval()
    with torch.no_grad():               # sharpen attention so that positions matter (random init is near uniform)
        for name, p in model.named_parameters():
            if name.endswith(("q_proj.weight", "k_proj.weight", "attn.qkv.weight")):
                p.mul_(20.0)
    processor = AutoProcessor.from_pretrained(small, use_fast=False, local_files_only=True)
    return model, processor


def cmd_selftest(a):
    import numpy as np
    import torch
    env = check_env(require_gpu=False)
    n_ok, killed = 0, []

    def ok(cond, msg):
        nonlocal n_ok
        if not cond:
            raise AssertionError(msg)
        n_ok += 1

    # 1. regroup on a synthetic patch grid with the real window index of a 38 x 38 grid
    model, processor = tiny_model()
    vis = model.model.visual
    thw = torch.tensor([[1, GRID, GRID]])
    win, _ = vis.get_window_index(thw)
    H = W = GRID
    grid = torch.arange(H * W * 3, dtype=torch.float32).reshape(H, W, 3)            # patch (r, c) carries its own id
    units = grid.reshape(H // 2, 2, W // 2, 2, 3).permute(0, 2, 1, 3, 4).reshape(-1, 4, 3)
    x = units[win].reshape(-1, 3)                                                    # what the merger receives
    ok(torch.equal(regroup(x, win, H, W, 0), x), "k=0 identity")
    def units_of(y):
        return y.reshape(-1, 4, 3)[torch.argsort(win)].reshape(H // 2, W // 2, 4, 3)
    nat, c2, c1 = units_of(x), units_of(regroup(x, win, H, W, 2)), units_of(regroup(x, win, H, W, 1))
    ok(torch.equal(c2[:-1], nat[1:]) and torch.equal(c2[-1], nat[-1]), "k=2 = natural units up one token row")
    ok(all(not torch.equal(c1[i], nat[j]) for i in range(H // 2 - 1) for j in range(H // 2)), "k=1 forms new groups")
    ok(torch.equal(c1[0, 0, 0], grid[1, 0]) and torch.equal(c1[0, 0, 2], grid[2, 0]), "k=1 unit (0,0) = patch rows 1-2")
    # mutants of regroup that the checks must kill
    def mut_inner_transposed(x, w, H, W, k):
        D = x.shape[-1]
        u = x.reshape(-1, 4, D)[torch.argsort(w)]
        g = u.reshape(H // 2, W // 2, 2, 2, D).permute(0, 3, 1, 2, 4).reshape(H, W, D)   # a and b swapped
        g = torch.cat([g[k:], g[H - k:]], 0)
        return g.reshape(H // 2, 2, W // 2, 2, D).permute(0, 2, 1, 3, 4).reshape(-1, 4, D)[w].reshape(-1, D)
    def mut_no_unwindow(x, w, H, W, k):
        D = x.shape[-1]
        g = x.reshape(H // 2, W // 2, 2, 2, D).permute(0, 2, 1, 3, 4).reshape(H, W, D)
        g = torch.cat([g[k:], g[H - k:]], 0)
        return g.reshape(H // 2, 2, W // 2, 2, D).permute(0, 2, 1, 3, 4).reshape(-1, D)
    def mut_shift_down(x, w, H, W, k):
        D = x.shape[-1]
        u = x.reshape(-1, 4, D)[torch.argsort(w)]
        g = u.reshape(H // 2, W // 2, 2, 2, D).permute(0, 2, 1, 3, 4).reshape(H, W, D)
        g = torch.cat([g[:k], g[:H - k]], 0)
        return g.reshape(H // 2, 2, W // 2, 2, D).permute(0, 2, 1, 3, 4).reshape(-1, 4, D)[w].reshape(-1, D)
    for name, m in (("inner order transposed", mut_inner_transposed), ("window order not undone", mut_no_unwindow),
                    ("shift down", mut_shift_down)):
        c2m = units_of(m(x, win, H, W, 2))
        if not (torch.equal(c2m[:-1], nat[1:]) and torch.equal(c2m[-1], nat[-1])):
            killed.append(name)
    ok(len(killed) == 3, f"regroup mutants killed: {killed}")

    # 2. the processor layout, on two real stimulus images (no resize, no reorder)
    recs = load_stimuli(a.stim)
    sm = smoke_images(recs)
    for r in sm[:2]:
        image, arr = load_image(r)
        inp = build_inputs(processor, image)
        check_processor(processor, inp, arr)
        n_ok += 1
    try:                                                    # mutant: a processor that resizes must be refused
        inp = processor(text=["<|vision_start|><|image_pad|><|vision_end|>x"],
                        images=[image.resize((560, 560))], return_tensors="pt")
        check_processor(processor, inp, arr)
        raise AssertionError("resize not refused")
    except RuntimeError:
        killed.append("processor resize")

    # 3. end to end on the tiny model, float32 CPU: identity, control embedding translation, k=1 change, score check
    tok_ans = lambda vs: [answer_ids(processor.tokenizer, v) for v in vs]
    res, fails, out = run_checks(model, processor, sm[:3], tok_ans)
    ok(not fails, f"tiny-model checks failed: {fails} {res}")
    ok(res["identity_max"] == 0.0, "hook k=0 identical to no hook")
    ok(res["emb_ctrl_rel"] < 1e-6, f"control embeddings = natural translated (float32): {res['emb_ctrl_rel']}")
    ok(res["emb_k1_rel_min"] > 1e-2, f"k=1 embeddings differ: {res['emb_k1_rel_min']}")
    ok(res["score_max"] < 1e-3 and res["argmax_disagree"] == 0, f"cached = full: {res['score_max']}")
    ok(len(out) == 9 and all(len(o["scores"]) == 6 for o in out), "records")
    # mutant: continuation without cache_position (positions restart) must break the score check
    global score_image
    real = score_image
    def mut_score(model, processor, rg, image, a_, variants, k, mode, ans):
        if mode != "cached":
            return real(model, processor, rg, image, a_, variants, k, mode, ans)
        inputs = {kk: v for kk, v in build_inputs(processor, image).items()}
        rg.k, rg.grid = k, inputs["image_grid_thw"]
        with torch.no_grad():
            o = model(**inputs, use_cache=True, logits_to_keep=1)
            lp0 = torch.log_softmax(o.logits[0, -1].float(), -1)
            cache, P, res_ = o.past_key_values, inputs["input_ids"].shape[1], []
            for ids in ans:
                s = float(lp0[ids[0]])
                if len(ids) > 1:
                    model.model.rope_deltas = None                    # positions recomputed from 0: the mutant
                    c = model(input_ids=torch.tensor([ids[:-1]]), past_key_values=cache, use_cache=True)
                    lp = torch.log_softmax(c.logits[0].float(), -1)
                    s += float(sum(lp[t, ids[t + 1]] for t in range(len(ids) - 1)))
                    cache.crop(P)
                res_.append(s)
        rg.grid = None
        return res_
    score_image = mut_score
    try:
        r2, _, _ = run_checks(model, processor, sm[:1], tok_ans)
        if r2["score_max"] > 1e-3:
            killed.append("positions restart after the prefix")
    finally:
        score_image = real
    # mutant: a hook that regroups by 3 rows for the control must fail the control translation check
    real_rg = regroup
    globals()["regroup"] = lambda x, w, H, W, k: real_rg(x, w, H, W, 3 if k == 2 else k)
    try:
        r3, f3, _ = run_checks(model, processor, sm[:1], tok_ans)
        if "CONTROL_EMB_FAIL" in f3:
            killed.append("control offset 3")
    finally:
        globals()["regroup"] = real_rg

    # 3b. the proof asked for in REG section 2: the merger INPUT captured inside the forward of the tiny model on a real
    # stimulus. k = 2 must equal the natural merger input translated by one token row (bottom row repeated); k = 1 must
    # not equal any translate of it.
    r0 = sm[0]
    image, arr = load_image(r0)
    inp = build_inputs(processor, image)
    rg = Regrouper(vis)
    cap = {}
    for k in CONDS:
        rg.k, rg.grid = k, inp["image_grid_thw"]
        with torch.no_grad():
            vis(inp["pixel_values"], grid_thw=inp["image_grid_thw"])
        cap[k] = rg.captured.reshape(-1, 4, rg.captured.shape[-1])[torch.argsort(win)].reshape(H // 2, W // 2, 4, -1)
    rg.remove()
    d2 = float((cap[2][:-1] - cap[0][1:]).abs().max())
    d2_last = float((cap[2][-1] - cap[0][-1]).abs().max())
    scale = float(cap[0].abs().max())
    n_rows = H // 2
    d1 = min(float((cap[1][:n_rows - j] - cap[0][j:]).abs().max()) for j in range(0, 3))   # vs translates by 0-2 rows
    ok(d2 == 0.0 and d2_last == 0.0, f"merger input k=2 is the exact translate: {d2}, {d2_last}")
    ok(d1 > 1e-2 * scale, f"merger input k=1 equals no translate of the natural input: {d1} vs scale {scale}")
    proof = {"merger_input_k2_vs_natural_up_one_token_row_maxabs": d2, "k2_last_row_vs_natural_last_row_maxabs": d2_last,
             "merger_input_k1_min_maxabs_over_translates": d1, "natural_maxabs": scale, "image": r0["id"]}

    # 4. writer: plain types only, NaN refused, sha sidecar
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "x.json")
        write_json(p, {"a": [1.5, 2], "b": "c"})
        ok(read_json_checked(p) == {"a": [1.5, 2], "b": "c"}, "writer round trip")
        for bad, name in ((float("nan"), "NaN"), (np.float32(1.0), "numpy scalar"), (torch.tensor(1.0), "tensor")):
            try:
                write_json(p, {"v": bad})
            except (ValueError, TypeError):
                killed.append("writer accepts " + name)
        open(p, "a").write(" ")
        ok(read_json_checked(p) is None, "edited file refused by its sidecar")
    expected = {"inner order transposed", "window order not undone", "shift down", "processor resize",
                "positions restart after the prefix", "control offset 3", "writer accepts NaN",
                "writer accepts numpy scalar", "writer accepts tensor"}
    ok(set(killed) == expected, f"mutants not killed: {expected - set(killed)}")
    import subprocess
    dec = subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, "decide.py"), "--selftest"],
                         capture_output=True, text=True)
    ok(dec.returncode == 0 and "decide selftest PASS" in dec.stdout, "decide.py selftest: " + dec.stderr[-300:])
    print("merger-input proof:", json.dumps(proof))
    print(dec.stdout.strip()[:400])
    print(f"SELFTEST PASS: {n_ok} checks, {len(killed)} of {len(expected)} mutants killed; tiny-model values "
          f"{ {k: res[k] for k in ('identity_max', 'emb_ctrl_rel', 'emb_k1_rel_min', 'score_max')} }; env {env}")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["selftest", "smoke", "run"])
    ap.add_argument("--model")
    ap.add_argument("--stim", default=os.path.join(PKG, "stimuli"))
    ap.add_argument("--out", default=os.path.join(PKG, "out"))
    ap.add_argument("--dry", action="store_true", help="laptop dry run: tiny random-weight model on CPU, no weights")
    ap.add_argument("--dry-families", type=int, default=2)
    a = ap.parse_args()
    if a.cmd != "selftest" and not a.model and not a.dry:
        raise SystemExit("--model is required")
    return {"selftest": cmd_selftest, "smoke": cmd_smoke, "run": cmd_run}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
