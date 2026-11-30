# Paper A: design of a registered known-null validity test of count removal (A-CONF)

Design note v3 for the judges, written from the `date -u` reading 2026-11-19T01:35:37Z (08:35 Vietnam time, 2026-11-19), with the registration draft `A_CONFIRM_PREREG_DRAFT_2026-11-19_v3.md` (same folder). It replaces v2 (`A_CONFIRM_DESIGN_2026-11-19_v2.md`, sha256 `a2fea9a4996d668c6c10c03cf419654e79a1bcc927faf0af4be97f6ed44de0f2`, kept unchanged) with the v3 changes only: J3 N2 (§7), E2 (§8 item 9), and one figure correction found while checking J2 N8 (§8 item 3: the lower bound of the pilot plus block R at 6,788 VND per hour is 0.16, not 0.14, million VND). v2 replaced v1 (sha256 `19fa29f51804145115a6cfa022600cd06e1116b9c8409f65aae32ace911919f0`) after ruling CC-463 round 1. Not committed. Nothing has run. Opinions are marked as such; numbers come from the files named.

## 1. Short answer

- **What is tested.** Whether the matched prefix (Section 3.3's primary control) removes a precision gain caused only by shortening, on Objects365 images that, by our records, no earlier study of ours had downloaded, while the order-free alternative does not, and while a planted object-choice gain is still detected. Two model families; LLaVA-1.5-7B is required, Qwen2.5-VL-7B enters through its own rehearsal.
- **How.** For each image, two independent sampled captions of the same model. One is shortened (truncation T1 or T2, chosen by a development pilot on the K2 captions before the commit). Object choice does not differ between the two arms; E[mcp] is zero only if the sentence-aligned stopping point is unrelated to the correctness order, and any residual boundary bias is part of what H1 tests. The raw score is biased by construction.
- **Data.** Objects365 v2 train archives patch 2 and patch 3. By the download records the group has not downloaded them; B used patch 0 and 1 only. Gold is the Objects365 boxes mapped to COCO-80 by a name table fixed before any decode.
- **Size and cost.** A carve of 8,000 images for the rehearsal; the test set is every kept image after the carve (about 60,000 at planning). About 148 GPU-h, about 1.01 to 1.49 million VND at the logged rates of 6,788 to 10,058 VND per hour; at most about 218 GPU-h, about 2.19 million VND, under the caps.
- **Chance (my opinion).** LLaVA passes the pilot rule and the rehearsal: about 0.7 to 0.85. It then passes the test: about 0.95. The benchmark then reads anchor 4 as met: the judges put it at 0.45 to 0.7. Expected gain: about +2.0 × 0.3 to 0.55, i.e. +0.6 to +1.1 points. No file states C5 3 → 4 as secured.

## 2. What is already known

- **K2** (two LLaVA-1.5-7B seeds, CHAIR-500, n = 495): matched prefix −0.14 [−1.92, 1.70]. Calibrated, but on the harness that failed N9's fidelity check, and with no count difference between the arms.
- **E1** (15 published pairs, post hoc): raw +3.41 against +0.62 matched prefix and +2.76 random subset, on average. Under the paper's assumptions this suggests that order-preserving controls remove most of the gain. It cannot show that what they remove is only count, because the true object-choice effect of each method is unknown. Its four shortening pairs had matched-prefix values −1.23, −1.23, +1.08, −0.20 (truth unknown).
- **N9** (registered leaderboard): not testable, fidelity check failed twice.
- **A-1** (registered meta-analysis of released outputs): not run, N = 3 eligible pairs.
- **K3** (planted positive control on the 8 E1 baselines): the replace-one variant gave +8.7 to +12.5. The registered drop-one variant was underpowered (2 of 8 below +3.0 at n ≈ 500).

So no registered test so far has checked the control against a known answer under a real count shift. That is the gap this test fills.

## 3. Candidate designs

| id | design | verdict | reason |
|---|---|---|---|
| D1 | Repeat E1 on new images with released outputs of other authors | rejected | Released outputs exist for one image set only. A-1 found N = 3 eligible pairs. |
| D2 | Re-run the N9 checkpoint leaderboard on new images | rejected | Needs the original-format harness that failed K-F twice. The truth for each method is unknown, so it tests methods, not the control. A HF-native pinned set of trained checkpoints does not exist in the group. |
| D3 | K2 again on new images (two seeds, no shortening) | kept as a secondary (S-cal) | Calibration only: with no count difference, raw is unbiased too, so it cannot show count removal. |
| D4 | Shortening null with the two orientations averaged | rejected as primary | On every image where both shortenings leave the same matched count, its two terms cancel exactly. Part of the statistic is then zero by construction, which a reader would rightly discount. Each orientation alone is not automatic, because the two captions are different draws. The reverse orientation is a secondary (S-rev). |
| **D5** | **Shortening null, one orientation, with an order-free alternative and a planted gain (chosen)** | **chosen** | Object choice is the same in both arms, and the raw score is biased by a real count shift. The design compares the control with the alternative the paper itself lists (random subset; also sentence tie-average and the corpus-level frontier residual as secondaries). The planted gain shows the control is not blind. |
| D6 | Planted gains only | rejected alone | Trivial by construction. Kept as condition H3 inside D5. |
| D7 | Real method pairs decoded here (for example a decoding-time method against its base) | not added | Truth unknown, so no PASS rule tests the control. It would add an application row but no confirmatory content, at about the same GPU cost again. |

**Why D5 meets the anchor (my reading).** Anchor 4 asks for "compared with suitable baselines or alternatives; its parts are tested at least in part". H1 carries the confirmatory weight: count removal against a known answer. The other conditions add less than their number suggests. H3 is positive by construction and only rules out a blind control. H2 largely restates salience ordering: when S1 names fewer classes than C2, the random-subset and matched-prefix terms of S1 are equal in `pair_arrays`, so the gap is the comparator's own prefix advantage (draft §8). H2 still documents, under the same null, that the order-free alternative the paper lists fails where the matched prefix is tested. S-sent and S-trf report the sentence-boundary handling and the corpus-level alternative, without a rule. **Remaining risk:** the benchmark may read a constructed null as weaker than a test on real methods. The design states this limit in §14 of the draft and in the paper sentence, which names the null.

## 4. Data

### 4.1 Candidate sources

| source | status in the group (records named) | verdict |
|---|---|---|
| COCO 2014 (train, restval, val, test) | Karpathy test and val decoded and cached (`karpathy_test_5000`, `kv5000`). Train plus restval (112,322) embedded as C-EN memory (`scripts/c_en/cen_memory.py`: SigLIP2 vectors, pHash, SSCD). B-4 owns restval. CHAIR-500, COCO-2500, COCO-295, val2017 are all used. | rejected: no annotated COCO image is unused |
| COCO 2017 test / unlabeled | no instance gold | rejected |
| Open Images V7 val | `oiv7_val_41164` cached (W25-K1) | rejected |
| Open Images V7 test, XM3600, NoCaps | Paper C gates and C-EN; XM3600-600 is Paper A's held set; Open Images labels are the held study's instrument | rejected (custody and held material) |
| ADE20K | A-T1 decoded 2,000 train images and hashed train and val. Val is A-T1's reserved tier 3. ADE-150 covers only part of COCO-80. | rejected |
| Flickr30K, Visual Genome | group test sets; VG overlaps COCO, and B-4 used VG relations | rejected |
| V3Det | exhaustiveness and overlap unverified (LOG OPS-1102b-o365-alt) | rejected |
| Objects365 v2 val | B's sealed one-look set | rejected |
| Objects365 v2 train, patches 0 and 1 | B-PA1 frame (69,519 images; slices decoded on B's host) | rejected |
| **Objects365 v2 train, patches 2 and 3** | not downloaded by the group's records (PI-1102g; PI-1109i fetched patch 0/1 members only); 0 real records in any group text file (draft §1.3) | **chosen** |

### 4.2 Why Objects365 fits the instrument

- Boxes are exhaustive over 365 categories. A matcher pass maps 111 categories to 77 COCO classes, and a name table of 16 entries gives all 80. A mention outside the gold is then most likely a true error, as with COCO instances.
- The images are everyday Flickr-type scenes, like COCO, so the object vocabulary of detailed captions is similar.
- The source and licence were already checked for B (PI-1102g, OPS-1102b-p4-done), and the same public bucket serves patches 2 and 3.

### 4.3 What it costs in comparability

- The gold has no references, so it is Paper A's instance gold, not E1's CHAIR gold. The development standard error comes from CHAIR gold. This is why the design carries a 1.25 allowance and why the rehearsal sits on the same pool.
- Qwen2.5-VL may have seen Objects365 in pretraining (its grounding data is not fully documented). For a within-model null this does not bias the estimand; it is disclosed.

## 5. Sizes, the rehearsal bar and cost

The rehearsal rule (P(PASS) ≥ 0.98 over bootstrap replicates of test size drawn from the carve) plugs the carve's point estimate in as the truth. An equivalence claim with a ±1.0 margin therefore needs the carve estimate itself to be close to zero. Planning numbers: normal approximation, carve noise σ/√R, test noise σ/√n.

| carve R / test n | images | chance LLaVA is admitted at b = 0 (σ 20.5 / 23.0 / 28.7) | at b = 0.30 | GPU-h (both models) |
|---|---|---|---|---|
| 2,000 / 16,000 | 18,000 | 0.62 / 0.48 / 0.20 | 0.52 / 0.41 / 0.18 | about 44 |
| 8,000 / 24,000 (v1) | 32,000 | 0.97 / 0.92 / 0.67 | 0.82 / 0.72 / 0.49 | about 73 |
| 10,000 / 40,000 | 50,000 | 1.00 / 0.99 / 0.90 | 0.94 / 0.88 / 0.72 | about 110 |
| **8,000 / every kept image after the carve (about 60,000)** | **about 68,000** | **1.00 / 0.99 / 0.92** | **0.96 / 0.91 / 0.79** | **about 148** |

**Chosen (CC-463, route (a) of J1 B4, coordinator decision (b)): the test set is every kept image after the carve.** It follows the full-datasets rule (PI 10-26) and the PI's carve rule that every remainder is assigned; the excluded images are the reserve, named and barred from any second test. Money is not a constraint (PI 11-10), and extra hosts are allowed (PI-1119b). The carve stays 8,000. The development pilot does not change any size.

**Why not a lower temperature, to shrink σ.** The only development σ is K2's, at temperature 1.0. A lower temperature would probably lower σ, but by an unknown amount, and the power line would then rest on nothing measured.

**Why not more seeds per image.** J pairs of draws per image cost the same as J times the images and add no new images. More images is the better use of the same GPU.

## 6. Models

- **LLaVA-1.5-7B** (llava-hf port, the A-N2 pin). The E1 baselines and K2 are this family, so it is the backbone whose σ is known. The HF-native port through the A-N2 loader replaces the N9 harness. Fidelity to a published score is not needed: the test compares the model with itself.
- **Qwen2.5-VL-7B-Instruct** (the A-N2 pin, Apache-2.0). It is another family and was already decoded in A-N2 with the same loader and venv. It answers r1's objection "one backbone". InternVL3-8B and Idefics3-8B were not chosen: their registered batch size is 2, so they would be slower, with no gain in family coverage.
- The author did not open A-E3 and does not know its models. Whatever they are, no A-E3 file, output, number or code is used (draft binding 5).

## 7. Rule choices

- **Margin ±1.0:** E1's registered SESOI, fixed long before any A-CONF data. It is not a claim that the control is unbiased below 1.0: a bias of 0.9 plus a true effect of 0.2 would cross the +1.0 SESOI, and the margin is also set by feasibility (at K2's own ±0.5 admissibility the rehearsal would admit LLaVA with chance near 0 at these sizes). The paper sentence does not imply the control is unbiased at K2's ±0.5 standard. A relative margin (for example "removes 75% of the raw gain") was rejected: it is weaker, and the raw gain differs by model.
- **Conditions in conjunction:** each of the four must pass for the claim to pass. An intersection-union test needs no correction for that. The two backbones are not pooled: a pass for one is reported as a pass for that one.
- **Three-way H1 label** (PASS / FAIL / UNRESOLVED): this follows the paper's existing convention for directional rules (Section 3.6).
- **M1 and INCONCLUSIVE:** M1 needs the 95% lower bound of raw above +1.0, so the raw difference itself fails the equivalence rule the matched prefix must pass; otherwise "no control at all" could not be told apart from the control. If M1 fails, there is no artefact larger than the margin to remove, a "pass" of H1 would mean nothing, and the verdict is INCONCLUSIVE, unless H1 FAILS (|mcp| ≥ 1.0): a matched-prefix difference outside the margin without an artefact is evidence against the control, so that cell is FAIL (CC-463 J3 N2; it is the only (M1, H1) cell whose verdict differs from v2).

## 8. Risks (my opinion on size)

1. **A real bias of the matched prefix under sentence truncation** (high impact, moderate chance). S1's prefix always ends at a sentence boundary. C2's first k classes can end inside a sentence. If the first object of a sentence is more often correct than the later ones, the matched prefix can carry a bias of a few tenths of a point. At b = 0.5 the rehearsal admits LLaVA with chance about 0.6 to 0.8 at the planned size. The pilot stops the study before registration if the dev 95% CI of mcp excludes 0. S-sent (the sentence tie-average) shows whether the paper's second order-preserving control handles it. The rule is not changed to suit it.
2. **No artefact from the truncation** (a dropped last sentence may be a summary that names no new class). The pilot measures the M ratio and raw on dev and picks T1 or T2, or stops.
3. **σ larger than planned** on Objects365 or Qwen (moderate). The rehearsal stops the study before the test. Cost: the pilot and block R only, about 0.16 to 0.23 million VND.
4. **Qwen degeneration at temperature 1.0** (long or off-topic captions): slower decoding (the cap handles it) and a smaller M1; the carve condition needs raw of about +1.7, so Qwen's entry is marginal near +2. Qwen is not required for the look.
5. **Gold-map errors** (low for the null): the same gold applies to both arms, so the null is unaffected. The planted gain uses the gold, but its effect is large.
6. **Near-copies of group images inside the pool:** removed by block 0 on the rehearsal host for the Annex C caches of non-test-role owners. Test-role owners and owners without such a cache are listed as not checked; this cannot bias a within-model null, and it is why no sentence states non-use absolutely.
7. **Download source:** the bucket is the one used under PI-1102g, not verified as the official host. Integrity rests on size, gzip and the sha256 logged on arrival. A new yes from the investigator is needed (data-licence item).
8. **Benchmark reading:** a constructed null may be read as short of "tested against baselines". The paper sentence says plainly what was and was not tested, and names the null.
9. **Time:** about 7 to 8 days from now to LLaVA's result and its transfer, and 9 to 10 days to Qwen's row, if every gate is GO. LLaVA's verdict is final when its own test block ends and is not held for Qwen (benchmark pre-read edit E2; draft §7.4). The long block is Qwen's test decode on one host (about 86 h); a host loss there delays only Qwen's row and needs a machine-loss addendum.

## 9. What the investigator decides (each with my recommendation)

- Download of patches 2 and 3: **yes**; and whether he ever downloaded any Objects365 file himself (recommended answer: no).
- Budget of about 1.01 to 1.49 million VND (about 148 GPU-h; cap about 2.19 million, about 218 GPU-h), with a top-up before block T: **yes**.
- The test look after the rehearsal decision: **yes if LLaVA entered**.
