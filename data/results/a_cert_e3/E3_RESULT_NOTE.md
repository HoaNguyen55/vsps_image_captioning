# Paper A, other-family development arm (addendum E3): result note for rows E1 to E6 and the E6 split

Written 2026-11-30 from 20:41Z (`date -u`) by the judge of ruling CC-566, at the one-judge result read that addendum E3 §6 step 4 requires. AI opinion; it is not the investigator's approval. The note reports the rows as registered. It adds no verdict or threshold. The only readings it prints are those that rulings already fix (CC-369 ruling 4, W2, W3; CC-386 rulings 3 and 5; O6; O12).

## 0. What this note reports, and its status

- **Objects** (each produced once, read once here; mode read-only):
  - `data/results/a_cert_e3/score/A_CERT_E3_RESULT.json`, sha256 `7223887849d3306a171aefafbf1167236e4eb04d5221fbc5035310abc6083fc0`. Run on 2026-11-30 from 20:32:31Z to 20:32:37Z, exit 0 (LOG OPS-1128hb-a-e3-score-start and -end).
  - `data/results/a_cert_e3/split/A_CERT_E3_E6_SPLIT.json`, sha256 `baa576d3c3cda949c11e6802f3820b9b346788d099fd64116bd47b09fe613477`. Run on 2026-11-30 from 20:33:40Z to 20:33:49Z, exit 0 (LOG LIC-1201a-a-e6-split and OPS-1128hc-a-e6-split-start and -end).
- **Registration.** Addendum E3 v1, `manuscript/prereg/2026-11-11_a_cert/A_CERT_ADDENDUM_E3_v1.md` (c0eee4fb), §5 rows E1-E6 and §9 choices O1-O12. It adds rows to the other-family row of A-CERT v1.1 §10 (e564b7b1). The E6 split is registered by LOG line REG-1119a-topup-e6-split, and its same-map definition is fixed by ruling CC-480 ruling 4.
- **Status.** This is a development arm on XM3600-600. Its role is development only (PI-1105k, PI-1107c). The captions are new decodes, by four models of other families, on images that were analysed before, and the labels are new. No test set was read. No row is a hypothesis, and no verdict attaches to any row (addendum §0, §5). No row changes any registered verdict of A-CERT v1.1, gold (ii) of the twelve systems, or any registered label of Paper A (addendum §7).
- **Row label, as registered (printed on every row below):** "development; new decodes on previously analysed images; new labels; single annotator until the second annotator's top-up overlap is labelled".
  - **Reader's line, beside the label:** the "until" clause cannot occur. The second annotator's top-up overlap was never built or licensed (CC-355 N9, CC-367 7(d)). The second rater's base labels are not the study's data: the CC-462 deadline lapsed on 2026-11-25T16:43Z (LOG OPS-1128gw; PI-1120a). So "single annotator" is permanent for every row of this note.
- **Systems S_E (8 caption sets, 4 models, two prompts each):** Aya-Vision-8B, LLaVA-1.6-Mistral-7B and SmolVLM2-2.2B (first batch, 7a), and Gemma-3-4B-it (added batch, 7c). The stored keys are `ae3_aya_vision_8b`, `ae3_llava16_mistral_7b`, `ae3_smolvlm2_2b` and `ae3_gemma3_4b_lb26`, each with `_xm600-detailed` and `_xm600-short`; the names are those of `manuscript/prereg/2026-11-12_a_e3_arm/A_E3_ADDENDUM_MODELS_v1.md`. Granite-Vision-3.3-2B was added with Gemma but is not in S_E: only models in the pulled passed lists enter (addendum §0).

## 1. Disclosures printed beside every row

1. **Annotator** (addendum §2, verbatim): "The PI, an author who knows the study. He saw every value while labelling. He cannot see which caption set or reference named a pair."
2. **Images seen** (verbatim): "The PI has seen these images in part 1."
3. **Disclosed leak** (verbatim): "The annotator knows that a top-up session asks about pairs named by new models, so that group is not blind. Which of the new models named a pair is still hidden. The 50 old repeats and the controls dilute the group, and they give a cross-session test-retest figure (run document §9.2)."
4. **Images and captions** (verbatim): "The 600 images were analysed before. The S_E captions are new decodes on these images; the labels are new."
5. **Kappa text** (as stored): "single annotator: the top-up target kappa (plan §4, 0.60, top-up overlap only; O7) waits for the second annotator; a row that uses base labels also carries the base part-1 kappa outcome when it exists (CC-355 N5)". **Reader's line:** no base kappa exists, and none will (CC-462 lapse, OPS-1128gw). No top-up kappa exists. The plan §4 rule that would turn label-based results into a sensitivity analysis at kappa < 0.60 therefore cannot be applied in either direction.
6. **Part-1 verdicts known before the top-up** (CC-369 bias sentence; CC-366 W3; CC-371 W5 (d)): "The annotator was told the registered verdicts of the part-1 analysis on 2026-11-12, after he had finished part 1 and before he labelled the classes without an Open Images mapping (part 2), the 150 repeated questions (part 3) and the top-up session; the agreement figures and per-pair results of part 1 were withheld from him until he had finished all his labelling. The part-1 verdicts use none of the later labels and change only through the second-annotator agreement rule." Relay line OPS-1113q, 2026-11-12T18:57:20Z (01:57 on 13 November, Vietnam time). The withholding clause stands: the part-1 figures were released only at OPS-1128gs, after the top-up session-end line OPS-1128gr, and the investigator confirmed that he opened no held line or file before it (PI-1130k). So row E6 keeps its blind reading (CC-429 ruling 12).
7. **Top-up after watching the second rater** (CC-457). Two texts were fixed before the data, and they differ. CC-563 ruling 13(a) treats them as one item; the transfer read chooses between them. Both are filled here.
   - J1 ruling 5 (CC-457_J1.txt l.149-151; marked "either variant"): "The first annotator's top-up session was held after he had watched the second rater's session; 142 of the second rater's 150 images carry top-up questions. Cross-session repeat agreement is reported for all repeats and, separately, for repeats outside the second rater's images, a split fixed before the top-up session."
   - J3 ruling 8e (CC-457_J3.txt l.128-132). Its bracketed clause is kept, because 10 of the 50 repeats fall on those images (split row (iii)): "The first annotator labelled the additional pairs after observing the second annotator's session. None of the additional pairs had been asked of the second annotator, but 142 of the 150 doubly labelled images carry additional pairs, and any of the 50 repeated base questions that fall on those 150 images are pairs whose answers by the second annotator he had seen. Cross-session agreement is reported over all 50 repeats, as registered, and over the repeats on the other images, a split fixed before the session."
   - The split is registered by REG-1119a-topup-e6-split (2026-11-18T17:07:15Z, before the first top-up start line).
8. **Added models** (CC-359 ruling 1(b); printed on each Gemma-3-4B-it row, as stored): "added after the first batch (A-E3 addendum); second software environment (PyTorch 2.6.0)". If any row enters a paper, the full CC-359 1(b) paper sentence replaces the addendum §1 sentence there.
9. **Code deviation R1** (CC-366 ruling 2 R1 and N5): the S_E hook sits in a new file, `scripts/a_cert/a_cert_e3.py`, not "in `scripts/a_cert/a_cert.py` only" as addendum §3 says. `a_cert.py` (2e872588) is byte-identical to the code of the part-1 score. `_load_world()` and `load_systems()` are called unchanged, and the 12-system gate was reproduced before FREEZE_E3.
10. **Two script shas** (CC-371 ruling 1; W5 (b)): FREEZE_E3 (59308edb) was written by script cc56f36f, and the scores by aec32aa0. Every function that feeds FREEZE_E3 is byte-identical in the two (CC-371 ruling 1). FREEZE_E3 provenance `build_topup1_sha256` = 6a041191… = BUILD_TOPUP1.json = PIN-1112-a-e3-topup1 (CC-366 N2; CC-371 W5 (a)): checked.
11. **Session record.** Top-up labelling took place in person at the investigator's laptop, on a local address with no tunnel, on 2026-11-30 from about 21:28 to 23:46 Vietnam time (OPS-1128gp to OPS-1128gr). An earlier attempt on a phone, on 2026-11-27, saved no answer (OPS-1127h, OPS-1127hp). Two departures were recorded; see §3.
12. **Part 2 of the top-up.** The 988 part-2 target answers enter no row of this note. Addendum §6 step 5 sends them to the part-2 kappa rule, which cannot be applied (disclosure 5). No registered row reads them.

## 2. Rows E1-E6 (all: row label of §0; single annotator; development; no verdict)

### E1. Completed precision P_c on mapped classes, I600 (A-CERT §3; O1 bootstrap; O11 remainder ends)

| System | Batch | P_c | 95% interval | P_c_lo | P_c_hi | pm / am / hy / hn / rem |
|---|---|---|---|---|---|---|
| Aya-Vision-8B, detailed | 7a | 78.33 | [76.07, 80.26] | 73.67 | 79.62 | 612 / 61 / 577 / 268 / 96 |
| Aya-Vision-8B, short | 7a | 90.42 | [87.96, 92.54] | 86.55 | 90.83 | 451 / 27 / 276 / 50 / 36 |
| Gemma-3-4B-it, detailed (added, PyTorch 2.6.0) | 7c | 80.35 | [77.80, 82.85] | 75.73 | 81.48 | 492 / 42 / 391 / 174 / 67 |
| Gemma-3-4B-it, short (added, PyTorch 2.6.0) | 7c | 88.77 | [85.66, 92.06] | 85.74 | 89.15 | 287 / 15 / 116 / 36 / 16 |
| LLaVA-1.6-Mistral-7B, detailed | 7a | 76.15 | [72.81, 79.16] | 74.61 | 76.64 | 338 / 37 / 141 / 113 / 13 |
| LLaVA-1.6-Mistral-7B, short | 7a | 82.33 | [78.71, 85.88] | 81.45 | 82.52 | 301 / 20 / 81 / 62 / 5 |
| SmolVLM2-2.2B, detailed | 7a | 64.80 | [55.69, 73.36] | 63.28 | 65.63 | 57 / 5 / 24 / 39 / 3 |
| SmolVLM2-2.2B, short | 7a | 75.58 | [65.93, 84.21] | 74.71 | 75.86 | 40 / 4 / 25 / 17 / 1 |

pm/am: Open Images verified present/absent; hy/hn: human Y/N; rem: unsettled (U, A or unanswered). The SmolVLM2 sets name few mapped classes (125 and 86 settled pairs), so their intervals are wide.

### E2. H2a counts V_c and V_n, pairs with at least one member in S_E (w0 = 0.20 primary, grid secondary, α_S = 0.025; O2, O3)

- **Within-family pairs** (the two prompts of one model; 4 pairs, on I600). At w0 = 0.20, 0 of 4 pairs are certified. V_c is not defined, V_n = 0.750 (3 of 4 confirmed), and the interval of V_c − V_n is not defined (no certified pair).
- **Cross-family pairs** (printed apart, CC-355 W5; 120 pairs: 48 with a second-backbone member on I537, 72 on I600). At w0 = 0.20, 0 of 120 are certified. V_c is not defined, V_n = 0.783 (94 of 120 confirmed), and the interval is not defined.
- **Grid (secondary; no verdict):**

| w | within: certified (unconfirmed) | within V_c / V_n | cross: certified (unconfirmed) | cross V_c / V_n | E3 budget not covered at this w |
|---|---|---|---|---|---|
| 0, 0.10, 0.20 | 0 | – / 0.750 | 0 | – / 0.783 | no budget at w = 0; 0 of 8 at 0.10 and 0.20 |
| 0.30 | 1 (0) | 1.000 / 0.667 | 22 (0) | 1.000 / 0.735 | 1 of 8 |
| 0.50 | 2 (0) | 1.000 / 0.500 | 63 (1) | 0.984 / 0.561 | 8 of 8 |

- **Reading, as CC-369 ruling 4 and W3 bind for the same rows of part 1.** The rows at w = 0, 0.10 and 0.20 are vacuous (no pair certified). The rows at 0.30 and 0.50 are secondary and carry no verdict. The completed gold contradicts their floors for some systems: at 0.30 the budget does not cover 1 of the 8 systems, and at 0.50 it covers none. They give no support to the certification method. "Validated" is used nowhere.
- No split of E2 by partner family is printed. Any such split would be post hoc and labelled so (CC-366 4(c); CC-371 W5 (e)).

### E3. H2b budget coverage, systems in S_E (budgets from FREEZE_E3)

| System | x | x_hi | U | ⌊β(0.20)⌋ | covered | measured ŵ = f1/(f1+2x) |
|---|---|---|---|---|---|---|
| Aya-Vision-8B, detailed | 536 | 611 | 900 | 866 | yes (budget binds) | 0.250 |
| Aya-Vision-8B, short | 211 | 237 | 287 | 590 | yes | 0.355 |
| Gemma-3-4B-it, detailed (added) | 342 | 391 | 575 | 692 | yes | 0.289 |
| Gemma-3-4B-it, short (added) | 86 | 96 | 127 | 333 | yes | 0.409 |
| LLaVA-1.6-Mistral-7B, detailed | 165 | 174 | 311 | 353 | yes | 0.279 |
| LLaVA-1.6-Mistral-7B, short | 123 | 127 | 198 | 286 | yes | 0.287 |
| SmolVLM2-2.2B, detailed | 40 | 41 | 83 | 103 | yes | 0.238 |
| SmolVLM2-2.2B, short | 36 | 37 | 57 | 72 | yes | 0.163 |

Count: 8 of 8 covered at w0 = 0.20. The budget was smaller than the number of unknown mentions for only one of the eight systems (n_binding = 1, as declared in FREEZE_E3 before unsealing). For the other seven, coverage holds by construction (CC-369 W2 form). The measured floor ranges from 0.163 to 0.409. For one system (SmolVLM2-2.2B, short) it is below the registered floor 0.20; that system's budget does not bind, so it is still covered.

### E4. H3 on the universe N_u' (A-CERT §6 definitions; O6; descriptive, no verdict word)

N_u' = 2,281 pairs; φ1 = 293, φ2 = 115; f̂0 = φ1²/(4φ2) = 186.6 (all as declared in FREEZE_E3). X = 673, X_hi = 927. D = X − f̂0 = 486.4, 95% interval [388.7, 574.5]; D_hi = 740.4, [630.6, 835.9]. Evaluable (φ2 > 0 and φ1 + φ2 ≥ 50). B = 2,000, seed 20261111 (row stream sha256 64fd62ed…, the same stream as part 1). Printed without a RESPECTED/VIOLATED word, as O6 requires. Beside it: 108 reference-named pairs completed absent. This is the part-1 count, because no top-up pair is named by a reference (addendum §0), so these pairs rest on base labels only.

### E5. Per model, detailed − short (O4: 100·F_c difference with gold (i) recall; P_c and ln M differences beside; point values only, no interval)

| Model | Batch | ΔF_c (reg) | ΔF_c at remainder ends (lo, hi) | ΔP_c | Δ ln M | F, P, R: detailed | F, P, R: short |
|---|---|---|---|---|---|---|---|
| Aya-Vision-8B | 7a | +8.68 | +7.88, +9.00 | −12.10 | +0.815 | 61.01, 78.33, 49.96 | 52.33, 90.42, 36.82 |
| Gemma-3-4B-it (added, PyTorch 2.6.0) | 7c | +16.48 | +15.69, +16.70 | −8.42 | +1.126 | 53.56, 80.35, 40.16 | 37.07, 88.77, 23.43 |
| LLaVA-1.6-Mistral-7B | 7a | +2.66 | +2.53, +2.71 | −6.17 | +0.431 | 40.51, 76.15, 27.59 | 37.85, 82.33, 24.57 |
| SmolVLM2-2.2B | 7a | +2.42 | +2.41, +2.43 | −10.78 | +0.415 | 8.68, 64.80, 4.65 | 6.26, 75.58, 3.27 |

Each row is two points, printed as a difference, not as a slope claim (CC-355 W5). No cross-model comparison, sign count, "consistent with" or "replicates" is drawn from it (O12; CC-386 ruling 3, applied here by analogy). Detailed decodes may stop at the token cap, so a difference must not be described as an effect of the prompt alone (CC-386 ruling 5, by analogy).

### E6. Agreement (reported whatever its value; no gate, CC-355 W5)

- **Cross-session agreement on the 50 `old_repeat` items (O5):** 40 of 41 items with Y/N in both sessions agree (0.976). Not Y/N in both: 9 items (U: 1 in the top-up, 8 in the base session; A: 0; unanswered: 0). Beside it: 2 of the 50 `old_repeat` items are also base part-3 repeats.
- **E6 split (REG-1119a; CC-480; neither row is a gate; no verdict):**
  - (i) all `old_repeat` items, as registered (primary, unchanged): n = 50, 40 of 41 agree (0.976). This is the same block as above, checked equal.
  - (ii) sensitivity row: `old_repeat` items whose image is NOT listed in `overlap_images.txt` (sha256 4f971966): n = 40, 32 of 33 agree (0.970).
  - (iii) `old_repeat` items on listed images: 10. Same-map pairs: 1.
  - Reason, as stored: "the investigator watched R2's screen from time to time on 2026-11-18, PI-1118ai/aj".
  - Same-map definition (CC-480 W6). The stored text equals the code constant SAME_MAP_DEF of `a_e6_split.py` (05b77b39), which implements CC-480 ruling 4. Timing (CC-480 ruling 4): the definition was fixed after the top-up start line OPS-1119v, but before any top-up label existed, and without reading any label. Stored text: "CC-480 J-1, fixed before the run (CC-457 J2 B5(b)): top-up target questions (role target) on a listed image for which a base question on the same image (R2 was shown every base question of the listed images) names another class with the same Open Images map (identical pos and neg MIDs, the same-map grouping of a_cert.human)".
  - Rows on the listed subset alone are not registered and are not printed (CC-480 ruling 5).
- **Top-up controls against Open Images (plan §4; O5):**
  - present controls: 38 of 43 agree (0.884);
  - absent controls: 42 of 48 (0.875);
  - unnamed-absent foils: 30 of 31 (0.968; 30 of 30 among Y/N; 1 U).
  - Absent roles by hint coverage: full coverage 0 of 2 (both answered Y); partial coverage 72 of 77 (0.935; 72 of 76 among Y/N).
  - Whether depictions count as present in the Open Images image-level labels is not verified (plan §4).
- **Top-up part-3 repeats against their top-up part-1 answers:** 44 of 46 agree (0.957); 46 of 46 answered. This top-up figure is a registered part of E6. It is not the base 150-repeat figure, which is still held (§5).

## 3. The two session departures, and what they can and cannot affect

- **D4: the main part was opened before practice** (OPS-1128gq; CC-437 ruling 7). The watcher's line counts 4 main lines at the check; the later line OPS-1128grb says "3 lines then". The record conflicts. By CC-437 ruling 7, N is the count of the watcher's line, so N = 4. The disclosure sentence of CC-437 ruling 7, filled: "In the top-up session the annotator answered 4 questions of the main set before completing the practice round; all answers are used unchanged."
- **The practice sentence was not typed** (OPS-1128grb). The practice file has 72 lines, at least the 69 required (the watcher exited 0). The investigator went on to the main part on his own, so the main address was not sent after a practice-done line.
- **What they can affect, argued from the page design** (addendum §1; plan §2-§3):
  - Practice answers are not data.
  - Roles are mixed within screens. The page shows no role, no caption set and no reference, so the annotator cannot tell a target from a control, a foil or an `old_repeat`.
  - So the at most 4 answers given before practice fall on roles that he could not choose. They are 4 of 1,755 questions (0.23%).
  - Any effect of answering before practice (for example, a misread of the page) is the same across roles in expectation. It cannot single out E6's repeat items or controls.
  - The largest change it could make to any one agreement figure is the move of those few answers.
- **What they cannot affect:**
  - the registered definitions of the rows;
  - the item set (built and pinned before the session: BUILD_TOPUP1 6a041191, assignment ceb87d0b);
  - the blindness of the annotator to which model named a pair;
  - any part-1 verdict (addendum §7).
- **A coincidence that the record cannot resolve.** The surplus of label lines over questions (4, below) equals the number of main lines answered before practice (4). If those 4 questions were answered again after practice, then the later answers count, by the registered last-line rule, and the CC-437 clause "all answers are used unchanged" would not describe what happened. The sentence above is the one CC-437 fixed. Its last clause is settled at the transfer read, from the investigator's own outcome-free statement (CC-566, question Q3). If he did re-answer them, the clause becomes "the last answer of each question was used, as registered".
- **Line count** (record only; no label file was opened). The session-end line records 1,759 lines in the label file, against 1,755 questions in BUILD_TOPUP1. So at least 4 lines repeat a question already answered, or are not answers. The record does not show which questions. By the registered rule the last line of a question is its answer (plan §5; addendum §4). After D4 the annotator was asked not to go back over answered images (runbook D4 text). Whether a repeated line fell before or after that request is not on record. This is disclosed by count only.

## 4. What the arm shows, and what it does not

- **It shows,** on new captions from four models of other families on the same 600 images (single annotator, development):
  - completed precision for each of the eight caption sets (E1);
  - for each model, the detailed-minus-short differences in completed F1, precision and ln M (E5);
  - that the reference-only certificate certified none of the 124 comparisons that involve a new caption set at the registered floor 0.20 (E2), as in part 1 (0 of the 30 within-family pairs of the twelve systems);
  - that the budgets covered all eight sets at 0.20, with one budget binding (E3);
  - the coverage-bound quantities on the enlarged universe (E4);
  - the annotator's cross-session repeat agreement, within-session repeat agreement and agreement with Open Images on the controls of this session (E6).
- **It does not show:**
  - that the certification method works. E2 has no certified pair at w0, and the secondary floors where pairs are certified are floors that the completed gold contradicts for some or all systems (E2 table, last column).
  - any verdict: no row is a hypothesis.
  - anything about agreement between two annotators. No kappa exists.
  - any effect of prompt length that holds across models (O12; truncation).
  - any result on a test set.
- No row changes a registered verdict or label of A-CERT v1.1 or of Paper A.

## 5. Held, and released by this read

- **Released by this read (CC-369 H-2):** the rows E1-E6 and the split rows above, with their labels and disclosures.
- **Still held (CC-369 H-3):** the base part-3 repeat-agreement figure (the 150 base repeats) and the base part-2 rows. They are computed by no code that exists today. The committed `a_cert.py` has the modes selftest, gate, freeze and score only, and its score mode refuses once its result exists. See CC-566 ruling 4 for what their unsealing needs.
- **Never:** kappa and per-annotator rows (the CC-462 lapse); anything to the second rater (H-4).

## 6. Reader's check (CC-566)

- Provenance was checked by sha against the LOG.
- 515 checks of internal consistency, of label strings against their sources, and of agreement with FREEZE_E3 (declared before unsealing) found 0 differences: 511 by the script, and 4 by direct commands (the scope of the within-family pairs; the image sets of O3; and the full top-up copy sha and key sha on the LOG only in the LC7, PIN and END lines, CC-371 W4).
- Taken as stored, because they cannot be recomputed without labels: the bootstrap intervals (E1, E4), the per-pair confirmed flags (E2), x, x_hi and the per-image counts (E3, E1), R and ln M (E5), and the agreement counts (E6).
- Script: `check_e3.py` (sha256 0545b5f7…; output cc95db46…) in the judge's folder.
