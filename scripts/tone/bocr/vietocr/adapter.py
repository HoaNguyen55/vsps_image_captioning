"""B-OCR candidate 2 of B05 (rulings CC-542, CC-546 W2): the VietOCR 0.3.13 recogniser (vgg_transformer, greedy
decoding as base.yml's predictor.beamsearch False) on the text boxes of candidate 1's detector (PP-OCRv6_medium_det
with the same settings, loaded from ../paddleocr_vi/adapter.py, whose sha256 is pinned below). VietOCR has no
detector of its own; the detector choice is a reading (OPEN.txt O-10). The recogniser runs on the CPU (torch CPU
build): Paddle's CUDA 12.6 wheels and every CUDA 12 torch build pin different NCCL versions (../PIN.md).

    <venv>/bin/python -I -B adapter.py TASKS.json OUT.json          (the contract of tone/jobs.py bocr_call)

Same output as candidate 1: each detected box's quad (image pixels) with VietOCR's reading of its axis-aligned
bounding rectangle; read joins a crop's box texts by one space in the detector's sorted order; texts are NFC.
Weights only from <venv>/bocr_weights (../fetch_weights.py): the detector files and VietOCR's two config files and
weights; VietOCR's own downloads are never reached (configs read from local files, weights a local path, the VGG
backbone built with pretrained False)."""
import hashlib
import importlib.util
import sys
from pathlib import Path

DET_ADAPTER = Path(__file__).resolve().parent.parent / "paddleocr_vi" / "adapter.py"
DET_ADAPTER_SHA = "47a938391e02bace7abc0719b93b307508325ba0daae80a7d9821a85c3bf5577"
CFG_PINS = {  # vocr.vn/data/vietocr/config/<file>, read 2026-11-29 (../PIN.md)
    "vietocr/base.yml": "9c8283fadb950f06f5d3400475f80d5355700ff315c9c48b7875e6ea66647d1c",
    "vietocr/vgg-transformer.yml": "0df9feee197754c7381871e5dfd07c6f3e292a4853eece6f1af240923e57c907",
}
REC_DEVICE = "cpu"


def det_adapter():
    if hashlib.sha256(DET_ADAPTER.read_bytes()).hexdigest() != DET_ADAPTER_SHA:
        raise SystemExit("paddleocr_vi/adapter.py differs from the pin of the VietOCR adapter")
    spec = importlib.util.spec_from_file_location("bocr_paddleocr_vi", DET_ADAPTER)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


P = det_adapter()
WEIGHT_FILES = tuple(f"{P.DET}/{f}" for f in P.MODEL_FILES) + tuple(CFG_PINS) + ("vietocr/vgg_transformer.pth",)
PINS = {k: v for k, v in {**P.LFS_PINS, **CFG_PINS}.items() if k in WEIGHT_FILES}


def config(wdir: Path) -> dict:
    """base.yml updated by vgg-transformer.yml (VietOCR's Cfg.load_config_from_name, from local files)."""
    import yaml

    cfg = yaml.safe_load((wdir / "vietocr/base.yml").read_text(encoding="utf-8"))
    cfg.update(yaml.safe_load((wdir / "vietocr/vgg-transformer.yml").read_text(encoding="utf-8")))
    cfg["cnn"]["pretrained"] = False  # True would fetch torchvision's ImageNet VGG; the trained weights replace it
    cfg["weights"] = str(wdir / "vietocr/vgg_transformer.pth")
    cfg["device"] = REC_DEVICE
    return cfg


def load(wdir: Path):
    from vietocr.tool.predictor import Predictor

    return P.load_det(wdir), Predictor(config(wdir))


def box(q, size) -> tuple:
    xs, ys = [p[0] for p in q], [p[1] for p in q]
    return max(0, min(xs)), max(0, min(ys)), min(size[0], max(xs)), min(size[1], max(ys))


def lines(model, path: str) -> list:
    from PIL import Image

    det, rec = model
    img = Image.open(path).convert("RGB")
    quads = P.sort_quads(det.predict(P.bgr(img))[0]["dt_polys"])
    rects = [box(q, img.size) for q in quads]
    keep = [i for i, r in enumerate(rects) if r[2] > r[0] and r[3] > r[1]]
    texts = dict(zip(keep, rec.predict_batch([img.crop(rects[i]) for i in keep]) if keep else [], strict=True))
    return [[q, P.nfc(texts.get(i, ""))] for i, q in enumerate(quads)]


if __name__ == "__main__":
    P.serve(sys.argv, WEIGHT_FILES, PINS, load, lines)
