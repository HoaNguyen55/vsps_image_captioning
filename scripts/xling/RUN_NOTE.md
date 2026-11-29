# XLING-AGREE round 2: run note for a fresh rented host (one 24 GB RTX 3090 or 4090, CUDA 12.x)

Binding text: `../PILOT_PREREG.md` (ruling CC-545, ledger line L-545c). Nothing here may run before the judge's read of the round-2 package, the coordinator's go and the items of its section 9 are closed. Never on the PI's PC and never on a GPU that a registered step of Objective 3.1 uses. Every command runs inside `tmux`; logs print counts and times only. `$WORK` is the job folder on the host, `$IN` the folder of staged inputs, both chosen by the operator.

## 0. Inputs (staged by the coordinator; the first three before step 5a, the W25 record and the images after it, each checked against its sha256 by the step that reads it)

| file under `$IN` | source | sha256 |
|---|---|---|
| `dataset_coco.zip` (Karpathy splits) | public, cs.stanford.edu (fetch log of the g1 scouting) | `4cfd70132527b80933105e5829dc9034eaab9573482e2e680abbab6130244817` (checked by `draw`) |
| `uitviic_all_ids.txt` (every UIT-ViIC image id: train pool with UT-2,402, val 924, test 231; one per line) | group store, the list staged for L-545a | slot: written in `draw.json` |
| `m0_dev_touched_ids.txt` (kept and counted) | group store, `manuscript/prereg/2026-10-31_vsps_j_m0/dev_touched_ids.txt` | `91db7e2fbb3d479f79ed19fca4aa100399730910cd7511f832576350f26f9b63` (checked by `draw` and `prepare`) |
| `w25.json` (step 5b) | the coordinator's W25 pass (CC-153, scripts/w25) on `drawn.txt`, descriptors only, against KV-4,224, COCO restval and UT-2,402 | slot |
| `coco_train2014/COCO_train2014_*.jpg` (the kept ids) | group store or public train2014 | slot: per-image sha in `images.sha256` |
| `images.sha256` (sha256sum format) | written by the coordinator | slot |
| `annotations_trainval2014.zip` (only `instances_train2014.json` is read) | public, images.cocodataset.org | `031296bbc80c45a1d1f76bf9a90ead27e94e99ec629208449507a4917a3bf009` |

## 1. System packages
Push the group's host bundle with the code and run, as root: `bash scripts/host_bundle/install_system.sh base gpu`. A job starts only on `VERIFY CLEAN`.

## 2. Code and a clean venv (the pins exist for Python 3.12; torch 2.5.1+cu121 suits a 3090 or 4090, not a 5090)
```bash
cd $WORK && tar -xzf xling_code.tar.gz          # this folder; check the package SHA256SUMS first
python3.12 -m venv $WORK/venv
$WORK/venv/bin/pip install --no-cache-dir -r $WORK/code/requirements.txt
$WORK/venv/bin/pip freeze > $WORK/pip_freeze.txt
```

## 3. Model snapshot (token from stdin, never stored)
```bash
export HF_HOME=$WORK/hf
IFS= read -rs HF_TOKEN && export HF_TOKEN          # the operator pipes the token in; nothing is written
$WORK/venv/bin/python -I -c "from huggingface_hub import snapshot_download as d; \
d('Qwen/Qwen2.5-VL-7B-Instruct', revision='cc594898137f460bfe9f0759e9844b3ce807cfb5')"
unset HF_TOKEN
export HF_HUB_OFFLINE=1                             # every later process runs offline
SNAP=$HF_HOME/hub/models--Qwen--Qwen2.5-VL-7B-Instruct/snapshots/cc594898137f460bfe9f0759e9844b3ce807cfb5
```
`decode.py` refuses a snapshot whose folder is not this revision or whose 14 pinned files differ from the B-N1 registry hashes (`xling/data/model_pins.json`).

## 4. Self-test on the host, from a writable copy of the tree (CC-545 W7, N3)
```bash
cp -r $WORK/code $WORK/code_selftest && chmod -R u+w $WORK/code_selftest
cd $WORK/code_selftest && bash run_tests.sh $WORK/venv/bin/python $WORK/tmp   # 44 tests pass; 58 of 58 mutants killed (CC-547)
```

## 5. Draw, W25, prepare (CPU)
```bash
cd $WORK/code && export HF_HUB_OFFLINE=1
# 5a. the draw (seconds; stdlib only, so it may also run before the card is rented, with drawn.txt and draw.json
#     carried in the run folder): Karpathy "train" minus every UIT-ViIC id, sorted, seed 20261128, first 3,000
$WORK/venv/bin/python -I -B -m xling.decode draw --karpathy $IN/dataset_coco.zip --uit-ids $IN/uitviic_all_ids.txt \
    --count-ids $IN/m0_dev_touched_ids.txt --out $WORK/run
```
- It prints the counts (Karpathy train, UIT-ViIC ids listed and removed, pool, drawn 3,000, M0 ids drawn) and writes `drawn.txt` and `draw.json`. A second draw into the same folder is refused.
- **5b. W25 (coordinator).** Run the committed W25 rule (CC-153, scripts/w25) between the images of `drawn.txt` and KV-4,224, COCO restval and UT-2,402, on descriptors only. Write `$IN/w25.json` as `{"drawn_sha256": "<sha256 of drawn.txt>", "complete": true, "removed": [<hit ids>]}`. If the pass cannot be completed, no GPU job starts (L-545a's clause); `prepare` refuses a record without `"complete": true` or for another `drawn.txt`.
- **5c.** The coordinator stages the train2014 images of the drawn ids minus the hits and writes `images.sha256`. `prepare` runs on the host, because the manifest holds the image paths there.
```bash
$WORK/venv/bin/python -I -B -m xling.decode prepare --run $WORK/run --w25 $IN/w25.json --images $IN/coco_train2014 \
    --expect-sha $IN/images.sha256 --count-ids $IN/m0_dev_touched_ids.txt
```
It prints drawn, W25 removed, kept and M0 kept. The coordinator records these counts before step 6.

## 6. Name the card, then the smoke (about 3 minutes)
```bash
export CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=0   # torch device 0 = nvidia-smi id 0
nvidia-smi --id=0 --query-gpu=name,memory.total --format=csv,noheader > $WORK/run/gpu.txt   # CC-545 X5: one RTX 3090 or 4090
$WORK/venv/bin/python -I -B -m xling.decode smoke --run $WORK/run --snapshot $SNAP
```
- The smoke refuses unless `gpu.txt` holds one line naming an RTX 3090 or 4090 that equals the device in use.
- The largest work image is decoded with the vi, en and vp prompts, each forced to the full 160 new tokens at batch 1; peak memory and time are recorded in `smoke.json` (with the card line). Nothing is written to the arm files. A failure writes STOP.json (rc 2).
- `smoke.json` holds `sec_per_decode_forced` and `projected_h_upper` (an upper bound). The cap stays 12 h whatever the projection; the decision reads the common prefix (PILOT_PREREG section 6).

## 7. The run (tmux; about 8 h at 3.2 s per decode on a 3090)
```bash
tmux new -d -s xling "cd $WORK/code && CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=0 HF_HUB_OFFLINE=1 $WORK/venv/bin/python -I -B -m xling.decode run \
    --run $WORK/run --snapshot $SNAP > $WORK/run/run.log 2>&1; echo rc=\$? >> $WORK/run/run.log"
```
- Resumable after a crash with the same command, unless `STOP.json` exists (then the coordinator rules). The run refuses a card other than the one in `gpu.txt` and `smoke.json`.
- The 12-h cap counts wall time from `launch.json` t0, written by the smoke.
- Watch: `wc -l $WORK/run/coco_vi.jsonl $WORK/run/coco_en.jsonl $WORK/run/coco_vp.jsonl`.

## 8. Score and decide (CPU, minutes)
```bash
$WORK/venv/bin/python -I -B -m xling.score --run $WORK/run --annotations $IN/annotations_trainval2014.zip --out $WORK/run/result.json
$WORK/venv/bin/python -I -B -m xling.decide $WORK/run/result.json $WORK/run/decision.json
```
A GO prints as `GO (train-split images)` (X7).

## 9. Pull and close
Pull `$WORK/run/` (jsonl, json, gpu.txt, logs) and `pip_freeze.txt` with sha256 sums; the outcome line is the first line printed by `decide`. Delete the host by the skill's rule and clean its laptop files (host bundle `cleanup_host.sh`).
