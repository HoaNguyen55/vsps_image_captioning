# RUN NOTE: TONE GO/NO-GO on the investigator's PC (one RTX 3090, 24 GB)

All paths below are relative to the package folder. Nothing in this package names a host, an account or a path. Run each step once; never re-run the run after it has started, except to resume it after an interruption.

## 1. Setup (once)

1. **Check the package.** `sha256sum -c SHA256SUMS` must report OK for every file.
2. **Unpack the stimuli.** `tar -xf stimuli/stimuli_gonogo.tar -C stimuli/`. This creates `stimuli/png/` with 3,888 files.
3. **Make the Python environment.** Use Python 3.12 and install `code/requirements_lock.txt`, with torch and torchvision from the cu121 index:

       pip install --index-url https://download.pytorch.org/whl/cu121 torch==2.5.1+cu121 torchvision==0.20.1+cu121
       pip install -r code/requirements_lock.txt

4. **Download the model weights** once, into a local folder (call it MODEL), at the pinned revision:

       python -c "from huggingface_hub import snapshot_download as s; s('Qwen/Qwen2.5-VL-7B-Instruct', revision='cc594898137f460bfe9f0759e9844b3ce807cfb5', local_dir='MODEL')"

   That is about 16.6 GB. No token is needed.

## 2. Steps

| step | command | expected time | pass condition |
|---|---|---|---|
| A | `python -I -B code/gonogo.py selftest` | ~10 s (CPU) | last line `SELFTEST PASS: 19 checks, 9 of 9 mutants killed` |
| B | `python -I -B code/gonogo.py smoke --model MODEL` | 6–10 min | prints `SMOKE PASS`; writes `out/smoke/smoke.json` |
| C | `python -I -B code/gonogo.py run --model MODEL` | 1.7–2.2 h (cached mode) | prints `RUN DONE`; `out/run/state.json` is DONE |
| D | `python -I -B code/decide.py out/run` | ~10 s (CPU) | writes `out/run/decision.json` |

**If step C is interrupted** (power, crash, Ctrl-C), run the same command again. Finished family shards are kept, a shard is redone only if its sha sidecar is missing or wrong, and the result is identical (tested). Do not edit or delete any file in `out/`.

**Return to the coordinator** the whole `out/` folder (smoke, run, decision), together with its `.sha256` sidecars.

## 3. Expected wall time from first principles

**The work.** Per image there are three conditions. Each condition is one prefill and six short continuations.
- **Prefill of 397 tokens** (361 image tokens + 36 text tokens):
  - language model: 2 × 6.53 × 10⁹ non-embedding parameters × 397 ≈ 5.2 × 10¹² FLOPs;
  - vision tower: 2 × 0.63 × 10⁹ × 1,444 patches ≈ 1.8 × 10¹² FLOPs;
  - attention and merger: < 0.15 × 10¹² FLOPs;
  - total ≈ 7.2 × 10¹² FLOPs.
- **Continuations.** The answers average 3.0 tokens including end-of-turn, so each variant needs one continuation forward of about 2 tokens. These are memory bound: about 14.2 GB of bf16 weights at 936 GB/s is 15 ms, or about 25 ms with overhead. Six per condition come to about 0.15 s.

**The card.** An RTX 3090 delivers 35.6 TFLOPS dense bf16 with fp32 accumulation. At 40–60% of that (14–21 TFLOPS), a prefill takes 0.34–0.51 s.

**Per image and condition:** 0.34–0.51 s (prefill) + 0.15 s (continuations) + 0.03 s (processor) ≈ 0.52–0.69 s.

**Totals:**
- **Run:** 3,888 × 3 = 11,664 image-conditions × 0.52–0.69 s ≈ **1.7–2.2 h**. Model load and file hashing (16.6 GB) take about 2–3 min.
- **Smoke:** 30 images, each with the no-hook score, three cached conditions, three full-sequence conditions (6 prefills each) and three encoder passes. That is about 10–13 s per image, so **6–7 min** plus the load.
- **Full-sequence mode,** used only if the smoke's score check fails: 6 prefills per condition, about 2.0–3.0 s, so **6.6–9.9 h**. The smoke aborts if its measured projection exceeds 9 h.

**Memory:**
- weights about 16.6 GB;
- the cache of 397 tokens (28 layers × 2 × 4 KV heads × 128 × 2 bytes) about 23 MB;
- vision attention about 70 MB.

The expected peak is about 17.5 GB, and the abort line is 22.5 GB.

## 4. Abort conditions: stop, change nothing, report

- **Steps A or B.** Any line other than PASS. `smoke.json` lists the failure: IDENTITY_FAIL, CONTROL_EMB_FAIL, REGROUP_NO_CHANGE, WRITER_FAIL, MEM_ABORT, TIME_ABORT or SMOKE_CRASH. **No run.**
- **Refusals.** ENV_REFUSED, MODEL_REFUSED or STIM_REFUSED at any step: **no run.**
- **During step C.** `out/run/state.json` says STOP_NUM, STOP_STIM, STOP_PROC or S_CRASH. Resume once with the same command. If the same state returns, stop and report.
- **Overrun.** The run takes more than 1.5 × the smoke's `projected_run_hours`: stop it with Ctrl-C and report. Do not restart with other settings.
- **Never:** do not change the code, the stimuli, the model folder or the Python environment between steps B and D.
- **Do not open** `out/smoke/part1.json` or `out/smoke/part2.json` before step D: they hold the 30 smoke images' scores under all three conditions. Return their sha256 only.
- **When step C starts,** send the sha256 of `out/run/meta.json` to the coordinator, who logs it before the run ends. A run whose `meta.json` differs from the logged one is a second look and is not read.
- **A finished run is never started again.** The driver refuses after DONE, and `out/run/invocations.json` lists every start with the state it found, so a resume after a crash (prior state RUNNING, S_CRASH or STOP_*) is visible as such in `decision.json`.
