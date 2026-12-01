# Design: A-CERT part 2 (Paper A), registered secondary rows on the second label part

Status: code and documents only. Nothing has run on real data. The tests of round 1 (pkg/) ran on the investigator's PC and failed (OPS-1202p): the I537 rows called `score_core` with the 537 images in the place of the 600, and its H2b block multiplies a 600-column row of ones with 537 counts. It would have faulted after the label read. Round 2 repairs it (§2, §3, §7b). The tests of round 2 (a_part2.py f786f051) passed there, 91 of 91 mutants (OPS-1202v). The present bytes add the other readings, the words on the certificate side and the check of the committed freeze, as ruled by CC-588, tell a refusal from a crash in the tests, and give each row the words that are true of it; their tests: RUN_TESTS.md.
Licensed in principle by PI-1202a item 3 (LOG, 2026-12-01T17:59:28Z): run once, reported whatever the result, single-annotator rows, the two-annotator condition stated as not computed, the order in which the part-1 verdicts were told stated, "its own code and ruling first". This package is the code. It licenses nothing.

REG = `A_CERT_ANALYSIS_REG_v1_1.md` (e564b7b1). PLAN = `XM600_GOLD_COMPLETION_PLAN_v1_1.md` (8ad28f67).

## 1. What is registered (quoted)

- REG §10: "Part 2 (classes without a mapping): `P_c` over mapped and unmapped classes; H2 and H3 repeated | secondary; separate later unsealing; partial part-2 labels are not used; gated by the part-2 kappa | plan §5, §6".
- PLAN §5: "The same quantity over mapped and unmapped classes together is secondary (part 2)." and "U and A stay unsettled and are counted."; "No propagation."; "Aggregation as registered: distinct mapped classes per caption, summed over images, image bootstrap as registered."
- PLAN §6: "Part 2 may be finished on another day; partial part-2 labels are not used."
- PLAN §4: "The 0.60 rule applies to the part-1 target kappa; part-2 results are gated the same way by the part-2 target kappa. Until the second annotator has labelled, every label-based number carries the words \"single annotator\"."
- REG §12 step 7: "Part 2, the second annotator and the top-up session are separate, later unsealings with their own LOG lines. They never change a part-1 verdict except through the kappa rule."
- CC-369 W11: part-1 answers from the scored copy ba362466.

## 2. How each quantity is computed

Every registered quantity comes from the committed `scripts/a_cert/a_cert.py` (2e872588), imported from the bytes that are hashed. Nothing in it is changed. The only change is the class set: `extend()` replaces the mapped class sets by all classes that a system or a reference names. The images, references, matcher, Open Images statuses and bootstrap streams are the part-1 ones.

| Row | Rule (REG) | Function, stream, sample |
|---|---|---|
| `P_c` per system | §3: `P_c = (pm + hy) / (pm + am + hy + hn)`, remainder ends `P_c_lo`, `P_c_hi`; counts pm, am, hy, hn, rem | `counts`, `pc_ends`; twelve systems on I600, and on I537 as the §1 sensitivity; 95% interval from the family's registered bootstrap on its own image set through `fam_slopes`, as row E1 does (Q25: the first 500 rows of `default_rng(0).integers(0, 600, (2000, 600))`; Q3: the 1,000 multinomial draws over I537) |
| H2a | §6: pairs 15 + 15 within family, 36 cross-family as a secondary row; `w0 = 0.20`; at least 10 CERTIFIED and 10 others; at most ⌊0.05 n⌋ unconfirmed and `V_c > V_n`; ties and undefined pairs excluded; interval of `V_c − V_n`, exact lower limit, three null rules; secondary: every grid w and `w_ev`, `w*` beside the confirmed status | `freeze_core` (cells, verdicts, `w*`, nulls), `score_core` (truth); B = 2,000, `boot_weights(600, default_rng(20261111), 2000)`, Q3 and cross pairs use its I537 entries |
| H2b | §6: covered iff `x_s_hi ≤ ⌊β(N_s; w0)⌋`; PASS at 11 of 12; "PASS (vacuous)" if no budget binds; x, U, β at every w, `ŵ` | `freeze_core`, `score_core`; I600 |
| H3 | §6: `N_u` = named by at least one caption set and without an Open Images status; `φ1`, `φ2`, `f̂0`, `X`, `X_hi`, `D`, `D_hi`; RESPECTED, VIOLATED, INCONCLUSIVE, NOT EVALUABLE; Bonferroni interval; reference-named pairs completed absent; ratio | `score_core`; I600; B = 2,000, seed 20261111 |
| H3 secondary | §6, last paragraph: all system-named pairs; `D_L` ("only consistent can be read"); the low ends of §4.4 beside `P_c` (in the H2b table, as in part 1) | `score_core` |
| I537 sensitivity | §1: "Twelve-system statistics use I600; the same on I537 is a sensitivity row." | `P_c` points (above); H2b and H3 by `twelve_rows` (`sys_cell`, `beta_B`, `counts`, `h3_row` on the index set), without rule labels. H2b has no bootstrap. H3's stream: `boot_weights(537, default_rng(20261111), 2000)`, ruled by CC-588 (no stream is written for this row; `score_core`'s H3 call takes the length of the index set). The same function on I600 must give `score_core`'s H2b and H3 in every common field, or the run stops (`F_ROWS_DIFFER`) |

References: the two per image of REG §4.2 (`draw_two`, seed 20261111); the part-1 draw.
Completed status of an unmapped class: it has no Open Images status, so Y is present, N is absent, U and A are the remainder. Nothing is propagated between classes.

Not in this run (reasons in CC-588): H1 and slopes, H2d, the other certificate rows (V-H, first two references, C-label), the adversarial corner, quality figures, gold (ii), U and A rates per class, kappa, per-annotator rows, any top-up label.

The registration does not write out the class sets of the repeat. Ruling CC-588: rows H2a, H2b and H3 use mapped and unmapped classes on both sides. Two other readings are printed beside them, without a verdict of their own: H2a with the certified set and orientation of FREEZE.json (mapped classes) against the truth over all classes (its label is fixed by that freeze), and H3 on the unmapped pairs only. H2b and H3 with the FREEZE.json side hold no part-2 answer: they are the printed part-1 rows and need no run. The mapped pairs enter with their part-1 answers, which are known; only the unmapped part is new. H2a in the other reading: `score_core` with the pairs of FREEZE.json and the slope ranges of the all-class side (the STOP guard of H1 compares all-class slopes; no slope is printed).

## 3. Two steps, because the certificate side must be fixed before the labels

REG §8 requires the certificate side to be written without labels, hashed and pinned on the LOG before unsealing; §6: the certified set is never recomputed after labels. FREEZE.json (c51ea7dc) holds the mapped classes only. `freeze` writes the same quantities over all classes to FREEZE_PART2.json, label-free. `score` refuses without a LOG line that holds the words FREEZE_PART2 and its sha256, refuses unless the same bytes are committed as data/results/a_cert_part2/FREEZE_PART2.json, rebuilds the same quantities, and refuses if they differ from the file. Only then are the key and the labels read. Before it writes anything, `freeze` also passes the whole analysis (parser, `score_core` on both class sets, all rows, the JSON form) over the real world with four sets of made-up answers (Y, N, U, A in turn; all Y; all N; all U), and drops the figures; `score` repeats the first of them before it opens the key. Whatever fails on a shape, an index set or an empty cell therefore fails without a label. H2a's evaluability and any H2b outcome fixed by Open Images statuses alone are therefore declared before unsealing. The fault on a reference-only certificate at w = 0 (addendum VP v1.1, §V.4a) stays.

## 4. Inputs

| Input | Pin and its source | Kind |
|---|---|---|
| `a_cert.py` 2e872588 | `scripts/a_cert/SHA256SUMS`; constant | code, checked before import |
| `repeat_agreement.py` 5aa407d2 | CC-575 commit list; constant | code: key and label parsers, one-write function, the three pins below |
| REG e564b7b1, PLAN 8ad28f67 | constants; also equal to HEAD | registered text |
| `FREEZE.json` c51ea7dc | LOG OPS-1112h; constant | committed, label-free |
| `A_CERT_RESULT.json` 7492a16c | LOG PIN-1112-a-cert-RESULT; constant | committed part-1 result; machine equality check only |
| captions, references, Open Images labels, maps, `bracket.py` and its inputs | pinned inside FREEZE.json, `bracket.py` and BUILD.json; compared with FREEZE.json's `pins` | the part-1 world, read by `a_cert._load_world` (which also hashes `assignment.json`, without parsing it) |
| `labels_PI.20261112T181546Z.jsonl` ba362466 | LOG OPS-1112cf, OPS-1112ch | LABEL FILE: only the run opens it |
| `labels_PI.20261114T032528Z.jsonl` d338896f | LOG OPS-1114ac | LABEL FILE: only the run opens it |
| `key.json` a2cef894 | PLAN §8 | KEY FILE: only the run opens it; fields image, class, part, role |
| FREEZE_PART2.json | sha256 on the LOG after `freeze` | written by this code, label-free |

Never read: the second rater's files, the top-up files, the practice files, `overlap_images.txt`, the repeat result.

## 5. Checks before a figure exists (all fail closed)

Code, registered texts and script equal to HEAD; world pins equal to FREEZE.json; 600 and 537 images; frozen side equal to the pinned file; key sha, qid formula, part and role counts (2,233, 2,100, 150; 1,790 targets); the part-1 and part-2 targets of the key are exactly the named pairs that the world gives (a part confusion or a foreign pair refuses the run); final copy extends the scored copy; every row has the annotator "PI", a known question and a label in Y, N, U, A; every part-1 question answered in the scored copy and every part-2 question in the final copy; H2a, H2b and H3 of part 1 recomputed in memory from the scored copy equal the committed result in every count and label (`F_PART1_NOT_REPRODUCED` otherwise); two computations of each `P_c` agree; two computations of H2b and H3 on I600 agree.

## 6. Why the functions that are not reported cannot spoil the run

`score_core` computes everything in one pass, so H1, H2d and the gold rows over all classes exist in memory. They are not written. Can they fault?
- §5 STOP of H1. For each system, at fixed recall, F is non-decreasing in P, and the settled or remainder-end precision lies between "all unknown absent" and "all unknown present". The slope is linear in the six values, so it lies inside the corner range, whose ends are those two completions. The range is rebuilt for the same class sets. The stop cannot be reached by any set of answers.
- H2d stops only on `w* = 0`, which is excluded in the label-free step (§V.4a fault), and in FREEZE.json (read by the other reading of H2a) by the same fault of the part-1 freeze.
The alternative, retyping the blocks of H2 and H3, would put new code on the registered figures.

## 7. Output and secrecy

One JSON: `words`, eight rows, shas. No question id, image id, class name or per-question value. The pair table holds an index, the scope, the verdict, `w*` and the confirmed status (as part 1). stdout: `WROTE <sha256>` or `FAULT <code or class name> <label-free|after-labels>`.

## 7b. Index sets and full arrays, read again place by place

| Place | Array | Index |
|---|---|---|
| `pc_rows`: `pc_ends(c, ones(1, len(idx)), idx)` | counts over 600 images | weights have len(idx) columns: 600 or 537 |
| `pc_rows`: `fam_slopes(w2, fam, add)` | `add` holds 600 values; Q25 adds to its 600 rows, Q3 to `rows[s]["pm"]` (600 values) and indexes afterwards | the family's registered index and weights, untouched |
| `pc_rows`, counts | `v[idx].sum()` | per image set |
| `twelve_rows`: `sys_cell`, `h3_row`, the reference-named count | lists over 600 images, read at `idx` | weights `boot_weights(len(idx), ...)`, `h3_row` multiplies them with `per[x][idx]` |
| `twelve_rows`: `counts` | 600 values, then `[idx]` | – |
| `score_core` (three uses) | always the part-1 index sets (I600 and I537 in their own places), never an exchanged set | `one` has 600 columns, `Wt[:, idx]` per pair scope |
| `freeze_core` | as the part-1 freeze | – |
| `draw_two` | always over the 600 images (a draw on a subset would pick other references) | – |

## 8. Words every row carries

Printed in the file on every row (`WORDS`), after the sentence of Section 6.7.1 ("the kappa step of the rule was not applied: no verdict was kept or turned into a sensitivity analysis by it, and every verdict that uses the labels carries the words \"single annotator\""):
1. "single annotator; new labels on previously analysed captions; secondary (…part 2: mapped and unmapped classes together)".
2. The part-2 target kappa was not computed and not applied.
3. The annotator was told the registered part-1 verdicts on 2026-11-12, after part 1 and before part 2 was finished; some part-2 answers came before and some after; no row separates them.
4. The rule labels are secondary and not among the seven registered predictions.
5. The certificate side over all classes was computed label-free after the part-1 results were known; only the unmapped part of a row is new.
6. The registration does not write out the class sets; the other readings are printed beside (CC-588).
Points 1, 5 and 6 are worded row by row where a row differs (`ROW_WORDS`: P_c, both other readings, H3 secondary, I537): the other reading of H2a uses the certified set pinned on 2026-11-11; the other reading of H3 holds no mapped pair; the label-free figures of the all-system-named row, I537 and the other reading of H3 are not in the pinned freeze; every count of `D_L`, its phi included, uses the answers.

The text that prints the rows also carries, filled by the result read:
- the CC-369 sentence with its part-2 half corrected (CC-575 ruling 5(c)), in the bracketed form and with the counts that CC-584 rules 3 and W5 fix (`relay_split_cc369_w1` of the repeat result);
- CC-397 N3: "bóng" (213 questions) and "cầu" (84) are part-2 classes whose meaning was clarified to the annotator during part 2 (OPS-1114aa, OPS-1114ab; 2026-11-14, about 01:13Z and 01:19Z); some answers on the two words may predate it, nothing was done to them afterwards, and the last line before the end of the session counts (CC-397 ruling 3); the fourth answer ("Mơ hồ") was closed for these two words by the clarification;
- if H2a is FAIL or VALID, NOT DISCRIMINATING, the fixed sentences of REG §6, H2a; if it is NOT EVALUABLE, the words "declared at the freeze, before unsealing"; the CC-369 rulings 4 and W2, W3 wording (no support for the method from the 0.30 and 0.50 rows; how many budgets bind beside H2b);
- "partial" is never used: an incomplete part 2 is refused.

## 9. What the writer had seen

The writer read the part-1 outcomes (CC-369, Section 6.7 of the paper) and the released top-up rows (Supplementary S11.9 and CC-566). The writer opened, listed or searched no label, key, assignment, practice, second-rater, repeat-result or FREEZE file and no part-2 answer. The readings ruled by CC-588 do not depend on a part-2 result, which nobody has seen; their writer and their judge knew the part-1 results.
