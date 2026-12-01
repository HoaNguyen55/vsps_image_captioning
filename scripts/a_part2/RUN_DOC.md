# Run document: A-CERT part 2, Paper A

Nothing has run on real data; the tests of round 1 failed (OPS-1202p), those of round 2 passed (OPS-1202v), and the present bytes hold the blocks of CC-588. What each step needs, in this order:
1. One-judge code read of these files (CC-588).
2. Test records of `test_a_part2.py` on the committed bytes, run on the investigator's PC with synthetic worlds only (RUN_TESTS.md): all checks pass, every mutant KILLED by a named check, shas equal to SHA256SUMS. No self-test or mutant on the laptop; the dry passes inside the two modes are part of the program and are named in the licence lines (CC-588, O19). CC-575 ruling 6 does not cover this code (numpy, repository modules).
3. Gatekeeper commit to `scripts/a_part2/` (a_part2.py, test_a_part2.py, TREE.sha256, RUN_DOC.md, RUN_TESTS.md, DESIGN.md, SHA256SUMS; the test records stay outside the repository, their sha256 on the LOG). The code refuses to run unless it equals HEAD.
4. A licence line for `freeze`, and a second one for `score` after the commit of the freeze (named laptop exceptions to PI-1111j, as CC-480 ruling 6 and CC-575), both citing PI-1202a item 3. CC-584 is closed (its W5 binds the result read).
5. `freeze`, then its LOG line, then its commit (below), then the second licence line, then `score`.

Triggers for both modes, quoted in each START line (8-hex prefixes): `git diff --quiet HEAD` on scripts/a_part2, scripts/a_cert/a_cert.py, scripts/a_repeat/repeat_agreement.py; disk shas equal the commit list; no rating server (`ss -ltn` shows no port 8790 to 8793); no other I/O-heavy job; load recorded; interpreter 3.12.3 and numpy 2.5.4 of `~/.venvs/c_stage1_lists` (the interpreter of OPS-1112ch); the folder `~/vsps_out/a_part2_run` absent before step A. Estimates: 200 to 300 MB; `freeze` two minutes, `score` one (the dry passes of DESIGN.md §3 included).

Step A, label-free, once:

    cd /mnt/d/vsps_image_captioning && umask 077 && mkdir ~/vsps_out/a_part2_run &&
    OMP_NUM_THREADS=2 nice -n 15 ~/.venvs/c_stage1_lists/bin/python -I -B scripts/a_part2/a_part2.py freeze

It reads no label and no key. It writes only after four dry passes of the whole analysis on made-up answers (CC-588, O19); a fault in one of them is printed as any fault (`label-free`), writes nothing and is a set-up fault. Output `~/vsps_out/a_part2_run/FREEZE_PART2.json`, mode 400. Then one LOG line containing `FREEZE_PART2` and the full sha256 that was printed, and a gatekeeper commit of a byte copy as `data/results/a_cert_part2/FREEZE_PART2.json`. `score` refuses unless that copy equals HEAD and the file of step A. Nobody opens it before the result read, except the gatekeeper's scans.

Step B, once:

    cd /mnt/d/vsps_image_captioning && umask 077 &&
    OMP_NUM_THREADS=2 nice -n 15 ~/.venvs/c_stage1_lists/bin/python -I -B scripts/a_part2/a_part2.py score \
      --labels-part1 ~/vsps_labels/xm600_gold/labels_PI.20261112T181546Z.jsonl \
      --labels-final ~/vsps_labels/xm600_gold/labels_PI.20261114T032528Z.jsonl \
      --key ~/vsps_labels/xm600_gold/key.json

The shas (ba362466, d338896f, a2cef894) and both output paths are constants of the code; a file with another sha is refused. The folder of the final copy is that of the repeat run (LIC-1202a). Output `~/vsps_out/a_part2_run/A_CERT_PART2_RESULT.json`, mode 400: words, P_c, H2a, H2a_other_reading, H2b, H3, H3_other_reading, H3_secondary, I537_sensitivity, shas.

Prints `WROTE <sha256>` or `FAULT <code or class name> <label-free|after-labels>`. Exit 0; 2 on a fault, with nothing written; 1 before anything starts if `a_cert.py` or `repeat_agreement.py` differs from its pin. numpy may print a warning line, which holds no value.

Fault rule (registration §12 step 5): logged by code only; no fix, rerun or retry without a one-judge read that sees the fault line; a second fault stops this and goes to the investigator. A fault with `label-free` happened before the first label byte and is a set-up fault (CC-372 ruling 8): it needs the read too, but it does not count as the second fault. A failed `mkdir`, or a refused argument, is not a start.

After the run: an END line with the result sha and exit status; nobody opens the JSON before its own one-judge result read; it is not committed before that; nothing to the second rater; nothing to the investigator before the read. The rows are reported whatever they are (PI-1202a). The read fills the disclosures of DESIGN.md §8 from the repeat result (its read, CC-584, comes first).

## Licence lines

Their text is in ruling CC-588 (one for `freeze`, one for `score`); the coordinator writes them, never before steps 1 to 3 (first line) and never before the commit of the freeze (second line). Without its line neither mode is started.
