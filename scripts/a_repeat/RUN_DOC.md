# Run document: base repeat agreement (150 part-3 questions), Paper A

Nothing has been run on real data. Before the ONE run, in this order:
1. One-judge code read of these files, ruling every item of OPEN.txt.
2. The test evidence is the laptop run of `test_repeat_agreement.py` on the committed bytes with synthetic data (CC-575 ruling 6 narrows CC-566 ruling 4(ii)(2): standard library only, under two minutes, same interpreter as the run).
3. Gatekeeper commit; the run uses the committed blob (sha256 = SHA256SUMS).
4. A separate, named licence line (laptop exception) on the decisions log.
5. A START line on the log: the command and 8-hex prefixes of the inputs and of the script.

Registered definition (plan v1.1 §4, §5; quoted):
- "Within annotator. Agreement of the 150 repeats with the first answer."
- "The part-1 answer is the label; the part-3 answer is used only for within-annotator agreement."
- "a changed answer is a new line, the last line wins, all lines are kept" (§3)
- "Control agreement (443 questions) and repeat agreement (150) are reported whatever their value; they gate nothing." (A-CERT v1.1 §6)
No interval and no verdict are registered; none is computed. Committed precedent: `a_cert.py` score_core, `quality.repeat_agreement`.
W11 (CC-369; CC-566 ruling 4(ii)(1)): part-1 answers from the scored copy; part 3 from the final copy, which must extend it byte for byte.

Command, once, from the committed folder. Paths and shas come from the decisions log (l.2361 OPS-1112ch; l.2569 OPS-1114ac); the files were not touched to write this. l.2569 gives the copy's file name only; its folder is assumed to be that of l.2361.

    umask 077; mkdir ~/vsps_out/a_repeat_run &&
    nice -n 15 /usr/bin/python3 -I -B repeat_agreement.py \
      --labels-part1 ~/vsps_labels/xm600_gold/labels_PI.20261112T181546Z.jsonl \
      --labels-part1-sha ba362466ebd9c50918076dcf5865fbac9c5cd6482288f4251fa1f76e0f2718b4 \
      --labels-final ~/vsps_labels/xm600_gold/labels_PI.20261114T032528Z.jsonl \
      --labels-final-sha d338896f4c0c4bf6edd038b927ca4e0bab4149fd311f420508c1903f90c6a473 \
      --key ~/vsps_labels/xm600_gold/key.json \
      --key-sha a2cef89475675b66867577d399d7050ccf2925abc7a0b04f9572718a85a1c73a \
      --out ~/vsps_out/a_repeat_run/A_REPEAT_AGREEMENT.json

Reads: those three files and the script itself. Writes: one JSON, mode 400 under this umask (schema, label, verdict null, definition, n_repeat, agree, repeat_agreement, the W11 count of ignored late part-1 lines, the CC-369 W1 counts of part-2 and part-3 questions answered before and after the relay, shas). The three shas and the output path are also constants of the code; any other value is refused before a byte is read. Prints: `WROTE <sha256>` or `FAULT <code>`; never the figure, an answer, a question id or an image id. Exit 0, or 2 on a fault with nothing written. It refuses an existing output, any row whose annotator is not "PI" (a second rater's file), a missing, malformed or duplicate key entry, and any unanswered repeat or first answer. A fault is logged by code only: no fix, rerun or retry without a one-judge read that sees the fault line; a second fault stops this and goes to the investigator (A-CERT v1.1 section 12.5). A failed `mkdir` is not a start: the script was not invoked.

After the run: an END line with the result sha; nobody opens the JSON before its own one-judge result read. The CC-369 disclosure sentence goes beside the figure. The part-2 rows, kappa, per-annotator and second-rater figures are not in this code; the W1 counts of part-2 questions read no part-2 answer.
