# Paper A, base repeats (part 3) of XM3600-600: result note

Written 2026-12-01 (UTC) at the one-judge result read of ruling CC-584. It reports the registered quality measure and the order counts, and adds no verdict, interval, threshold or adjective.

## 1. Object and status

- `A_REPEAT_AGREEMENT.json`, sha256 `3d8cbe2a977e8fd7283a1d5cb6cfdfc0b87e7c56f1d9d503b12e01d8da822d30`, produced once and read once. LOG: LIC-1202a-a-repeat, OPS-1202a (start, 2026-12-01T17:59:49Z), OPS-1202b (end, 17:59:50Z, exit 0).
- Registration: labelling plan v1.1 (8ad28f67) section 4, "Within annotator. Agreement of the 150 repeats with the first answer."; section 5, "The part-1 answer is the label; the part-3 answer is used only for within-annotator agreement."; A-CERT v1.1 (e564b7b1) section 6, "Control agreement (443 questions) and repeat agreement (150) are reported whatever their value; they gate nothing."; section 12.7 (separate, later unsealing).
- Label: single annotator. Verdict: null. Development data (XM3600-600); no test set was read.
- Code: `scripts/a_repeat/repeat_agreement.py` (5aa407d2), committed at 26879c8 before the run under ruling CC-575. Inputs, by sha256: scored label copy ba362466, final label copy d338896f, key a2cef894. The shas in the file equal these pins.

## 2. The registered figure

Repeats (part 3, single annotator): the last answer equals the part-1 answer on 129 of the 150 repeated questions (86.0%), counting all four answers; no interval is registered. The figure is reported whatever its value and gates nothing. The repeats were not hidden: they form a part of their own, asked after the annotator had been told the registered part-1 verdicts (2026-11-12). 0 later lines on part-1 questions were ignored.

Two choices that the registration left open were fixed before the run and disclosed (ruling CC-575, O3 and O4): part-1 answers come from the scored copy, with later lines ignored and counted; a missing answer is a fault.

## 3. Order of the answers and the telling of the part-1 verdicts (CC-369 W1; counts of questions, no answer enters)

| Part | Questions | Answered when the annotator was told (OPS-1113q, 2026-11-12) | Last line before | Last line after |
|---|---|---|---|---|
| 2 | 2,100 | 713 | 713 | 1,387 |
| 3 | 150 | 0 | 0 | 150 |

Disclosure sentence beside the figure (CC-369 ruling 8, with the words in brackets added under CC-575, O5 (c)): "The annotator was told the registered verdicts of the part-1 analysis on 2026-11-12, after he had finished part 1 and before he labelled [1,387 of the 2,100 questions on] the classes without an Open Images mapping (part 2), the 150 repeated questions (part 3) and the top-up session; the agreement figures and per-pair results of part 1 were withheld from him until he had finished all his labelling. The part-1 verdicts use none of the later labels and change only through the second-annotator agreement rule."

**Correction of a committed record.** `data/results/a_cert_e3/E3_RESULT_NOTE.md` (387db10c, commit fca8ad2), section 1 item 6, prints the sentence without the words in brackets. For 713 of the 2,100 part-2 questions it is false: they had been answered when the annotator was told, and none of those answers was changed afterwards. That file is not edited; this note corrects it. Its other statements on the order (part 3, top-up) stand. No row of that note uses a part-2 answer of the base session.

## 4. Departure recorded

The licence line asks for no other I/O-heavy job. Load at the run: 1.04, 1.61, 2.23 (1, 5 and 15 minutes), and other read-only work was open on the same machine. The script is a fixed function of three pinned files, so load cannot change its output; the check of the input shas passed inside the run.

## 5. What this does not show

Nothing about agreement between two annotators; nothing about the answers of part 2, whose rows stay sealed; no verdict of the paper depends on it, and no comparison with the repeats of the top-up session is registered.
