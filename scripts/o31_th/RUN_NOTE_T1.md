# RUN NOTE: family TH, T1 only (CPU, test computer)

Scope: ERRATUM_O31_TH, quantity T1 (TH-1), as narrowed by ruling CC-560 ruling 3 (c). T2 and T3 are NOT ASSESSABLE (no G3 decode exists), and the sub-commands `theta` and `read` refuse.

When: only after the code ruling on this package and its gatekeeper commit (CC-560 SC2, TH-6). Where: the test computer (the investigator's PC), CPU only, by the operator under the sheet. The driver loads no model and uses no GPU.

## Step 0. Environment

`B` is the study's job folder exactly as P1's launcher `p1.sh` sets it (sheet block B64_p1_launch; the sha of p1.sh is in that block's record). Every value below is taken from p1.sh; the operator chooses nothing.

| Name | Value |
|---|---|
| `PY` | `$B/venvs/py/bin/python`, the interpreter p1.sh ran (Python 3.12, numpy 2.5.4). |
| `O31_TREE` | `$B/code/2c7b123/scripts/o31`, the tree P1 ran (`SHA256SUMS` sha256 `952c93626640d6998981a93b52bd079cb479ed15bf96c3538853de6e8b213177`). The driver also accepts the committed G3-read tree (`4b82aae057a1f0111a1f527c1d011860c960d93f22fdbc84cbe4b0f3ac75ae3a`, ruling CC-561, O22), whose imported files are byte-equal; it refuses any other. Use the P1 tree. |
| `VSPS_REPO` | `$B/st/repo_2c7b123`, the repo snapshot p1.sh used. o31's REUSED sha check runs on it; the driver also writes the sha of every loaded module file into `th_t1.json` (`inputs.code_closure`). |
| `TMPDIR` | `$B/tmp`, as p1.sh. No `RESCAP_*` variable is set (p1.sh sets none). |
| `PKG` | This package folder (scripts/o31_th of the commit), pushed by the coordinator. |

`O31_TREE` and `VSPS_REPO` have no default; the driver refuses if either is unset.

## Step 1. Package check and self-tests on the test computer

```
cd "$PKG" && sha256sum -c SHA256SUMS --quiet
PY="$PY" O31_TREE="$O31_TREE" VSPS_REPO="$VSPS_REPO" bash run_th_tests.sh > th_selftest.log 2>&1; echo "exit $?"
```

Expected:
- `exit 0`;
- the log holds `27/27 passed` and `52/52 killed; not killed []`.

Anything else: stop and report the two count lines only. The mutants take a few minutes on 3 workers; `TH_MUT_JOBS` sets the number.

## Step 2. Inputs, by path, with their shas recorded in the sheet first

| Argument | Input | Check |
|---|---|---|
| `--k0` | `$B/p1/k0.json` | sha256 `22517b190da56c6674678ea1c80e2776e2099e2d75d444fc215a3ab61edc506f` (given as `--k0-sha`; the driver recomputes it) |
| `--records` | `$B/p1/records` | `(cd $B/p1/records && ls \| grep -v '^_' \| sha256sum \| cut -c1-64)` equals `$B/p1/records_names.sha256` (written at P1's launch); the driver checks the counts against k0 `inputs.n_records` / `n_excluded` and writes the sha of a sha256sum listing of every record file it read (`inputs.records_sha256sum_sha256`) |
| `--exclude` | `$B/pass/exclude_p1.txt` | the driver checks its sha against k0 `inputs.exclude_sha256` |
| `--table` | in this order, as p1.sh: `vintern=$B/stage/probes_e1b.jsonl`, `vintern=$B/G1/probes.jsonl`, `internvl3=$B/G2/probes.jsonl` | the driver checks the per-family sha lists against k0 `inputs.tables` |
| `--store-dir` | `$B/p1/stores` | the driver rebuilds S1 and OP\* and compares the rebuilt sha, k0's sha and the sha of `<store-dir>/<store>/sft.jsonl` |
| `--out` | `$B/th/th_t1` (`$B/th` is created first; `th_t1` must not exist) | the driver refuses an existing folder |

The operator records in the sheet, before the run, `sha256sum` of k0.json, the exclude file and each table file, and the records-names check line. Nothing is opened or printed. If the names check differs, stop and report it; do not run.

## Step 3. Command (one run, foreground)

```
mkdir -p "$B/th" && TMPDIR="$B/tmp" O31_TREE="$O31_TREE" VSPS_REPO="$VSPS_REPO" "$PY" -I -B "$PKG/th_driver.py" t1 \
  --k0 "$B/p1/k0.json" --k0-sha 22517b190da56c6674678ea1c80e2776e2099e2d75d444fc215a3ab61edc506f \
  --records "$B/p1/records" --exclude "$B/pass/exclude_p1.txt" \
  --table vintern="$B/stage/probes_e1b.jsonl" --table vintern="$B/G1/probes.jsonl" \
  --table internvl3="$B/G2/probes.jsonl" \
  --store-dir "$B/p1/stores" --out "$B/th/th_t1" ; echo "exit $?"
```

Expected wall time: a few minutes. That covers two store rebuilds (P1 needed about 1.7 min per arm) and 10,000 replicates.

## Step 4. What is printed (fixed lines only)

The first line is exactly one of these:
- `T1 SUPPORTED`
- `T1 REFUTED`
- `T1 INCONCLUSIVE`
- `T1 NOT ASSESSABLE: OP* rule (k0 decision or decision.op_star is null)`
- `T1 NOT ASSESSABLE: reproduction check refused for S2`
- `T1 NOT ASSESSABLE: T1 floor (rare-stratum pool-gold sum at S2 below 200)`
- `T1 NOT ASSESSABLE: undefined replicates exceed 10 % of B (zero denominator in the frequent or rare stratum at S2, so every replicate is undefined)`
- `T1 NOT ASSESSABLE: undefined replicates exceed 10 % of B`

Then, if it applies, `T1 S1 row NOT ASSESSABLE: reproduction check refused for S1`. The last line is `th_t1.json sha256 <hex>`.

| Exit | Meaning | What the operator does |
|---|---|---|
| 0 | written | go to step 5 |
| 3 | written with a reproduction refusal | go to step 5; the matter then goes to a ruling |
| 1 | a `REFUSED ...` or `FAULT ...` line on stderr; nothing written | stop and report the line; never rerun with edited inputs |
| 2 | only for `theta` or `read` (never run): `NOT ASSESSABLE: K0 FAIL, no G3 decode` | not used in this run |

Any traceback: stop and report "crash" plus the exception type only.

## Step 5. Expected files and the pull

- `$B/th/th_t1/th_t1.json` and `th_t1.json.sha256`, both mode 0444. No other file is written anywhere, and the P1 folders are not changed.
- On the host, run `sha256sum -c th_t1.json.sha256` inside the folder.
- Pull only these two files to the laptop. Check the sha again there and set mode 444. Do not pull records, stores or tables.
- Do not open or print th_t1.json on the host. Its contents are numbers, lexicon class names and shas only, and it is read on the laptop by the coordinator's reader under its own ruling.

## Step 6. Decide nothing by hand

The reading is the first status line, and the Holm-adjusted p is in `family_TH` of the file (T2 and T3 at p = 1, so T1's adjusted p is 3 × p, capped at 1).

No value is entered in the sheet beyond:
- the status lines;
- the exit code;
- the output sha;
- the input shas of step 2.

T1 adds no GPU-hour. The file carries the CC-560 N2 order disclosure and no fallback label.
