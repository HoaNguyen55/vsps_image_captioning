"""Stub `torch` and `transformers` for offline tests: numpy-backed tensors, a model that counts its loads, a processor
that remembers the last prompt. install() puts them in sys.modules before any package module imports them."""
import contextlib
import json
import sys
import types

import numpy as np

LOADS = {"model": 0, "processor": 0}
DEVICE = {"name": "NVIDIA GeForce RTX 4090"}
VOCAB = 40
WORDS = ["<pad>", "Yes", "yes", " Yes", " yes", "No", "no", " No", " no", "Có", "có", " Có", " có",
         "Không", "không", " Không", " không"]


class T:
    def __init__(self, a):
        self.a = np.asarray(a)

    def __getitem__(self, k):
        if isinstance(k, list):
            k = np.array(k)
        if isinstance(k, tuple):
            k = tuple(x.a if isinstance(x, T) else x for x in k)
        return T(self.a[k])

    @property
    def shape(self):
        return self.a.shape

    def float(self):
        return T(self.a.astype(float))

    def sum(self, *a, **k):
        return T(self.a.sum(*a, **k))

    def item(self):
        return self.a.item()

    def argmax(self, *a, **k):
        return T(self.a.argmax(*a, **k))

    def tolist(self):
        return self.a.tolist()

    def __int__(self):
        return int(self.a)

    def to(self, *a, **k):
        return self


class Batch(dict):
    def __getattr__(self, k):
        return self[k]

    def to(self, *a, **k):
        return self


class Tok:
    def encode(self, w, add_special_tokens=False):
        return [WORDS.index(w)]

    def decode(self, ids):
        return WORDS[ids[0]] if ids[0] < len(WORDS) else "x"


class Proc:
    def __init__(self, kw):
        self.kw, self.tokenizer, self.last = kw, Tok(), ""

    def apply_chat_template(self, msgs, tokenize=False, add_generation_prompt=True, **kw):
        self.last = next(c["text"] for c in msgs[0]["content"] if c["type"] == "text")
        if tokenize:
            return Batch(input_ids=T(np.zeros((1, 5), int)), pixel_values=T(np.zeros((1, 3))), lang=self.lang())
        return "TEXT"

    def lang(self):
        return "vi" if "Chỉ trả lời" in self.last else "en"

    def __call__(self, text=None, images=None, return_tensors=None, padding=None):
        return Batch(input_ids=T(np.zeros((1, 5), int)), image_grid_thw=T([[1, 24, 32]]), lang=self.lang())

    def batch_decode(self, ids, skip_special_tokens=True, **kw):
        if self.last.startswith("Locate every"):
            return ['```json\n[{"bbox_2d": [10, 10, 60, 60], "label": "x"}]\n```']
        return [f"cap:{self.last}"]


class Model:
    device, dtype = "cpu", "bf16"

    def eval(self):
        return self

    def generate(self, input_ids=None, max_new_tokens=1, do_sample=False, min_new_tokens=None, **kw):
        return T(np.ones((1, input_ids.shape[1] + (min_new_tokens or 7)), int))

    def __call__(self, lang="en", **enc):
        logits = np.zeros((1, 5, VOCAB))
        y = 1 if lang == "en" else 9
        logits[0, -1, y:y + 4] = 5.0  # the question language's yes tokens
        logits[0, -1, y + 4:y + 8] = 3.0  # its no tokens: yes+no mass about 0.95, p(yes) about 0.88
        return types.SimpleNamespace(logits=T(logits))


def _load_model(*a, **k):
    LOADS["model"] += 1
    return Model()


def _load_proc(*a, **k):
    LOADS["processor"] += 1
    return Proc(k)


def install(version="4.51.3"):
    torch = types.ModuleType("torch")
    torch.bfloat16, torch.float32 = "bf16", "f32"
    torch.no_grad = contextlib.nullcontext
    torch.softmax = lambda t, dim=-1: T(np.exp(t.a - t.a.max()) / np.exp(t.a - t.a.max()).sum())
    torch.cuda = types.SimpleNamespace(reset_peak_memory_stats=lambda: None, max_memory_allocated=lambda: 2**30,
                                       get_device_name=lambda i=0: DEVICE["name"])
    tf = types.ModuleType("transformers")
    tf.__version__ = version
    for name in ("Qwen2_5_VLForConditionalGeneration", "AutoModelForImageTextToText", "AutoModel"):
        setattr(tf, name, types.SimpleNamespace(from_pretrained=_load_model))
    tf.AutoProcessor = types.SimpleNamespace(from_pretrained=_load_proc)
    sys.modules["torch"], sys.modules["transformers"] = torch, tf
    LOADS.update(model=0, processor=0)
    return tf


def _unused():  # keeps json imported for callers that dump fake outputs
    return json
