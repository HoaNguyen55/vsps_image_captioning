# Tone-mark pilot: run note (code C01-C20)

Binding text: `manuscript/prereg/2026-11-29_tone_pilot/PILOT_PREREG_TONE.md` (sha256 284c6449) and ruling CC-542.
Nothing below runs before W1-W6 of CC-542 are closed and one judge has read this code (W2). Development data
only: ViTextVQA dev (4,585 kept QA, spent) and the ViTextVQA train answers as a text prior (L-542d). No test split is
fetched or read. Every process runs with `HF_HUB_OFFLINE=1` except the single fetch step. Placeholders in angle
brackets are filled by the operator; no host or account name is written here.

## 0. Layout on M_TONE

| Name | What | Check |
|---|---|---|
| `$R` | repository checkout at the commit that holds this package as `scripts/tone/` | decoder `scripts/lb/decode_hf_vlm.py` e2de1881; B-N1 registry `manuscript/prereg/2026-10-19_b_n1_vi_leaderboard.json` 9ff02dc2 |
| `$S` | the staged folder: the `tone_step0` layout (`l1a/`, `l1b/`, `prereg_l1a/`, `prereg_l1b/`, `data/`, `l1a_preds/`, `SHA256SUMS`) plus `images/` with the 1,520 kept dev images | `$S/SHA256SUMS`; every image against `l1a_lists.json` (host self-test) |
| `$T` | `ViTextVQA_train.json` (answers only are read) | sha256 915f569f (L-542d) |
| `$M` | the run manifest: a filled copy of `run_manifest.template.json` | `jobs check-manifest` refuses while any slot is open |
| `$O` | the output folder of this run (new, empty) | |
| `$TMP` | an absolute temporary folder | |
| `$PY` | the venv python | `pip freeze` sha256 = 685ffe2a (= `requirements.txt`) |

## 1. Environment (fresh host, one 24 GB card, CUDA 12.x driver)

```bash
bash $R/scripts/host_bundle/install_system.sh            # the group's system-package bundle (fonts, build tools)
python3 -m venv <venv> && PY=<venv>/bin/python
$PY -m pip install --no-deps --index-url https://download.pytorch.org/whl/cu121 \
    --extra-index-url https://pypi.org/simple -r $R/scripts/tone/requirements.txt
[ "$($PY -m pip freeze | sha256sum | cut -c1-64)" = 685ffe2a0100ce2489cccd77313d366fb1dce4455871a9d82f65aa139fa85784 ]
```

`requirements.txt` is venv-lb's freeze (setup_gpu.sh H_LB 685ffe2a: torch 2.5.1+cu121, transformers 4.57.6,
accelerate 1.15.0, the registry's venv) byte for byte. B-OCR packages are not in it (OPEN.txt O-10).

## 2. Run manifest

`cp $R/scripts/tone/run_manifest.template.json $M`, then fill every `<slot ...>` (each slot names its candidate and
source; OPEN.txt says who decides). `G4` stays out (Q3 is the third backbone) until `g4.G3_gemma` holds a LOG id and
the four hashes are filled.

```bash
HF_HUB_OFFLINE=1 $PY -I -B $R/scripts/tone/run.py jobs check-manifest --manifest $M
```

## 3. B-OCR choice (ruling CC-542, B05; before any job, reads no ViTextVQA output)

Install each candidate in the fixed order (PaddleOCR with its Vietnamese recogniser, then VietOCR; the VinText
spotter only if both fail, and it has no adapter yet) into ITS OWN venv, never into `$PY`'s (the decode venv must
keep its exact freeze): `scripts/tone/bocr/PIN.md` gives the commands (exact hashed `requirements.txt` per
candidate, the weights fetch into `<venv>/bocr_weights`, the system packages) and the licences read at the pins.
The adapters are `scripts/tone/bocr/<name>/adapter.py`: `<its python> -I -B adapter.py TASKS.json OUT.json`, TASKS =
`{"words": [image paths], "read": {key: image path}}`, OUT = `{"words": {path: [[quad, text], ...]}, "read":
{key: text}}`. Fill `bocr_smoke` (python, path, sha256 per candidate; font; line), then:

```bash
HF_HUB_OFFLINE=1 $PY -I -B $R/scripts/tone/run.py jobs bocr-smoke --manifest $M --out $O
```

`$O/records/bocr_smoke.json` records, per candidate in order, whether it installs and whether it reads the line.
Fill `bocr.choice`, `bocr.adapter` (python, path, sha256) and `bocr.pin` (package, version, weights_sha256,
weights_path, venv_freeze_sha256, licence read at its pin; bocr/PIN.md) by B05's rule; if no candidate passes, CC-546
R3's "none" values. Re-run the host self-test afterwards: `$PY`'s freeze must still be 685ffe2a.

## 4. Fetch the pinned snapshots (the only networked step)

```bash
read -rs HF_TOKEN && export HF_TOKEN          # typed on stdin, never written to a file or the shell history
HF_HUB_OFFLINE=0 $PY -I -B $R/scripts/tone/run.py jobs fetch --manifest $M --stage $S --repo $R --out $O
unset HF_TOKEN
```

Every file is checked against its registry hash after the download (B-N1 for Q7, I8, Q3; the manifest's filled
hashes for G4), and again before every load.

## 5. Host self-test (CPU; loads no model)

```bash
bash $R/scripts/tone/host_selftest.sh $PY $S $R $M $TMP
```

Package sums, venv freeze, `pip check`, exactly one GPU of >= 24 GB with no other process on it (W5), staged sums
and images, decoder and registry pins, the synthetic self-tests, every mutant killed, the anchor counts of the
registration, and the manifest slots. It ends with `HOST SELFTEST OK` or stops at the first failure.

## 6. Night 1 (J0, J4' of I8, J1 if G4, J2, J3, J4, J4' of Q7 if its J0 check failed, R-d1', J5, J6)

Ruling CC-551: transformers 4.57.6 tiles InternVL3-8B by default at call time, so the stored L1-a I8 pass was tiled.
I8 now asks for one 448 x 448 tile at every F0-setting call (crop_to_patches False; H1 keeps True / 12), and its
first pass is a fresh F0' (J4' of I8), run right after J0 and before the plan; the stored I8 file is read only by
J0's descriptive comparison. Relaunch after the night-1 J0 fault of 2026-11-29 in a fresh output folder `$O2`
whose `gpu_seconds_n1.tsv` holds the one line `J0<TAB>556.3` before the runner starts (the stopped attempt counts
against J0's cap and the night's 12.0 h); the first `$O` stays unchanged and read-only.

```bash
tmux new -s tone1
HF_HUB_OFFLINE=1 $PY -I -B $R/scripts/tone/run.py jobs night --n 1 --manifest $M --stage $S --repo $R --out $O \
    2>&1 | tee -a $O/night1.log
```

Each job runs as its own process under min(its section 7 cap, the 12.0 GPU-h left in this night; one clock file
per night, `gpu_seconds_n1.tsv` / `gpu_seconds_n2.tsv`). The night refuses to start if the GPU is not the
manifest's `machine.gpu_name`; every output records library versions, GPU, CUDA, generation config and processor
settings. A cap writes
`$O/STOP_<job>` and `records/<job>.json` = CAP_STOP; an out-of-memory error after a passed smoke writes OOM_STOP; a
failed J0 smoke writes SMOKE_FAIL for that job type; the arm is then NOT_ASSESSABLE and the next job starts. J0's LOC
parse rate below 80% of 50 items stops the run before J2. A FAULT (any other error) stops the night. R-d1' writes
`$O/RD1.json` once; on KILL-F the night ends there (J5 to J8 are not run). `$O/plan.json` holds J0's projection,
the drop order, the J6 items and the night-2 phase-vote mode (J7 if 0 of 600 Q7 items differ, else J7').

Between nights only `records/`, `plan.json`, `RD1.json` and `gpu_seconds.tsv` are read.

## 7. Night 2 (J7 or J7', J8, J5's third backbone if moved, J9 only if VinText is cleared)

```bash
HF_HUB_OFFLINE=1 $PY -I -B $R/scripts/tone/run.py jobs night --n 2 --manifest $M --stage $S --repo $R --out $O \
    2>&1 | tee -a $O/night2.log
```

J9 refuses while VinText is blocked (MARK-PROBE NOT RUN).

## 8. The decision (once, after the last job)

```bash
HF_HUB_OFFLINE=1 $PY -I -B $R/scripts/tone/run.py read decide --manifest $M --stage $S --repo $R --out $O --train $T
```

Writes `$O/decision.json` once (refused if it exists): TONE-FIX, PHASE-VOTE and MARK-PROBE outcomes with reasons,
every arm's EM, delta, CI, broken, fixed and changed counts, the crop counts, and the descriptive labels (T-F4,
T-F5, T-F7, G4's ceiling, dose rows), which change no outcome.

## 9. Laptop tests (synthetic; no model)

```bash
PY=<python with numpy, pillow, torch, transformers> TONE_STAGE=$S VSPS_REPO=$R TMPDIR=$TMP \
    bash $R/scripts/tone/run_tests.sh
```

What leaves M_TONE (ruling CC-546): only `records/`, `plan.json`, `RD1.json`, `gpu_seconds_n*.tsv`,
`night*_start.json`, `night*_end.json`, `J0/j0.json` and `decision.json` (counts, scores, versions). Model answers,
LOC outputs, B-OCR words and crops, MARK-PROBE features and every VinText file stay on M_TONE: `$S`, `$O` and the
VinText folder lie outside the group's periodic host backup or are excluded from it. A night whose runner process
died is resumed only after the lost attempt's wall time (from `night<n>.log`) is appended to
`gpu_seconds_n<n>.tsv` as `<job>\t<seconds>`; the run manifest is frozen at the first night (`manifest_lock.json`),
and only `mp` and `vintext_cleared` may change before night 2.

To stop a run, stop the night runner of this `$O` only (its command line holds `$O`); a re-run resumes finished
slices of an interrupted decode (same run key) and never re-runs a job whose record is final.
