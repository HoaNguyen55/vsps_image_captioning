"""Vintern-1B-v3_5 first-step yes/no probe (host GPU only), vendored from rescap/vlm/vintern.py (sha dbde92aa).

InternVL preprocessing (448-px tiles, dynamic tiling with thumbnail, max 4 tiles as the m0 registry), and the
model's own chat() template; chat()'s language-model generate is wrapped for the call to return the scores of the
first step. Generation config = m0.GEN_CFG (max_new_tokens 1, greedy, one beam, repetition_penalty 1.05).
"""
from __future__ import annotations

IMAGENET_MEAN, IMAGENET_STD = (0.485, 0.456, 0.406), (0.229, 0.224, 0.225)
GEN_CFG = {"max_new_tokens": 1, "do_sample": False, "num_beams": 1, "repetition_penalty": 1.05}


def _closest_aspect_ratio(aspect_ratio, target_ratios, width, height, image_size):
    best_diff, best, area = float("inf"), (1, 1), width * height
    for ratio in target_ratios:
        diff = abs(aspect_ratio - ratio[0] / ratio[1])
        if diff < best_diff:
            best_diff, best = diff, ratio
        elif diff == best_diff and area > 0.5 * image_size**2 * ratio[0] * ratio[1]:
            best = ratio
    return best


def dynamic_preprocess(image, min_num=1, max_num=12, image_size=448, use_thumbnail=True):
    width, height = image.size
    target_ratios = sorted({(i, j) for n in range(min_num, max_num + 1) for i in range(1, n + 1)
                            for j in range(1, n + 1) if min_num <= i * j <= max_num}, key=lambda x: x[0] * x[1])
    ratio = _closest_aspect_ratio(width / height, target_ratios, width, height, image_size)
    tw, th = image_size * ratio[0], image_size * ratio[1]
    resized = image.resize((tw, th))
    cols = tw // image_size
    tiles = [resized.crop(((k % cols) * image_size, (k // cols) * image_size,
                           (k % cols + 1) * image_size, (k // cols + 1) * image_size)) for k in range(ratio[0] * ratio[1])]
    if use_thumbnail and len(tiles) != 1:
        tiles.append(image.resize((image_size, image_size)))
    return tiles


class VinternProbe:  # pragma: no cover - host GPU
    def __init__(self, snapshot, max_tiles: int = 4, input_size: int = 448):
        import torch
        import torchvision.transforms as T
        from torchvision.transforms.functional import InterpolationMode
        from transformers import AutoModel, AutoTokenizer

        self.torch, self.max_tiles, self.size = torch, max_tiles, input_size
        self.model = AutoModel.from_pretrained(snapshot, torch_dtype=torch.bfloat16, low_cpu_mem_usage=True,
                                               trust_remote_code=True).eval().to("cuda")
        self.tok = AutoTokenizer.from_pretrained(snapshot, trust_remote_code=True, use_fast=False)
        self.tf = T.Compose([T.Lambda(lambda im: im.convert("RGB")),
                             T.Resize((input_size, input_size), interpolation=InterpolationMode.BICUBIC),
                             T.ToTensor(), T.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD)])

    def first_step(self, image, question: str, yes: list[int], no: list[int]):
        torch = self.torch
        pv = torch.stack([self.tf(t) for t in dynamic_preprocess(image, max_num=self.max_tiles, image_size=self.size)])
        pv = pv.to(torch.bfloat16).to("cuda")
        lm, captured = self.model.language_model, {}
        original = lm.generate

        def generate(*args, **kwargs):
            kwargs.update(output_scores=True, return_dict_in_generate=True)
            out = original(*args, **kwargs)
            captured["scores"] = out.scores
            return out.sequences
        lm.generate = generate
        try:
            self.model.chat(self.tok, pv, f"<image>\n{question}", dict(GEN_CFG))
        finally:
            lm.generate = original
        pr = torch.softmax(captured["scores"][0][0].float(), dim=-1)
        return pr[yes].sum().item(), pr[no].sum().item(), self.tok.decode([int(pr.argmax())]).strip()
