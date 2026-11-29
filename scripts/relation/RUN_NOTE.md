# RELATION: run note for a fresh rented host (one 24 GB card, CUDA 12.x; a 4090 is recommended, section 8 of the registration)

Binding text: `../PILOT_PREREG.md`. Nothing here may run before the coordinator's go, the ledger line of `../LEDGER_LINE_REQUEST.md` and the items of section 10 of the registration. Every command runs inside `tmux`; logs print counts and times only. `$WORK` is the job folder on the host and `$IN` the folder of staged inputs.

## 0. Inputs (staged by the coordinator, each checked against its sha256 before step 4)

| file under `$IN` | source | sha256 |
|---|---|---|
| `vsr/random_train.jsonl`, `random_dev.jsonl`, `random_test.jsonl` | public, github.com/cambridgeltl/visual-spatial-reasoning (Apache-2.0) | `8b725a8621f2d0f94745f1fefdcf3ff8a7eb96fd358676296ff9c9a4ff463c6e`, `90de24b811597a913310d043758f1119a1ba9ebf1b1ca8f1e27c4907f01980d4`, `8ade82a0b93ac9dc1e53f6cf1f11e9d5536776a3715102b6b4d27d4f81d551cc` |
| `dataset_coco.zip` (Karpathy splits) | public | `4cfd70132527b80933105e5829dc9034eaab9573482e2e680abbab6130244817` |
| `annotations_trainval2014.zip` | public, images.cocodataset.org | `031296bbc80c45a1d1f76bf9a90ead27e94e99ec629208449507a4917a3bf009` |
| `drop_ids.txt` (every UIT-ViIC id: train pool, val 924, test 231; one id per line) | group store, by the coordinator under the ledger line | slot |
| `m0_dev_touched_ids.txt` (kept and counted) | group store (M0 folder) | `91db7e2fbb3d479f79ed19fca4aa100399730910cd7511f832576350f26f9b63` |
| `coco_train2014/COCO_train2014_*.jpg` (the VSR images of Karpathy train after the drop) | group store or public train2014 | slot: per-image sha in `images.sha256` |
| `images.sha256` | written by the coordinator | slot |

## 1. System packages
`bash scripts/host_bundle/install_system.sh base gpu` as root; a job starts only on `VERIFY CLEAN`.

## 2. Code and two clean venvs (pins exist for Python 3.12; the non-torch pins resolve without conflict in a laptop `pip install --dry-run` of 2026-11-29: venv A tokenizers 0.21.1, venv B tokenizers 0.22.2, huggingface_hub 0.36.2 in both. torch 2.5.1+cu121 suits a 3090 or 4090, not a 5090)
```bash
cd $WORK && tar -xzf relation_code.tar.gz       # check its SHA256SUMS line first
python3.12 -m venv $WORK/venvA && $WORK/venvA/bin/pip install --no-cache-dir -r $WORK/code/requirements_a.txt
python3.12 -m venv $WORK/venvB && $WORK/venvB/bin/pip install --no-cache-dir -r $WORK/code/requirements_b.txt
$WORK/venvA/bin/pip freeze > $WORK/pip_freeze_A.txt; $WORK/venvB/bin/pip freeze > $WORK/pip_freeze_B.txt
```
venv A (transformers 4.51.3): grounding, Qwen2.5-VL and Vintern probes, all CPU analysis. venv B (transformers 4.57.6): InternVL3-8B-hf probes only.

## 3. Model snapshots (token from stdin, never stored)
```bash
export HF_HOME=$WORK/hf
IFS= read -rs HF_TOKEN && export HF_TOKEN
for spec in "Qwen/Qwen2.5-VL-7B-Instruct cc594898137f460bfe9f0759e9844b3ce807cfb5" \
            "5CD-AI/Vintern-1B-v3_5 b98f263eab246eb5269ade64edbdca8a887dc44d" \
            "OpenGVLab/InternVL3-8B-hf 259a3b64a14623c0ec91a045cb43f7c5af5fa6af"; do
  set -- $spec; $WORK/venvA/bin/python -I -c "import sys; from huggingface_hub import snapshot_download as d; \
d(sys.argv[1], revision=sys.argv[2])" $1 $2; done
unset HF_TOKEN; export HF_HUB_OFFLINE=1
S=$HF_HOME/hub
QWEN=$S/models--Qwen--Qwen2.5-VL-7B-Instruct/snapshots/cc594898137f460bfe9f0759e9844b3ce807cfb5
VIN=$S/models--5CD-AI--Vintern-1B-v3_5/snapshots/b98f263eab246eb5269ade64edbdca8a887dc44d
IVL=$S/models--OpenGVLab--InternVL3-8B-hf/snapshots/259a3b64a14623c0ec91a045cb43f7c5af5fa6af
```
All three are public and not gated (cards in `../model_cards/`). Vintern loads with `trust_remote_code=True`: it runs the repository's `modeling_internvl_chat.py` and `conversation.py`, whose sha256 are pinned (`relation/data/model_pins.json`), so changed remote code is refused.

## 4. Self-test on the host
```bash
cd $WORK/code && bash run_tests.sh $WORK/venvA/bin/python $WORK/tmp   # 40 tests pass; 48 of 48 mutants killed
cd $IN && sha256sum -c images.sha256 --quiet && echo IMAGES OK
```

## 5. Prepare (CPU, about a minute)
```bash
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader > $WORK/gpu.txt   # CC-545 B05/B07: one RTX 4090 24 GB for every job
cd $WORK/code && export HF_HUB_OFFLINE=1 && date +%s > $WORK/night_t0
$WORK/venvA/bin/python -I -B -m relation.prep --vsr-dir $IN/vsr --karpathy $IN/dataset_coco.zip --drop $IN/drop_ids.txt \
    --annotations $IN/annotations_trainval2014.zip --images $IN/coco_train2014 --expect-sha $IN/images.sha256 \
    --count-ids $IN/m0_dev_touched_ids.txt --out $WORK/run
```
The printed counts (statements, images, per family, Vietnamese kept and dropped, claim sets, M0 ids kept) go to the coordinator before step 6. The planned hours of section 8 are recomputed from them.

## 6. GPU jobs, in this order, one tmux window each, the next one only after the previous ended
```bash
A=$WORK/venvA/bin/python; B=$WORK/venvB/bin/python
$A -I -B -m relation.gpu ground --run $WORK/run --snapshot $QWEN               # cap 2.5 h
$A -I -B -m relation.stats noise --run $WORK/run                                # CPU: the noise prediction, hashed, before any probe
$A -I -B -m relation.gpu probe --family qwen --run $WORK/run --snapshot $QWEN   # cap 5.8 h
$A -I -B -m relation.gpu probe --family vintern --run $WORK/run --snapshot $VIN # cap 1.0 h
R=$(python3 -c "import time;print(round(min(8.0, 12 - (time.time() - $(cat $WORK/night_t0)) / 3600), 2))")
$B -I -B -m relation.gpu probe --family internvl3 --run $WORK/run --snapshot $IVL --cap-h $R   # last
```
- Each job first runs its smoke (largest image with its longest question or class name, batch 1; grounding forced to the full 256 new tokens), then 20 items to measure speed, and writes `smoke.json`. It starts only if the smoke passed and its projected hours are within its cap; else it writes STOP.json with rc 3 (NOT RUN).
- A probe job also stops (rc 2) on a non-finite score or if the median yes+no mass of its first 20 probes is below 0.5.
- Rerun the same command after a crash: it resumes, unless STOP.json exists. Caps are wall time from each job's `launch.json`.
- InternVL3 runs last with the night's remaining time as its cap (at most 8 h). Cut by the cap = NOT RUN; a partial job is never read.

## 7. Analyse and decide (CPU; about 10 to 20 minutes for B = 10,000)
```bash
$A -I -B -m relation.stats analyse --run $WORK/run       # refuses without the hashed noise_prediction.json
$A -I -B -m relation.decide $WORK/run/result.json $WORK/run/decision.json
```

## 8. Pull and close
Pull `$WORK/run/` (rows, smoke, launch, DONE and STOP files, noise prediction, result, decision) and both pip freezes with sha256 sums. Delete the host by the skill's rule and clean its laptop files.
