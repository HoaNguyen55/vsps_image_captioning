# A-FAM self-test run on the investigator's PC (synthetic worlds only)

Registration `2026-12-02_a_fam` (commit d8fd03c), SELFTEST_PLAN.md. These bytes have not run anywhere. On the laptop only a syntax check was made (`python3 -I -B -m py_compile` on the four `.py` files and on the 29 mutated sources) and a static count that each mutant target occurs exactly once (rule PI-1111j: no self-test on the laptop). A failure may therefore be a defect of the test file. The whole log goes back to the writer, and the corrected bytes are read again. There is no second run of the same bytes.

Round 2. Round 1 (`~/vsps_out/a_fam_reg/selftest/r1/`, record `afam_selftest.json` 1a10f421, log a52e122d) ran the bytes of SHA256SUMS bcbfc411: unmutated source 206 of 211 checks, rc 1, no mutant run. The five failing checks (S7f one-byte C1 change, S15 five of six, S15 one sidecar not matching, S14 byte form, S8 diacritic) were defects of `test_family.py`; the three code files and `PC_TEST_FILES.sha256` are byte-identical to round 1, and `README.md` and this file changed only in their round notes and paths (`~/vsps_out/afam_code2/DIAGNOSIS.md`). The 29 mutants run for the first time in this round. Use new folders (`stage_r2`, `a_fam_selftest_r2`); never reuse the round-1 tree.

## What leaves the laptop (the minimal list)

Two groups of files, 42 in all. No label, key, assignment, practice or overlap file is pushed. No reference, instance gold, OIV7 label map, XM3600 reference, caption output, result, registration JSON or image goes either. The tests build their own synthetic registration, outputs, golds and snapshot in temporary folders.

1. **Reused code and two public lexicon files**: the 34 files of `PC_TEST_FILES.sha256`, as committed at d8fd03c. Each sha256 equals its blob at d8fd03c. For the 22 files that a registration pins (PREREG 13.3 rows 2–14 and 14.2, and the two lexicons in the G2-B `frozen_files`) this is the pin; the other 12 (`person_uncap.py`, the o31 package files other than `controls.py`, `rescap/svp` and `rescap/vi`) are the unpinned import closure (ruling CC-603 J01). Stage them with `git show d8fd03c:<path>`, never from the working tree.
   - Code: `scripts/{lb/decode_hf_vlm, g2b/decode_qwen3vl, evaluate, g2b/score_g2b, score_coco_probe, xm3600_oiv7, clean_supervision, person_uncap, n_f1/bracket}.py`.
   - The o31 package: `scripts/o31/src/o31/{__init__, controls, extract, metrics, verify}.py`.
   - rescap: `rescap/{__init__, chair, metrics, repro, vocab}.py`, `rescap/svp/{__init__, entailment, matching}.py`, `rescap/vi/{__init__, classifier, color, lexicon}.py` and `rescap/vlm/{__init__, base, mock, registry, qwen_vl, vintern}.py`.
   - Lexicons: `data/coco_probe/chair_synonyms.txt` and `data/coco_probe/coco80_vi.json`. They are word lists, which `import score_g2b` reads. They are not labels or golds.
2. **This package**: `scripts/a_family/{decode_family, score_family, push_family, test_family}.py`, `SHA256SUMS`, `README.md`, `SELFTEST_RUN.md` and `PC_TEST_FILES.sha256`, all from `~/vsps_out/afam_code2/pkg/scripts/a_family/`.

On the laptop (repository root), stage into a new ext4 folder:

    D=~/vsps_out/afam_code2/stage_r2/tree; mkdir -p "$D"
    while read -r h p; do mkdir -p "$D/$(dirname "$p")"; timeout 300 git show d8fd03c:"$p" > "$D/$p"; done < ~/vsps_out/afam_code2/pkg/scripts/a_family/PC_TEST_FILES.sha256
    mkdir -p "$D/scripts/a_family" && cp ~/vsps_out/afam_code2/pkg/scripts/a_family/* "$D/scripts/a_family/"
    (cd "$D" && timeout 300 sha256sum -c --quiet scripts/a_family/PC_TEST_FILES.sha256 && cd scripts/a_family && timeout 300 sha256sum -c --quiet SHA256SUMS) && echo STAGED

Copy `tree/` to the PC, for example as `~/vsps_host/a_fam_selftest_r2/tree`.

## On the PC

Use one new folder, Python 3.12 and numpy 2.5.4, the versions of the laptop's scoring side and of the a_part2 test runs. If Python 3.12 is not there, stop and tell the coordinator; do not use another version.

    cd ~/vsps_host/a_fam_selftest_r2/tree
    timeout 300 sha256sum -c --quiet scripts/a_family/PC_TEST_FILES.sha256 && (cd scripts/a_family && timeout 300 sha256sum -c --quiet SHA256SUMS) && echo TREE_OK
    timeout 600 python3.12 -m venv ../venv && timeout 600 ../venv/bin/pip install numpy==2.5.4
    # 1. import closure: prints CLOSURE_OK, or names the missing module or file
    timeout 300 ../venv/bin/python -I -B -c "import sys; sys.path[:0] = ['scripts/a_family']; import decode_family, score_family, push_family; print('CLOSURE_OK')"
    # 2. the tests and the 29 mutants (each mutant runs in a child process)
    env CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=2 nice -n 19 timeout 7200 ../venv/bin/python -I -B scripts/a_family/test_family.py ../afam_selftest.json > ../afam_selftest.log 2>&1; echo "rc $?" >> ../afam_selftest.log
    timeout 300 ../venv/bin/pip freeze > ../venv_freeze.txt
    timeout 300 sha256sum ../afam_selftest.json ../afam_selftest.log ../venv_freeze.txt

The run time is not measured. Each of the 29 mutant children rebuilds a 30-image synthetic world, and the `world`, `stop` and `truncq` children each run one or two full synthetic score passes. Expect tens of minutes; the 7200 s timeout is a ceiling, not an estimate.

### Expected output

- `TREE_OK`, then `CLOSURE_OK`.
- In `afam_selftest.log`, in this order:
  - no line that begins with `FAIL `;
  - `unmutated source: PASS (N of N checks)`, with the same N twice;
  - 29 lines `KILLED Mxx by: <check name> | ...`, one for each of M01 to M29;
  - `mutants killed: 29 of 29`;
  - `record ../afam_selftest.json sha256 <hex>`;
  - `rc 0`.
- Any `FAIL`, `SURVIVED`, `CRASH` or `BAD_TARGET` line means no commit and no second run of the same bytes. The log goes back to the writer and then to a judge.
- In the record:
  - `scripts_sha256` and `test_sha256` equal `SHA256SUMS`;
  - `numpy` is `2.5.4` and `python` is 3.12.x;
  - `n_fail` is 0 and `mutants_killed` equals `n_mutants`, which is 29.
- A mutant counts as killed only when a named check of its group fails. The expected name prefix is in `MUTANTS` in `test_family.py`, and the record holds the line each child printed last.
  - An exception raised inside a check fails that check, and is a kill when the check is named.
  - An exception that escapes a group before the named check fails is printed as `CRASH` and is not a kill.

Pull to the laptop, with their sha256: `afam_selftest.json`, `afam_selftest.log` and `venv_freeze.txt`. Records go to `~/vsps_out/a_fam_reg/selftest/r2/` (r1 is kept read-only) until the code is committed (SELFTEST_PLAN "Records").

## What this run covers (SELFTEST_PLAN ids)

| Group | Ids | Notes |
|---|---|---|
| `pure` | S7(j), S7(k) branch and Table 1 rows (including R3-7, M4-1, M4-2, the B2 word counts), S7(f) "not run", S7(l) cap shares, S13 Table 1 rows and TQ follow-up rule, sentence N | stdlib functions on synthetic verdict tables |
| `hook` | S7(i) | scorer audit hook: components, refuse_paths, allowed files, symlink |
| `load` | S7(a)–(d), (f), (g) | `score_g2b.load_runs` with PREREG rebound, the added KD fields (one case per field), the C1 record |
| `world` | S7 hand values (slope, b, clean n; xm600 OIV7), (e), (h) bracket, (l) zero-mention share, the base score pass, S9 AF-T1 shape and uv231 rows | one full synthetic score pass |
| `trunc` | S9 | splitter fixtures, per-k shares, collapse 49%/50%, clean minimum (M4-1) |
| `truncq` | S13 | no record, no snapshot, spies show that `provenance_problems`, `load_runs` and `bind_snapshot_record` are never called; source refusal, fifth source, dropped source |
| `gates` | S11 | KS1 7/8/10, KS2, KS1c 6/7, KS1b 0.64/0.65, C1 0.49/0.50, counts only |
| `stop` | S15 | four STOP_RECORD rules, KS3 incomplete (two forms), KS3 after a complete cv295 LADDER, record refusals, `ks3-record` 0/1/2 |
| `bind` | S14, S12 | binding checks (i)–(vi) with one refusal case each (A4-2 included); amendment restart; partial repair; segments |
| `push` | S6 | staged tree is exactly the allowlist; every extra is refused even when added to the list; folder entry; PC count; superset report; removal of each list entry is reported |
| `prompts` | S8 | four modes through the lookup; one changed diacritic; unknown mode |
| `static` | S3 (name part), S10 | AST name check against PREREG 14.2; `decode_family.py selftest --cpu` in a tree built from allowlist rows 1–14 plus synthetic manifests |

## What this run does not cover, and where each item runs

| Id | Why not here | Where and when |
|---|---|---|
| S1 (G2-B replay), S2 (bracket replay) | They read the XM3600, UIT-ViIC and COCO references, the OIV7 labels and the instance golds, and the committed results `g2b_score.json` and `bracket_result.json`. Custody forbids all of these on the PC. | Laptop at G1 under its own licence: `python3 -I -B scripts/a_family/test_family.py REC.json --real <REG.json>`. This conflicts with PI-1111j (no tests on the laptop), so the coordinator decides. |
| S3 (pins at HEAD), S4a, S5 (manifests, id lists, image sha256), S6 (real list), S8 (real JSON) | They need the registration JSON (written at G1), git HEAD, the id lists and the images. | The same `--real` run at G1. Add `--images <NCS_DATA>` for the S5 image hashes. |
| S4b | It needs the real snapshot and the pre-decode record. | Laptop after G1 and the investigator's Q1 answer: `decode_family.py snapshot-record` runs it and writes the result into the record's `s4b` field. |
| P1–P3, P5 | They are run-host steps. | After G1 (UML lane RUN). |
| P4 (tiny model: parity with `make_generate`, sampled resume and segments, EOS rules) | It needs venv-lb (torch 2.5.1+cu121, transformers 4.57.6). | On the run host after G1: `timeout 1800 <venv-lb>/bin/python -I -B scripts/a_family/decode_family.py selftest --reg <REG.json>` in the pushed tree. Expected: `PASS P4(a)` to `PASS P4(i)` lines, then `selftest ok`. P4(h) read-back prints SKIP on a run host, because `score_g2b` is not allowlisted; S7(g) covers it. |
