"""B-OCR setup step (networked; on M_TONE before the B-OCR smoke, never inside a job): fetch one candidate's weights
into <venv>/bocr_weights, check each file against its upstream digest, and write SHA256SUMS.

    python3 -I -B fetch_weights.py paddleocr_vi|vietocr <venv>

Hugging Face files are read at fixed revisions (public repositories, no token): LFS files by their sha256, the
others by their git blob sha1, both from the repositories' tree API. VietOCR's config files have sha256 pins;
its weights file has only a size pin (no upstream digest), so its sha256 is the one recorded in SHA256SUMS here,
and the sha256 of SHA256SUMS goes to bocr.pin.weights_sha256. Prints file names and hashes only."""
import hashlib
import sys
import urllib.request
from pathlib import Path

HF = "https://huggingface.co/PaddlePaddle/{m}/resolve/{rev}/{f}"
REV = {"PP-OCRv6_medium_det": "8e0f56fb2ef86b461d99cfc7ac5c137738985f61",
       "PP-OCRv6_medium_rec": "e5a92bcbc5cc1b494628e458d267778f0704fd7c"}
HF_FILES = {  # (model, file): (size, kind, digest)
    ("PP-OCRv6_medium_det", "inference.json"): (312150, "blob", "548f60c00e9303a0323feceeae460256576671a6"),
    ("PP-OCRv6_medium_det", "inference.pdiparams"):
        (61960476, "sha256", "85218d2e3d98f5a21c58b4220627be923a97aee5db3cc71f39536ab31ac53960"),
    ("PP-OCRv6_medium_det", "inference.yml"): (886, "blob", "1c5c05809877e4c7385f899019fff0ac9017ca80"),
    ("PP-OCRv6_medium_rec", "inference.json"): (221814, "blob", "9e0192344de3b69dacdb19dd735efbd06bd852f9"),
    ("PP-OCRv6_medium_rec", "inference.pdiparams"):
        (76465087, "sha256", "1b01c79a914587933f615569e75de54f2e638ebb5d3f3b3c1b38c24ede8c7319"),
    ("PP-OCRv6_medium_rec", "inference.yml"): (150580, "blob", "c53a96fcd315a86cb4748d2746f3d90941e1c6d8"),
}
VOCR = "https://vocr.vn/data/vietocr/{f}"
VOCR_FILES = {  # file: (url path, size, kind, digest)
    "base.yml": ("config/base.yml", None, "sha256", "9c8283fadb950f06f5d3400475f80d5355700ff315c9c48b7875e6ea66647d1c"),
    "vgg-transformer.yml": ("config/vgg-transformer.yml", None, "sha256",
                            "0df9feee197754c7381871e5dfd07c6f3e292a4853eece6f1af240923e57c907"),
    "vgg_transformer.pth": ("vgg_transformer.pth", 151815373, None, None),
}
DET_ONLY = [k for k in HF_FILES if k[0] == "PP-OCRv6_medium_det"]
PLAN = {
    "paddleocr_vi": [(f"{m}/{f}", HF.format(m=m, rev=REV[m], f=f), *HF_FILES[m, f]) for m, f in HF_FILES],
    "vietocr": [(f"{m}/{f}", HF.format(m=m, rev=REV[m], f=f), *HF_FILES[m, f]) for m, f in DET_ONLY]
    + [(f"vietocr/{f}", VOCR.format(f=u), size, kind, dig) for f, (u, size, kind, dig) in VOCR_FILES.items()],
}


def digest(kind: str, b: bytes) -> str:
    if kind == "blob":
        return hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()
    return hashlib.sha256(b).hexdigest()


def fetch(name: str, url: str, size, kind, want, wdir: Path) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "tone-bocr-fetch"})
    with urllib.request.urlopen(req, timeout=120) as r:
        b = r.read()
    if size is not None and len(b) != size:
        raise SystemExit(f"{name}: {len(b)} bytes, pinned {size}")
    if kind is not None and digest(kind, b) != want:
        raise SystemExit(f"{name}: {kind} differs from its pin")
    out = wdir / name
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.name + ".part")
    tmp.write_bytes(b)
    tmp.replace(out)
    return hashlib.sha256(b).hexdigest()


def main() -> None:
    cand, venv = sys.argv[1], Path(sys.argv[2])
    wdir = venv / "bocr_weights"
    if (wdir / "SHA256SUMS").exists():
        raise SystemExit(f"{wdir}/SHA256SUMS exists: the weights are fetched once per venv")
    rows = sorted((name, fetch(name, *rest, wdir)) for name, *rest in PLAN[cand])
    sums = "".join(f"{h}  {n}\n" for n, h in rows)
    (wdir / "SHA256SUMS").write_text(sums, encoding="utf-8")
    print(sums, end="")
    print(f"weights_sha256 (sha256 of SHA256SUMS) {hashlib.sha256(sums.encode()).hexdigest()}")


if __name__ == "__main__":
    main()
