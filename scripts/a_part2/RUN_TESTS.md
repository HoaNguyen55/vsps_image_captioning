# Test run (investigator's PC; synthetic worlds only)

Round 7; these bytes have not run before. Use a new folder (rounds 1 and 2 ran in ~/vsps_host/a_part2); the commands below name it a_part2_r7. It takes about half an hour (estimate). On the laptop only a syntax check and a static check of the mutant targets were made (each target occurs once in a_part2.py; each mutated source parses). A failure may therefore be a defect of the test file: it comes back to the writer with the whole log (after "unmutated source: FAIL" one DETAIL line per failed check, with the trace of the fault; synthetic data only), and the new bytes are read again.

What leaves the laptop: the code files of TREE.sha256 (40 files: the tree of `scripts/a_cert/host_checks_perann/` without the kappa and per-annotator scripts, plus `scripts/a_repeat/repeat_agreement.py`; code and two public word lists) and this folder. No label, key, assignment, caption, reference, result, freeze, registration or log file: the tests build their own.

On the laptop (repository root), `tree` a new folder on ext4:

    (cd /mnt/d/vsps_image_captioning && sha256sum -c --quiet scripts/a_part2/TREE.sha256)
    # copy the files of TREE.sha256 and scripts/a_part2/ into tree/, then tree/ to the PC, e.g. ~/vsps_host/a_part2_r7/tree

Before the commit, scripts/a_part2/ is this folder.

On the PC (one folder, Python 3.12 with numpy 2.5.4 as in the part-1 host records; if Python 3.12 is not there, stop and tell the coordinator, do not use another version):

    cd ~/vsps_host/a_part2_r7/tree && sha256sum -c --quiet scripts/a_part2/TREE.sha256 &&
    (cd scripts/a_part2 && sha256sum -c --quiet SHA256SUMS) &&
    python3.12 -m venv ../venv && ../venv/bin/pip install numpy==2.5.4 &&
    env CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=2 nice -n 19 ../venv/bin/python -I -B scripts/a_part2/test_a_part2.py ../test_a_part2.json > ../test_a_part2.log 2>&1; echo "rc $?" >> ../test_a_part2.log
    ../venv/bin/pip freeze > ../venv_freeze.txt

Accept only if: rc 0; "unmutated source: PASS"; "mutants killed: 106 of 106"; no SURVIVED, CRASH or BAD_TARGET line; `script_sha256` and `test_sha256` of the record equal SHA256SUMS; numpy 2.5.4. Pull the record, the log and venv_freeze.txt with their sha256. A mutant counts as killed only by a named check that fails. If that check is a run (valid_run or a name that ends in _runs), the kill counts only if the mutated program refused by a code of its own (F_...); an exception of the program is printed as CRASH and is not a kill. For every kill the record holds the line that the program printed last. Any FAIL, SURVIVED, CRASH or BAD_TARGET line: no commit, no second run of the same bytes; the log goes to the judge. The tests run on Python 3.12.x of the PC, the analysis on 3.12.3 of the laptop, both with numpy 2.5.4.

Worlds: a 40-image fixture of `a_cert.py` with five more unmapped classes, one of them named only by references; answers random, all Y, all N, all U, all A on part 2; a tie; equal references (budgets bind); a system without mentions; a function that fails on an index subset (the defect of round 1), which must stop `freeze`, or `score` before the key; rows on I600 that differ from `score_core`; all controls and repeats changed. Every figure is compared with a plain reference in the test file. Refusals: missing files, changed shas, uncommitted code, changed freeze, no LOG line, existing output, label tree, extra or missing key rows, part confusion, pairs nobody names, partial part 2, part 1 answered late, second rater's name and rows, foreign question, wrong field, wrong value, torn line, not extending, part 1 not reproduced, freeze not committed, another file committed.
