"""B-OCR candidate 1 of B05 (rulings CC-542, CC-546 W2): PaddleOCR 3.7.0 with the models its lang="vi" selects
(paddleocr/_pipelines/ocr.py _get_ocr_model_names: "vi" is a PP-OCRv6 language -> PP-OCRv6_medium_det +
PP-OCRv6_medium_rec), detection settings of PaddleX 3.7.2 configs/pipelines/OCR.yaml, GPU 0, no document
orientation, unwarping or text-line orientation models.

    <venv>/bin/python -I -B adapter.py TASKS.json OUT.json          (the contract of tone/jobs.py bocr_call)

TASKS = {"words": [image paths], "read": {key: image path}}; OUT = {"words": {path: [[quad, text], ...]},
"read": {key: text}}. words = every detected text box of the image (PP-OCR detects text lines) with its quad in the
image's own pixels (decoded by PIL, no EXIF rotation) and its recognised text; read = the same detector and recogniser on the crop, texts joined by one
space in the detector's sorted order (top to bottom, then left to right). Texts are NFC.

Reads only TASKS.json and the images it names; writes only OUT.json (and PaddleX's cache under <venv>/bocr_cache).
Weights only from <venv>/bocr_weights (filled by ../fetch_weights.py in the setup step): its SHA256SUMS must list
exactly WEIGHT_FILES, every file must match, and the LFS weights must equal the revision pins below. The network is
closed in-process before PaddleOCR is imported; HF_HUB_OFFLINE=1 is required. Heavy imports sit inside functions,
so the self-tests load this file with fakes."""
import hashlib
import json
import os
import socket
import sys
import unicodedata
from pathlib import Path

DET, REC = "PP-OCRv6_medium_det", "PP-OCRv6_medium_rec"
DET_ARGS = {"limit_side_len": 64, "limit_type": "min", "thresh": 0.3, "box_thresh": 0.6, "unclip_ratio": 1.5}
DEVICE = "gpu:0"
MODEL_FILES = ("inference.json", "inference.pdiparams", "inference.yml")
LFS_PINS = {  # huggingface.co/PaddlePaddle/<model> at the revisions of ../PIN.md (tree API lfs sha256)
    f"{DET}/inference.pdiparams": "85218d2e3d98f5a21c58b4220627be923a97aee5db3cc71f39536ab31ac53960",
    f"{REC}/inference.pdiparams": "1b01c79a914587933f615569e75de54f2e638ebb5d3f3b3c1b38c24ede8c7319",
}
WEIGHT_FILES = tuple(f"{m}/{f}" for m in (DET, REC) for f in MODEL_FILES)


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def close_network() -> None:
    def no_net(*_a, **_k):
        raise OSError("network closed in the B-OCR adapter (weights load from bocr_weights only)")

    socket.socket.connect = no_net
    socket.socket.connect_ex = no_net
    socket.create_connection = no_net


def venv_dir() -> Path:
    """<venv> of the running python (<venv>/bin/python): weights and caches live beside this candidate's venv."""
    return Path(sys.executable).parent.parent


def check_weights(wdir: Path, names, pins: dict) -> str:
    """Refuse unless wdir/SHA256SUMS lists exactly names, every file matches it and every pin agrees; returns the
    sha256 of SHA256SUMS (bocr.pin.weights_sha256)."""
    sums = wdir / "SHA256SUMS"
    if not sums.is_file():
        raise SystemExit(f"no {sums}: run fetch_weights.py in the setup step (no download at run time)")
    rows = {n: h for h, n in (x.split("  ", 1) for x in sums.read_text(encoding="utf-8").splitlines() if x.strip())}
    if set(rows) != set(names):
        raise SystemExit(f"SHA256SUMS lists {sorted(rows)}, expected {sorted(names)}")
    bad = [n for n, h in rows.items() if pins.get(n, h) != h or sha256(wdir / n) != h]
    if bad:
        raise SystemExit(f"weights differ from their sums or pins: {bad}")
    return sha256(sums)


def nfc(t: str) -> str:
    return unicodedata.normalize("NFC", t)


def quad(poly) -> list:
    return [[int(x), int(y)] for x, y in poly]


def prepare_env(venv: Path) -> None:
    if os.environ.get("HF_HUB_OFFLINE") != "1":
        raise SystemExit("HF_HUB_OFFLINE=1 is required")
    os.environ["PADDLE_PDX_CACHE_HOME"] = str(venv / "bocr_cache")
    os.environ["PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK"] = "True"


def load_det(wdir: Path):
    """PP-OCRv6_medium_det alone, with the OCR pipeline's detection settings (candidate 2 reuses it)."""
    from paddleocr import TextDetection

    return TextDetection(model_name=DET, model_dir=str(wdir / DET), device=DEVICE, **DET_ARGS)


def sort_quads(polys) -> list:
    """PaddleX 3.7.2 SortQuadBoxes: by the first point's (y, x), then neighbours within 10 px of y left to right."""
    b = sorted((quad(p) for p in polys), key=lambda q: (q[0][1], q[0][0]))
    for i in range(len(b) - 1):
        for j in range(i, -1, -1):
            if abs(b[j + 1][0][1] - b[j][0][1]) < 10 and b[j + 1][0][0] < b[j][0][0]:
                b[j], b[j + 1] = b[j + 1], b[j]
            else:
                break
    return b


def load(wdir: Path):
    from paddleocr import PaddleOCR

    return PaddleOCR(text_detection_model_name=DET, text_detection_model_dir=str(wdir / DET),
                     text_recognition_model_name=REC, text_recognition_model_dir=str(wdir / REC),
                     use_doc_orientation_classify=False, use_doc_unwarping=False, use_textline_orientation=False,
                     device=DEVICE, **{f"text_det_{k}": v for k, v in DET_ARGS.items()})


def bgr(img):
    """PaddleX's BGR array of a PIL image. Images are decoded by PIL, as the pinned decoder and ctx.pil_size do (no
    EXIF rotation); PaddleX's own path reader (cv2.imdecode) would rotate EXIF-tagged files out of that frame."""
    import numpy as np

    return np.ascontiguousarray(np.asarray(img.convert("RGB"))[:, :, ::-1])


def lines(model, path: str) -> list:
    """[[quad, text], ...] in the pipeline's own sorted order."""
    from PIL import Image

    r = model.predict(bgr(Image.open(path)))[0]
    return [[quad(p), nfc(t)] for p, t in zip(r["rec_polys"], r["rec_texts"], strict=True)]


def answer(tasks: dict, lines_of) -> dict:
    return {"words": {p: lines_of(p) for p in tasks["words"]},
            "read": {k: " ".join(t.strip() for _q, t in lines_of(p) if t.strip()) for k, p in tasks["read"].items()}}


def serve(argv, names, pins, load_fn, lines_fn) -> None:
    """The adapter contract for one candidate: env check, network closed, weights checked, one model load."""
    venv = venv_dir()
    prepare_env(venv)
    close_network()
    tasks_path, out_path = map(Path, argv[1:3])
    tasks = json.loads(tasks_path.read_text(encoding="utf-8"))
    wdir = venv / "bocr_weights"
    check_weights(wdir, names, pins)
    model = load_fn(wdir)
    out_path.write_text(json.dumps(answer(tasks, lambda p: lines_fn(model, p)), ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    serve(sys.argv, WEIGHT_FILES, LFS_PINS, load, lines)
