"""C-VCD of E-B4 (CODE_NEEDS C08) with ERRATUM_O31_6 E6-7.2 / C4 option B (C30), ERRATUM_O31_7 CD-8 (C55) and M8's
alpha arms (C45): FAIR's VCD port (scripts/baselines.py 1b7bf812) inside the O31 decoder. Ported from pkg3.

Settings fixed by E-B4: alpha 1, beta 0.1 (adaptive plausibility on the original stream), diffusion noise step 500 of
the port's 1,000-step linear schedule, noise seed 42 per image, greedy over the contrastive logits, batch 1, 160 new
tokens, the bf16 base and processor of decode.load_student, the S0 prompt. The noise is the port's own
diffusion_noise, executed from the sha-checked file (not imported, so the port's KTVIC loader never runs). The two
streams are stepped through prepare_inputs_for_generation as in the port (its M-RoPE note). Token ids follow
decode.until_eos: the stop token is kept, hit_max when 160 tokens pass without one.
C30 (option B, C4 option A rejected): the noise is the port's, byte-identical; the run record names NOISE_FORM.
C55 (CD-8): the processor must be decode.load_student's (min_pixels 256 x 28 x 28, max_pixels 512 x 28 x 28: at most 512
visual tokens); the run record holds visual_tokens. A 1,024-token processor refuses.
C45 (M8): only the arms of M8_ARMS change alpha; beta, the noise, the prompt and every other setting stay registered.
"""
from __future__ import annotations

import ast
import hashlib

from . import decode, repo

PORT, PORT_SHA = "scripts/baselines.py", "1b7bf8126414f136e702f37d3bda14f5a04cb8881a0fcd0a95ad51602f17b2ae"
SETTINGS = {"alpha": 1.0, "beta": 0.1, "t_step": 500, "seed": 42, "batch": 1,
            "max_new_tokens": decode.SETTINGS["max_new_tokens"]}
NOISE_FORM = "port: scripts/baselines.py diffusion_noise at 1b7bf812 (C4 option B)"
M8_ARMS = {"C-VCD@a0.5": 0.5, "C-VCD@a2": 2.0}  # ERRATUM_O31_7 E7-14 M8 (the C-DeCo arms wait for C09)
P = 28 * 28


def visual_budget(processor) -> int:
    """CD-8: the decode.py image budget, read from the processor itself; anything else refuses."""
    ip = getattr(processor, "image_processor", None)
    mn, mx = getattr(ip, "min_pixels", None), getattr(ip, "max_pixels", None)
    if (mn, mx) != (decode.SETTINGS["min_pixels"], decode.SETTINGS["max_pixels"]):
        raise SystemExit("REFUSED C-VCD decodes with decode.py's image budget (at most 512 visual tokens, CD-8)")
    return mx // P


def alpha_of(arm: str) -> float:
    """The registered row runs at alpha 1; M8's arms at their own alpha; no other value is accepted."""
    if arm == "C-VCD":
        return SETTINGS["alpha"]
    if arm not in M8_ARMS:
        raise SystemExit(f"REFUSED {arm!r} is not C-VCD or one of M8's arms {sorted(M8_ARMS)}")
    return M8_ARMS[arm]


def port_noise():
    """The port's diffusion_noise(image, t_step=500, t_total=1000, seed=42), from the pinned file."""
    raw = (repo() / PORT).read_bytes()
    if hashlib.sha256(raw).hexdigest() != PORT_SHA:
        raise SystemExit(f"FAULT {PORT} differs from its pin 1b7bf812")
    fn = [n for n in ast.parse(raw.decode("utf-8")).body if isinstance(n, ast.FunctionDef) and n.name == "diffusion_noise"]
    ns: dict = {}
    exec(compile(ast.Module(body=fn, type_ignores=[]), PORT, "exec"), ns)  # noqa: S102 - the pinned port's own code
    return ns["diffusion_noise"]


def noisy(image, t_step: int = SETTINGS["t_step"], seed: int = SETTINGS["seed"]):
    """The noised image of one input: the port's diffusion_noise at step t_step with the fixed seed."""
    return port_noise()(image, t_step=t_step, seed=seed)


def next_token(la, lb, alpha: float, beta: float) -> int:
    """The port's step: keep tokens with p_orig >= beta * max p_orig; argmax of (1 + alpha) l_orig - alpha l_noise."""
    import torch

    pa = torch.softmax(la, dim=-1)
    keep = pa >= beta * pa.max()
    cd = (1.0 + alpha) * la - alpha * lb
    return int(cd.masked_fill(~keep, float("-inf")).argmax(dim=-1))


def make_vcd_generate(model, processor, prompt: str, alpha: float = SETTINGS["alpha"], beta: float = SETTINGS["beta"],
                      t_step: int = SETTINGS["t_step"], seed: int = SETTINGS["seed"],
                      max_new_tokens: int = SETTINGS["max_new_tokens"]):
    """gen([image]) -> [(token_ids, caption, hit_max)], batch 1 only (decode.run's gen interface)."""
    import torch

    port_noise()  # the pinned port is checked before the first image
    gc = model.generation_config
    stop = set([gc.eos_token_id] if isinstance(gc.eos_token_id, int) else list(gc.eos_token_id or []))
    if gc.pad_token_id is not None:
        stop.add(gc.pad_token_id)
    messages = [{"role": "user", "content": [{"type": "image"}, {"type": "text", "text": prompt}]}]
    text = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)

    def stream(image):
        inp = processor(text=[text], images=[image], return_tensors="pt").to(model.device)
        return {"input_ids": inp["input_ids"], "attention_mask": inp["attention_mask"],
                "pixel_values": inp.get("pixel_values"), "image_grid_thw": inp.get("image_grid_thw"), "past": None}

    def step_logits(st):
        n = st["input_ids"].shape[1]
        kw = dict(attention_mask=st["attention_mask"], use_cache=True)
        if st["past"] is None:
            kw.update(pixel_values=st["pixel_values"], image_grid_thw=st["image_grid_thw"],
                      cache_position=torch.arange(n, device=st["input_ids"].device))
            prep = model.prepare_inputs_for_generation(st["input_ids"], **kw)
        else:
            kw["cache_position"] = torch.tensor([n - 1], device=st["input_ids"].device)
            prep = model.prepare_inputs_for_generation(st["input_ids"], past_key_values=st["past"], **kw)
        out = model(**prep)
        st["past"] = out.past_key_values
        return out.logits[:, -1, :].float()

    def gen(images):
        if len(images) != 1:
            raise SystemExit("REFUSED C-VCD decodes at batch 1 (E-B4)")
        sa, sb = stream(images[0]), stream(noisy(images[0], t_step, seed))
        toks: list[int] = []
        with torch.no_grad():
            la, lb = step_logits(sa), step_logits(sb)
            while len(toks) < max_new_tokens:
                nxt = next_token(la, lb, alpha, beta)
                toks.append(nxt)
                if nxt in stop:
                    break
                step = torch.tensor([[nxt]], device=model.device)
                for st in (sa, sb):
                    st["input_ids"] = torch.cat([st["input_ids"], step], dim=1)
                    st["attention_mask"] = torch.cat([st["attention_mask"], st["attention_mask"].new_ones((1, 1))], dim=1)
                la, lb = step_logits(sa), step_logits(sb)
        hit = bool(toks) and toks[-1] not in stop and len(toks) == max_new_tokens
        return [(toks, processor.batch_decode([toks], skip_special_tokens=True)[0].strip(), hit)]
    return gen
