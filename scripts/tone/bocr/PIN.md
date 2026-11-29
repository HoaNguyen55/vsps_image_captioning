# B-OCR candidates (ruling CC-542 B05, CC-546 W2 and R2 O-10)

Fixed order: 1 `paddleocr_vi`, 2 `vietocr`, 3 `vintext_abcnet_d` ("not used": VinText is cleared, but no adapter is
written for it; it is written only if the first two fail, and then needs its own judge read). Each candidate has its
own venv, its own exact `requirements.txt` (every package pinned with hashes, resolved 2026-11-29 for python 3.12 on
x86_64 manylinux_2_28) and one adapter file with the contract of `jobs.bocr_call`:
`<venv>/bin/python -I -B adapter.py TASKS.json OUT.json`. No ViTextVQA output is read for the choice.

| | 1 paddleocr_vi | 2 vietocr |
|---|---|---|
| packages | paddleocr 3.7.0, paddlex 3.7.2 (ocr-core), paddlepaddle-gpu 3.3.1 (Paddle's cu126 index) | vietocr 0.3.13, torch 2.7.1+cpu, torchvision 0.22.1+cpu, and candidate 1's three packages for the detector |
| detector | PP-OCRv6_medium_det (what PaddleOCR 3.7.0 selects for `lang="vi"`), PaddleX OCR.yaml settings | the same, through candidate 1's adapter (sha pinned in the VietOCR adapter) |
| recogniser | PP-OCRv6_medium_rec (what `lang="vi"` selects), GPU 0 | VietOCR vgg_transformer, greedy, CPU |
| environment notes | | setuptools is held below 81 (80.10.2): `vietocr.tool.predictor` imports `gdown` 4.4.0, whose `__init__` imports `pkg_resources`, which setuptools 81+ no longer ships; gdown 4.4.0 exists only as an sdist, so pip builds it in the (networked) setup step. Torch is the CPU build: Paddle's CUDA 12.6 wheels pin NCCL 2.25.1 and no CUDA 12 torch build pins that version, so the two cannot share one CUDA 12 environment |
| images | decoded by PIL and handed to PaddleX as a BGR array (no EXIF rotation, the frame of the decoders and of `ctx.pil_size`; PaddleX's own path reader, cv2.imdecode, would rotate EXIF-tagged files) | the same; VietOCR crops that same PIL image |
| weights | Hugging Face PaddlePaddle/PP-OCRv6_medium_det @ 8e0f56fb2ef86b461d99cfc7ac5c137738985f61, PaddlePaddle/PP-OCRv6_medium_rec @ e5a92bcbc5cc1b494628e458d267778f0704fd7c (LFS sha256 and git blob sha1 pins in `fetch_weights.py`) | the detector files of column 1; vocr.vn `config/base.yml` (sha256 9c8283fa), `config/vgg-transformer.yml` (0df9feee), `vgg_transformer.pth` (151,815,373 bytes, last modified 2022-12-03; no upstream digest) |
| code licence (file read at the pin) | Apache-2.0: PaddleOCR LICENSE at tag v3.7.0 (sha256 3840c5c0), PaddleX LICENSE at v3.7.2 (accc36c8), Paddle LICENSE at v3.3.1 (ff6311c5) | VietOCR: the wheel's LICENSE file is the Apache-2.0 text (c71d239d), and its README says "Mình phát hành thư viện này dưới các điều khoản của Apache 2.0 license"; the wheel's PyPI classifier says "MIT License" (METADATA 5eedf71b). Both recorded; the LICENSE file is the one read |
| weights licence | `license: apache-2.0` in both model cards at the pinned revisions (det card 59f37b08, rec card 75ff9c48) | not stated for the weights file; the README (METADATA line 56) says "Pretrain model được cung cấp sẵn" (a pretrained model is provided) under the library's Apache-2.0 release. Whether that is "a licence allowing research use read at its pin" (B05) is for the judge read of W2 |

Reading found before any run (no model loaded): the recognition dictionary of PP-OCRv6_medium_rec
(`inference.yml`, PostProcess.character_dict, 18,708 entries, git blob c53a96fc) lacks 88 of the 134 precomposed
Vietnamese letters with a diacritic (47 of the 48 with a hook above or a dot below, only Ạ is present; the stacked
forms such as ấ, ầ, ế, ở, ặ, ệ; recounted by ruling CC-548) and holds no combining marks; latin_PP-OCRv5_mobile_rec
lacks 90. Candidate 1 therefore cannot output the smoke line
"Phở bò tái đặc biệt" and is expected to fail B05's smoke; it still runs first, and the smoke decides. VietOCR's
vocabulary (base.yml) holds every letter of the line.

## Setup on M_TONE (networked steps; before the B-OCR smoke; never inside a job)

```bash
apt-get install -y libgl1 libglib2.0-0t64 libgomp1   # cv2 wheels need libGL.so.1, paddle libgomp (not yet in the host bundle)
for C in paddleocr_vi vietocr; do
  python3.12 -m venv $V/$C
  $V/$C/bin/python -m pip install --no-deps --require-hashes -r $R/scripts/tone/bocr/$C/requirements.txt
  $V/$C/bin/python -m pip freeze | sha256sum                  # -> bocr.pin.venv_freeze_sha256 if chosen
  python3 -I -B $R/scripts/tone/bocr/fetch_weights.py $C $V/$C  # prints SHA256SUMS and weights_sha256
done
sha256sum $R/scripts/tone/bocr/*/adapter.py
```

`$V` is a folder outside `$S`, `$O` and the repository. Each candidate's weights land in `$V/<name>/bocr_weights`
(the adapter reads only that folder, found from its own python) and PaddleX's cache in `$V/<name>/bocr_cache`.
Then fill, per candidate in this order, `bocr_smoke.candidates[i]` = {python `$V/<name>/bin/python`, path
`$R/scripts/tone/bocr/<name>/adapter.py`, sha256 of that file} and run `jobs bocr-smoke` (RUN_NOTE section 3).
For the chosen candidate fill `bocr.choice` (its name), `bocr.adapter` (= its smoke entry) and `bocr.pin`:
package (the candidate's packages and versions above), version, weights_sha256 (the sha256 of its
`bocr_weights/SHA256SUMS`), weights_path (`$V/<name>/bocr_weights`), venv_freeze_sha256, licence (the two licence
rows above, code and weights). Re-run the host self-test afterwards: the decode venv's freeze must still be 685ffe2a.
