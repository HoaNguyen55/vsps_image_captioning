# A-GONOGO self-test on the investigator's PC or a rented host (synthetic worlds only)

Registration `2026-12-03_a_gonogo` (commit 5a52bf8), SELFTEST_PLAN.md T1–T13. These bytes have not run anywhere. On the laptop only three things were run, because rule PI-1111j bars self-tests there: a syntax check (`python3 -I -B -m py_compile` on the three `.py` files and on the 34 mutated sources), a static count showing that each mutant target occurs exactly once, and a 30-image smoke of the generator. A failure may therefore be a defect of the test file. Judge CC-610 then ran a spot check on the laptop, in a copy under its own folder, as its brief allowed: every group at 30 images (P at 60) and the 38 mutants; it is not the registered self-test, and its records are not G1 records. The whole log goes back to the writer, and the corrected bytes are read again. There is no second run of the same bytes.

## What leaves the laptop

Two groups of files. No label, key, assignment, practice, reference, caption, result, registration JSON or image goes. The tests build their own synthetic references, OIV7 map and labels, both registrations, caption sets, sidecars and anchor keys inside temporary folders.

1. **Code and two public lexicons: the 28 files of `PC_TEST_FILES.sha256`.**
   - **27 tracked files, staged from git at 5a52bf8** (never from the working tree):
     - `scripts/{g2b/score_g2b, n_f1/bracket, score_coco_probe, xm3600_oiv7, clean_supervision, person_uncap, object_prf}.py`
     - `rescap/{__init__, chair, metrics, repro, vocab}.py`, `rescap/svp/{__init__, entailment, matching}.py`, `rescap/vi/{__init__, classifier, color, lexicon}.py`, `rescap/vlm/{__init__, base, mock, registry, qwen_vl, vintern}.py`
     - `data/coco_probe/chair_synonyms.txt` and `data/coco_probe/coco80_vi.json`: word lists that `import score_g2b` reads, not labels or golds.
   - **The untracked first-backbone scorer** `.session_backup/2026-10-14/r12_verify/evaluate_xm3600_predictions_v3.py`.
     - It is code that no git archive carries, so it is copied from disk and checked against its `bracket.PINS` sha256 24356632….
     - **Team-lead's decision:** it is a registered instrument that was never committed (O22). T1, T9 and T11 need it, because `bracket.load_modules` executes it.
     - If it may not leave the laptop, those three tests cannot run, and G1 items 3, 4 and 8 cannot be produced. Recommendation: ship it. It is code, it holds no data, and CC-608 N4 already recommends an evidence commit of it.
2. **This package:** `scripts/a_gonogo/{gonogo.py, g1_pins.py, test_gonogo.py, README.md, SELFTEST_RUN.md, PC_TEST_FILES.sha256, SHA256SUMS}` from `~/vsps_out/judge_cc610/EXPECTED/scripts/a_gonogo/` (ruling CC-610; SHA256SUMS of that folder). After the code is committed at G1, use `git archive <G1 commit> scripts/a_gonogo` instead.

On the laptop (repository root), stage into a new folder:

    D=~/vsps_out/a_gonogo_code/stage_r1/tree; mkdir -p "$D"
    timeout 300 git archive 5a52bf8 $(grep -v '^24356632' ~/vsps_out/judge_cc610/EXPECTED/scripts/a_gonogo/PC_TEST_FILES.sha256 | awk '{print $2}') | tar -x -C "$D"
    V3=.session_backup/2026-10-14/r12_verify/evaluate_xm3600_predictions_v3.py; mkdir -p "$D/$(dirname $V3)" && cp "$V3" "$D/$V3"
    mkdir -p "$D/scripts/a_gonogo" && cp ~/vsps_out/judge_cc610/EXPECTED/scripts/a_gonogo/* "$D/scripts/a_gonogo/"
    (cd "$D" && timeout 300 sha256sum -c --quiet scripts/a_gonogo/PC_TEST_FILES.sha256 && cd scripts/a_gonogo && timeout 300 sha256sum -c --quiet SHA256SUMS) && echo STAGED

Before copying, scan the staged tree for host strings (the A-FAM practice). Then copy `tree/` to the test host, for example as `~/vsps_host/a_gonogo_selftest_r1/tree`.

## On the test host

Use one new folder, Python 3.12 and numpy 2.5.4, the versions of the laptop's scoring side and of the A-FAM test runs. If Python 3.12 is not there, stop and tell the coordinator; do not use another version. `git` is not needed: T8 only checks that the hook lets a `git show` through from the `check_pins` frame, and a missing `git` still counts as let through.

    cd ~/vsps_host/a_gonogo_selftest_r1/tree
    timeout 300 sha256sum -c --quiet scripts/a_gonogo/PC_TEST_FILES.sha256 && (cd scripts/a_gonogo && timeout 300 sha256sum -c --quiet SHA256SUMS) && echo TREE_OK
    timeout 600 python3.12 -m venv ../venv && timeout 600 ../venv/bin/pip install numpy==2.5.4
    # 1. import closure: prints CLOSURE_OK, or names the missing module or file
    timeout 300 ../venv/bin/python -I -B -c "import sys; sys.path[:0] = ['scripts/a_gonogo', 'scripts/g2b']; import gonogo, score_g2b; print('CLOSURE_OK')"
    # 2. all groups, then the 38 mutants (each in a child process)
    mkdir -p ../rec && env CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 nice -n 19 timeout 14400 ../venv/bin/python -I -B scripts/a_gonogo/test_gonogo.py ../rec/agonogo_selftest.json > ../rec/agonogo_selftest.log 2>&1; echo "rc $?" >> ../rec/agonogo_selftest.log
    timeout 300 ../venv/bin/pip freeze > ../rec/venv_freeze.txt
    (cd ../rec && timeout 300 sha256sum * > ../rec.sha256) && cat ../rec.sha256

Each run copies the code tree into a fresh temporary folder (`tempfile`, on the test host only). Group P (T9–T13) runs five `gonogo.py selftest` passes on a 600-image synthetic world at the registered draw sizes (B = 500 first backbone, 1000 second). Each mutant child runs only its own group; the P-group mutant uses a 120-image world. Expect tens of minutes. The 14400 s timeout is a ceiling, not an estimate.

### Expected output

- `TREE_OK`, then `CLOSURE_OK`.
- **In `agonogo_selftest.log`:**
  - lines `FAIL <check> | ...` only for failing checks;
  - `unmutated source: PASS (N of N checks)`;
  - 38 lines `KILLED Mxx by: <check name> | ...`, one for each of M01 to M38;
  - `mutants killed: 38 of 38`;
  - `record .../agonogo_selftest.json sha256 <hex>`;
  - `rc 0`.
- **With AMENDMENT_01 (CC-610) no check fails**, `T9 every opened path is on a registered list` included: the two lexicons are on the P1 parse list.
  - Any `FAIL`, `SURVIVED`, `CRASH` or `BAD_TARGET` line means no commit and no second run of the same bytes. The log goes back to the writer and then to a judge.
- **In the record:**
  - `gonogo_sha256`, `g1_pins_sha256` and `test_sha256` equal `SHA256SUMS`;
  - `numpy` is `2.5.4` and `python` is 3.12.x;
  - `mutants_killed` equals `n_mutants` (38);
  - `pass2_wall_s` and `pass2_cpu_s` hold the measured time of one synthetic pipeline pass at the real sizes, for the caps of PREREG 8 (vi).
- **Kill rule.** A mutant counts as killed only when a check of its named group fails (the fourth field of `MUTANTS`). An exception inside a check fails that check. An exception that escapes a group is a `CRASH`, never a kill.

**Pull to the laptop, with their sha256:** the whole `../rec/` folder. It holds `agonogo_selftest.json`, `agonogo_selftest.log`, `venv_freeze.txt`, `T9_record.json` (the executed closure and the opened-files record of the full pass), and `pass1.json`, `pass3.json`, `pass_cap.json`, `pass_error.json`. These are records only; the synthetic worlds stay on the host and are deleted with the temporary folders. Records go to `~/vsps_out/a_gonogo_code/selftest/r1/` until the code is committed at G1 (SELFTEST_PLAN "Records", home paths masked as under CC-607b).

## What this run covers (SELFTEST_PLAN ids)

| Group | Ids | Notes |
|---|---|---|
| `T1` | T1 | 30-image hand world, with rational hand values for all 24 cells on both backbones' routes, plain and on common support. It includes empty-reference, unmapped-only and no-present images. Also the coincidences. |
| `T2` | T2 (a)–(e) | 60 orders against an independent enumeration; additive game; V × P_h interaction (φ_V, φ_Ph, u_V); efficiency in 501 rows; 15 structural zeros (exactly 0 on a game with the registered coincidence); P_h split 40 and 20; 24 orders with P_h last; order-dependence flag |
| `T3` | T3 | β = Σ w F and φ = Σ w φ(s) on random grids, in every row |
| `T4` | T4 | h, w and s*; the tie rule on exact ties; the M check at 1e-10 and at one changed caption (1/600). The RANKS-before-references order is checked from the T9 record in group P. |
| `T5` | T5 | Leave-one-out refits against direct fits (every cell, Δ_{−s} per row, one reference); J1 ordered, broken and tied; J2 edges (0.99 and 1.00; counts at 25 ± 5 and ± 6 with B = 1000; zero count; interval below 0) |
| `T6` | T6 and CC-608 J01 | Every condition of 7.0 at its edge, Holm at p_holm 0.05 against 0.052, rank 1 with raw p 0.02, and the J01 rank-1, rank-2 and tie cases at B = 500 in both tie orders. No flag at B = 1000; the p formula; LEV0. |
| `T7` | T7 (h)–(k) | The first-match list against the hand rule on 2,187 combinations, the explicit hand rows, the state and verdict hand tables, and NOT_RUN. One synthetic world per verdict: GO, CONDITIONAL-ONE, CONDITIONAL-OPEN and NO-GO, with B = 500 with the flag and B = 1000 without. Word and character caps; J02; the J03 "part of" forms checked against the PREREG 18.1 text typed into the test; the shares clause; N2. |
| `T8` | T8 (a)–(g) | Hook in a child process: never-list; hash-only paths from a plain open and from `bracket.check_pins`; parse lists; a closure file by `open()` and by import; Popen; no list; P1 and P3; a write to a read-only entry |
| `T10` | T10 | Tolerances 0.005 and 0.01 at their edges; dropped key; the first failing anchor is named |
| `T12` | T12 | Custody: a caption and per-image data are caught. Write-once: a second write is refused. The sidecar holds the output's sha256. |
| `P` | T9, T4 (order), T10, T11, T12, T13 | Five `gonogo.py selftest` passes:<br>1. zero anchor keys: both NR, NO VERDICT;<br>2. keys from pass 1: the full pass and the T9 record (violations, closure, RANKS before the first reference open, M checks, every registered-route coincidence, outputs and sidecars, fill caps, versions);<br>3. A1 off by 0.006 and one A7 key removed: the first backbone NR, the second runs, the key dropped and printed;<br>4. and 5. a simulated cap and a simulated error: only `NOT_RUN.json` and its sidecar remain. |

## What this run does not cover, and where each item runs

| Item | Why not here | Where and when |
|---|---|---|
| Real-data anchors A1–A5 and A7, the real census, the real closure check | They read references, labels and committed results; custody forbids them on the test host | Inside the one laptop invocation `gonogo.py run` (after G1 and CON, licence LIC-gonogo-run). A failed anchor gives NR, not a crash. |
| `bracket.check_pins` and `score_g2b.check_pins` on real pins, and the `git show HEAD:` Popen in a real repository | The synthetic tree is not the repository | The laptop run. T8 checks that the hook lets both through from their frames. |
| The A3 provenance read (CC-608 J04), the sidecar hashing, the held-out count | G1 builder steps | Laptop at G1 |
