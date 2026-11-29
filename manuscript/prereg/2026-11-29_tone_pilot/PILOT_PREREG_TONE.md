# Tone-mark cluster: one merged pilot, registration draft (TONE-FIX + MARK-PROBE + PHASE-VOTE)

**Status: DRAFT, 2026-11-29.** Nothing here is registered, approved, run or committed. Every rule below was written
before any pilot output exists. The KILL-F substitute (section 6.2) was fixed and hashed before any step-0 count was
computed (`work/KILLF_SUBSTITUTE.md`, sha256 72f8ef34..., stamped 2026-11-29T10:49:25Z in `work/notes.txt`); its
D-HALF construction was then corrected for a design defect, with the rule unchanged (`work/KILLF_SUBSTITUTE_v2.md`,
sha256 97fda804...; reason in that file).
The v2 file was written at 2026-11-29T11:02:54Z, after the step-0 counts (about 10:50Z to 10:57Z); it uses image
header sizes only. Ruling CC-542 then set the (d1′) rule and its read population (section 6.2), the batch order of
J4 and J7 and the night plan (section 7), on design grounds and before any GPU output exists. It adds two numbers:
the 0.8 of TONE-FIX (d1) (inherited, not read from step 0) and the 0.6 information-factor cut of 6.2, set after step
0's per-regime mark-error rates were visible but defined on header sizes only; the population it gives was counted
from header sizes and first answers only (gold-free): 3,272 of Q7's 3,796 eligible items and 3,248 of I8's 3,863.
The step-0 numbers in section 1 come from stored, already-spent development outputs. Development data only.
AI opinion throughout; no probability here is calibrated.

Preconditions before any GPU step: (a) the investigator's reopening of D5 for these lines (2026-11-29, per the
coordinator); (b) a judge read of this draft, because CC-186 rejected the earlier fix leg; (c) the investigator's
answers in section 9. The CPU step 0 ran on the coordinator's instruction of 2026-11-29.

## 1. Step 0 (CPU, done on the stored files; numbers in `step0/`)

All three stored L1-a first passes were read with the registered code (`l1a.py` 3922ced2 and `l1b.py` 391f1e88,
loaded by path, nothing re-implemented). Q7 = Qwen2.5-VL-7B, Q3 = Qwen3-VL-8B, I8 = InternVL3-8B.

| Check | Q7 | Q3 | I8 | Use in the lines | Verdict |
|---|---|---|---|---|---|
| S0e dev count | 4,585 QA / 1,520 images kept of the official 5,155 / 1,676; the 570 QA (156 images) left out are the pre-fixed near-duplicate exclusion of L1-a (near-copies of images of the other split) | | | TONE-FIX said "use the full count if different". The full official count would put near-copies of the other split into development data, so the pilot keeps 4,585 (a principled, pre-fixed, disclosed exclusion). | settled |
| S0f stored passes | complete 4,585/4,585, provenance OK (lists, prompt, questions sha), empty 0, hit_max 8; batch 4 | same; hit_max 11; batch 4 | same; hit_max 5; batch 2 | Reuse is allowed where the first pass enters only as `a` (TONE-FIX, MARK-PROBE). PHASE-VOTE compares passes with each other, so it may reuse Q7's pass only if J0 shows batch-4 re-decodes equal to the stored strings (section 4). Qwen2.5-VL-3B is not staged (not needed). | reusable |
| Q14 recount (chance-corrected share c, stratum, image-clustered CI, registered rule) | 15.3% [13.3, 17.4] | 19.1% [16.5, 21.3] | 21.9% [19.6, 24.3] | Reproduces ledger Q14 exactly; the null share is 0.03%. | verified |
| Q14 convention split | 2 pairs differ only in tone placement (hoà / hòa) | 3 | 0 | The registered signature is position-free and NFC-normalised, so these pairs are already counted CORRECT; **none of Q14 is a convention mismatch**. No prediction is in NFD form. Unfixable by any reading: malformed multi-tone gold 4 / 4 / 3 diac items. Outside Q14: đ↔d base errors 11 / 16 / 49. | the coordinator's convention worry does not apply |
| S0b reconciliation with TONE-FIX's taxonomy | 69 of 193 diac items are long answers that hold a same-skeleton window (WORD-OTHER / WORD-SUPER in the strict taxonomy) | 75 of 212 | 101 of 332 | The registered contained view governs. The lock is applied to the whole first answer, so these long answers are reachable only if the re-read reproduces the whole answer's skeleton. | recorded |
| S0c artefacts (PLACE, ORDER, FORM, ADD on unmarked gold, malformed gold) as a share of the diac class | at most 4.1% | at most 4.7% | at most 6.6% | Pivot to a scoring kit if at least 50% on 2 of 3. | no pivot |
| S0g resize at L1-a settings (header sizes; one header is 0 x 0 and its 4 questions are left out) | downscaled 337 / 1,519 images (22.2%), 26.0% of questions; native 51.8%; upscaled (below min_pixels) 26.0% of images | same regimes (same pixel budget; grid factor is a slot) | one 448 x 448 tile for every image (tile count 1), aspect not kept; vertical factor < 1 on 67.6% of images (72.9% of questions), at most 0.5 on 24.0% | TONE-FIX: NEEDS-PI only if δ < 0.1 on every backbone. H1 goes to I8 (larger δ). | not triggered |
| S0a eligibility reach (crop re-read with lock; phase vote) | 99.0% of diac errors eligible | 99.1% | 99.7% | Drop V1 / vote if below 50% on 2 of 3. Eligible share of all questions: 82.8 / 82.7 / 84.3%. | pass |
| S0a′ closed-set reach | literal (gold = one member of C(a)) 77.7%; L1-b per-syllable rule 96.9%; uncapped 96.9% | 76.4 / 97.6 / 97.6% | 67.8 / 98.2 / 98.5% | Drop a closed-set variant if below 50% on 2 of 3. The uncapped reach is that of the constrained decoder V4 and of the probe override. | pass |
| S0d ceiling, full split (EM points; mark-blind EM − EM) | 4.17 | 4.58 | 7.22 | Drop a variant if below 1.0 on 2 of 3. | pass |
| S0d ceiling on downscaled images only (the reach of a crop under the data-processing argument, principle A) | **0.85** | **0.89** | 4.93 | Not a drafted rule. Under A, a crop cannot reach +1.0 on Q7 or Q3 even if it fixed every such error; their gains can come only from principle B (usable information). | warning |
| Descriptive: diac rate among base-right answers by resize regime | down 4.9%, native 7.1%, up 6.4% | down 4.6%, native 7.5%, up 6.3% | down 10.5%, up 12.7% | Not a rule. Mark errors are **not** concentrated on the downscaled images at the image level, on any backbone. Image-level resize is a coarse dose (text size varies inside an image), so this does not kill R, but it is the first observation against it. | warning |
| S0h illegal syllables among the wrong syllables of diac errors | rule-illegal 0 of 193 items; absent from the 2,013-syllable question inventory 42.5% | 0 of 212; 44.8% | 4 of 332 (1.2%); 38.6% | TONE-FIX F8 predicted rule-illegal below 10%: holds. A legality filter or the constraint alone can fix almost nothing; any gain of V4 must come from image evidence. The inventory bound is weak (an unseen syllable is mostly a rare one, not an illegal one). | F8 holds |

**Does any line die at step 0?** No. Every drafted step-0 rule passes for every variant. Two observations lower the
odds and are carried into section 8: under principle A the crop's reachable gain on the two Qwen backbones is below
the +1.0 margin (0.85 and 0.89 points even at a 100% fix rate), and mark errors are not more frequent on downscaled
images. MARK-PROBE is **blocked**, not killed: VinText (its probe training and validation data) is not in the staged
inputs, its terms are unverified, and its use as development data needs one ledger line.

**Expected outcomes, stated before any GPU run (ruling CC-542).** Under principle A, V1 cannot meet the +1.0 margin
on Q7 or Q3 even at a 100% fix rate (reach 0.85 and 0.89 points, S0d), and T-F5 predicts 0.13 to 0.50 there. With
Q3 as the third backbone (the default of Q1), KILL-1 is therefore the expected TONE-FIX outcome unless principle B
adds a gain on a Qwen backbone. With G4 as the third, the outcome also depends on G4's own downscaled-only ceiling,
computed in the final read of 6.1 (S0d's code on G4; a label, not a rule). The margin and the 2-of-3 rule
are not changed (that would be a change made after step 0 was seen). What each outcome means for the D5
measurement paper (descriptive, fixed now; several may hold, none changes an outcome):
(i) KILL-F: Q14 does not respond to resolution at these budgets; D5 reports it as a prior-decided mark error
(explanation P), and no crop line follows.
(ii) KILL-1 with V1 inside its T-F5 range on Q7 and Q3 and meeting the margin on I8: gains occur only where the
processor discarded pixels (A); D5 reports Q14 as partly a pixel-budget effect of single-tile and downscaled inputs.
(iii) KILL-1 with V1 below its T-F5 range on I8 as well: a crop re-read does not recover the marks even where pixels
were lost; D5 reports that.
(iv) V1 at or above +1.0 on a Qwen backbone: principle B carries the gain (T-F5). B's own test needs a text height,
which is descriptive here, so a GO reached this way is labelled "GO, mechanism not identified": it may claim an
end-task gain only, never principle A, and the full registration must carry a height from human boxes before any
mechanism claim.
Under the defaults of Q1 and Q2 (Q3 third, no VinText), MARK-PROBE is not run and a TONE-FIX GO can come only from
principle B on a Qwen backbone (iv). The ViTextVQA train answers of P-FREQ are allowed by ruling CC-542 (Q4); without
them P-FREQ is not computable and a TONE-FIX GO would become NEEDS-PI.

## 2. Data

- ViTextVQA dev, the 4,585 kept QA on 1,520 images (`l1a_lists.json` ac5ed047; the pre-fixed near-duplicate exclusion
  of section 1). This set is spent: L1-a scored all of it and L1-b explored its half E. Using all of it here also
  spends L1-b's half C for this cluster (C was seen by L1-a but never used for selection).
- VinText train (1,200 images) and validation (300 images), for MARK-PROBE only, if and when they are staged under a
  ledger line with their terms read and recorded first. Before any feature extraction, a W25 near-duplicate pass (the
  image-level rule of L1-a's `neardup`) runs between VinText train + validation and the 1,520 ViTextVQA dev images;
  dev images that match VinText train are left out of MP's end-task read and counted. VinText test is not read (no
  image, no label); its overlap with ViTextVQA dev is a question for its owner, L1-P2.
- ViTextVQA train answers (`ViTextVQA_train.json`, sha256 915f569f..., 35,159 QA), if staged under a ledger line, as a
  text prior only (P-FREQ; A(S) if VinText is not cleared), allowed by ruling CC-542 (ledger line L-542d) and staged
  before J0: no train image is read and no train item is scored.
  L1-a checked train against dev by image id and filename only, with no near-duplicate pass; a leak would make
  P-FREQ stronger and so push KILL-2 toward firing (a bias against the method; disclosed).
- **One-look confirmation set, named and not touched:** ViTextVQA test (never fetched by the group; owner in the
  ledger: L1-P1). Its look needs one joint registration carrying U02's measurement and the winning arm, a W25
  near-duplicate pass across all ledger owners, the licence check (HF mirror tagged CC BY-NC 3.0; official terms to be
  read), and the investigator's yes. The English counterpart (TextVQA val) and MTVQA belong to the same later
  registration (TONE-FIX VALIDITY section 2), not to this pilot.

## 3. Models (pins from the staged files; no model card was saved in the inputs)

| Key | Model @ revision | Source of the pin | Gate / licence | Role |
|---|---|---|---|---|
| Q7 | Qwen/Qwen2.5-VL-7B-Instruct @ cc594898137f460bfe9f0759e9844b3ce807cfb5 | L1-a preds header (B-N1 registry 9ff02dc2) | decoded by the group on 2026-10-29, so not blocked by a gate; licence to be read from the card at pin | backbone; also the localiser (same weights) |
| I8 | OpenGVLab/InternVL3-8B-hf @ 259a3b64a14623c0ec91a045cb43f7c5af5fa6af | same | same | backbone (Qwen2 language model) |
| Q3 | Qwen/Qwen3-VL-8B-Instruct @ 0c351dd01ed87e9c1b53cbc748cba10e6187ff3b | same | same | third backbone only if no non-Qwen model is cleared (section 9, Q1) |
| G4 | google/gemma-3-4b-it @ 093f9f388b31de276ce2de164bdc2081324b9767 | l1b_registry.json | **manual gate (Gemma Terms of Use)**: a human click-accept on the account that holds the ViTextVQA gate; four file hashes are masked and still null; GATES G3_gemma is empty | recommended non-Qwen backbone (reads one 896 x 896 view; 24.0% of images taller than 896) |
| A8 | Aya-Vision-8B | none in the inputs | not verified: no saved card, hub id, revision, gate or licence | **not part of this pilot** (ruling CC-542) |
| — | HuggingFaceM4/Idefics3-8B-Llama3 @ fddb4ff79181e55a994674777e06cd5456ce3dc3 | l1b_registry.json | Apache-2.0, ungated | not used: it failed the L1-b floor (EM 15.2%) |
| B-OCR | a Vietnamese scene-text detector and recogniser (VietOCR, PaddleOCR with Vietnamese, or the VinText ABCNet+D spotter) @ `<slot>` | fixed order (ruling CC-542): PaddleOCR with its Vietnamese recogniser, then VietOCR, then the VinText spotter (only if VinText is cleared); the first that installs in the pinned environment, has a licence allowing research use (read at its pin) and reads a synthetic rendered Vietnamese line in its smoke is taken; no ViTextVQA output is read for the choice | licence read at pin | eraser for V1; word boxes for the descriptive height |

- **File hashes (ruling CC-542).** The revisions above are pins, not file hashes. Q7, Q3 and I8's file hashes are in
  the B-N1 registry (9ff02dc2), which is not in the staged inputs: it is staged beside them with its sha256 before J0,
  and C15 refuses to load any snapshot whose files differ from it. G4's four null hashes (both safetensors,
  tokenizer.json, tokenizer.model) are filled from the authenticated tree API at its revision in the same record that
  fills GATES G3_gemma; until then G4 is not fetched and Q3 is the third backbone. B-OCR and the LOC prompt are pinned
  (revision, file hashes and licence; prompt text and sha256) in the run manifest before J0.
- **Decoding, every pass.** L1-a's prompt (sha 24e65010), greedy (do_sample False, num_beams 1), max_new_tokens 48,
  and each snapshot's own generation_config, which stays active: for Qwen2.5-VL it carries repetition_penalty 1.05.
  A re-read that changed any of these would differ from F0 by more than its image.
- **Pixel budgets.** Q7 and Q3: min_pixels 262,144, max_pixels 1,048,576. I8: one 448 x 448 tile (crop_to_patches
  false), as at L1-a. G4: one 896 x 896 view, as at L1-b. Changed only by the arms that are defined as changing them
  (H1, D-HALF).
- **Software.** venv-lb as pinned (torch 2.5.1+cu121, transformers 4.57.6, accelerate 1.15.0); the run refuses if
  the packages differ. The Qwen resize formula used in S0g is transformers' smart_resize as I know it; it is checked
  against the pinned processor source before any GPU step.
- **Floor.** A backbone takes part in a decision only if its first-pass EM on the 4,585 is at least 20% (L1-b's
  non-Qwen floor). The stored EMs are 62.2% (Q7), 67.0% (Q3) and 57.9% (I8).

## 4. Shared steps and arms

**One scoring rule for all three lines.** EM is the registered L1-a contained view (`l1a.classify`, class
"correct"): NFC, tone placement position-free, đ↔d a base-letter error. The skeleton K is l1a's skeleton (all marks
removed, đ kept as a base letter), so **no arm may change d into đ or back**; the 11 / 16 / 49 đ↔d errors are out of
reach and are reported as such. A convention-merged EM row is not needed: the registered rule already merges the two
tone placements (section 1). Eligibility: `a` has at least one syllable with a non-empty L1-b variant set.

**ΔEM always on the full 4,585**, never on eligible questions only. The MARK-PROBE and PHASE-VOTE drafts measured
+1.0 on eligible questions; on the full split that is about +0.83, so this draft is stricter for them.

| Arm | What it is | Backbones | First pass used |
|---|---|---|---|
| F0 | the stored L1-a first pass (`a`) | Q7, I8, Q3; G4 decoded in J1 | stored (F0′ for D-HALF where J0's check fails, 6.2) |
| LOC | Qwen2.5-VL-7B grounding prompt `<text, sha>`, question only, one box per question, greedy | shared | — |
| V1 | crop re-read with SPAN-LOCK: the crop of LOC's box (padding 25% of height above and below, 10% of width left and right, clipped), upscaled by the patch-relative rule below, re-read with `P_b`; final = the unique span of the re-read whose skeleton equals K(a), else `a` | Q7, I8, third backbone | F0 |
| U1 | V1's re-read without the lock (comparator) | same | — |
| V4 | constrained re-read: the same crop, decoding confined by a token mask to L(a) = the product of the per-syllable legal sets (own form + L1-b variants, no 256 cap) | Q7 | F0 |
| PV | phase vote: four phases (0,0), (7,0), (0,7), (7,7) in resized pixels by pad-and-crop in original pixels (size and resize unchanged); plurality, ties to (0,0); V-lock keeps the vote only if its skeleton equals that of (0,0). Controls G28 = (28,28) and R00 = a repeat of (0,0) | Q7 | (0,0) = F0 if J0's determinism check passes, else a fresh batch-1 pass |
| MP | MARK-PROBE: a linear probe on Q7's frozen merger tokens trained on VinText train, tau at 95% precision of changes on VinText validation; override per syllable of LOC's box (proportional split) only if posterior ≥ tau and the skeleton is unchanged | Q7 | F0; the vision-tower features of the 1,520 images (they do not depend on the question) |
| H1 | eraser: I8 with tiling on (crop_to_patches true, up to 12 tiles plus a thumbnail), on eligible items whose vertical factor is below 1; reported unlocked and through SPAN-LOCK | I8 | — |
| P-FREQ | eraser (CPU): each eligible `a` replaced by the member of its legal set most frequent in ViTextVQA train gold answers (whole answer first, then per syllable; ties keep `a`) | all | needs ViTextVQA train answers staged (not in the inputs) |
| B-OCR | eraser: the recogniser on the same crop, through SPAN-LOCK | all | — |
| D-HALF | dose arm for KILL-F (section 6.2): the image resized to half of F0's processor target per side (Qwen: smart_resize target / 2; I8: 224 x 224), then the same processor, so every item carries exactly half of F0's samples per side; all 4,585 in L1-a's slice order at F0's batch, read on 6.2's population | Q7, I8 | — |

- **Crop scale (the patch-relative rule of PHASE-VOTE's V2, adopted for V1 and V4).** The upscale factor is the
  smallest s in [1, 4] that brings the box height, after the backbone's own processor resize of the crop, to at least
  56 resized pixels (4 patches of 14, i.e. an x-height of about 2 patches). TONE-FIX's frozen rule
  s = min(4, max(1, 64/h)) is in original pixels and ignores the processor; for Q7 and Q3 the crop is small, so their
  min_pixels already upscales it and the two rules mostly coincide. Under A′ any upscale of native pixels adds no
  information; the rule only sets the token geometry (principle B).
- **Batch (every job; J0's smoke runs each job at this batch).** J1 (G4) at batch 8, the L1-b registry's
  batch_size; J2 LOC and J3 B-OCR at batch 1; crop passes (J5), H1 (J6), V4 (J8) and MP readings (J9) at batch 1
  (crop sizes differ, so batching would mix shapes). D-HALF (J4) runs at F0's batch (4 for Q7, 2 for I8) over **all
  4,585 items in L1-a's slice order**, so that every item has F0's batch neighbours, and is read on 6.2's population;
  decoding the eligible items alone would change the neighbours, and the group's smoke test of 2026-11-28 found that
  batch composition changes token ids. The smaller image still changes padded lengths inside a batch; that residual
  is disclosed, and its direction is known: extra decoding noise mostly turns right marks wrong at half resolution,
  so it raises RR_m, away from a kill (against the kill, never for it). PV in batch-4 mode (J7) likewise decodes all 4,585 in L1-a's slice
  order (all phases then have F0's shapes, item by item), and R00 repeats 250 of L1-a's batch-4 slices drawn with
  seed 20261129 (1,000 items). If J0's Q7 check fails, every PV pass, (0,0) included, runs at batch 1 on the eligible
  items (J7′).
- **Height for descriptive dose rows** (section 6.2): the line height of B-OCR's word box whose skeleton equals K(a);
  items without such a box are counted and left out of those rows.

## 5. Predictions fixed before any run (one table from the three FOUNDATIONS files)

"Testable now" means the pilot can contradict it with the data it produces. Predictions that need a text height are
read with B-OCR's estimated height and are descriptive only (section 6.2): measurement error flattens them toward the
null, so they may count for a GO (conservative) but never trigger a kill.

| # | Line | Prediction | Contradicting result | Status in this pilot |
|---|---|---|---|---|
| T-F1 | TONE-FIX | P(marks wrong given base right) decreases with resized box height, logistic in log h′, midpoint ≈ β × 14–31 px | flat or increasing | **direction tested by D-HALF** (height-free: halving the samples per side must raise it; KILL-F, 6.2); shape and midpoint descriptive (height) |
| T-F2 | TONE-FIX | marks need about twice the height base letters need (ratio of midpoints 1.3–3.5) | ratio ≤ 1.1 | descriptive (height). **Not tested by D-HALF** (ruling CC-542): two doses cannot give a midpoint ratio, and under T-F1's logistic model RR_m ≤ RR_b can itself hold: in ruling CC-542's simulation without a size-free base part it held in 21 of 24 cells with the mark midpoint 2.0–3.5 × the base midpoint and in 1 of 12 at 1.3; RR_m and RR_b are printed as a descriptive row |
| T-F3 | TONE-FIX | V1's fixes concentrate at h′ < 28 px; fix rate at h′ ≥ 84 px ≤ 0.5 × the rate at < 28 px | the ratio above 0.8 (old d2) | descriptive (height) |
| T-F4 | TONE-FIX | principle A: fixes occur where the vertical factor is below 1 and are near 0 at factor ≥ 1; principle B: fixes at factor ≥ 1 only above the ideal threshold | fix rate at factor ≥ 1 at least 0.8 × the rate below 1 on I8 (A contradicted; B may still hold) | label on I8 (exact factor, no height), no kill; descriptive on Q7 (39 diac errors on downscaled images) |
| T-F5 | TONE-FIX | ΔEM(V1) under A ≈ ceiling on downscaled images × π × φ (π 0.3–0.7, φ 0.5–0.8): **Q7 0.13–0.48, Q3 0.13–0.50, I8 0.74–2.76** (from the step-0 counts) | Q7 or Q3 ≥ +1.0 says B, not A, carries the gain | tested; labels the foundation, no kill |
| T-F6 | TONE-FIX | stacked marks (modifier + tone) wrong more often than single marks at equal height | the reverse | descriptive |
| T-F7 | TONE-FIX | V4 within 0.3 EM of the crop closed-set choice on 1–2 syllable answers; breaks more right answers than V1 | V4 breaks fewer than V1 | tested on Q7 (against V1; V2 is not run) |
| T-F8 | TONE-FIX | fewer than 10% of diac errors contain an illegal syllable | ≥ 10% | **already read: 0 / 0 / 1.2% — holds** |
| M-1 | MARK-PROBE | on VinText validation, a_probe − a_LM ≥ +5 in at least one height band with ≥ 300 instances, below +2 in u ≥ 4 (inverted U) | a_probe − a_LM < +2 in every band with ≥ 300 instances (K1) | tested if VinText is cleared (VinText heights are human boxes, so valid) |
| M-2 | MARK-PROBE | a_probe beats the skeleton prior by ≥ 10 points; control-task selectivity ≥ 10 | either below | tested if VinText is cleared |
| M-3 | MARK-PROBE | diac errors per eligible syllable in the top A(S) tercile ≥ 1.3 × the bottom tercile (predicted ≈ 2) | R_A < 1.3 (K2) | tested (CPU on F0) once a text prior for A(S) is staged (VinText train or ViTextVQA train transcriptions) |
| M-4 | MARK-PROBE | the R_A concentration is larger for small text than for large | not larger | descriptive (height) |
| P-1 | PHASE-VOTE | diac-flip rate over the four phases at u < 1 ≥ 3 × the rate at u ≥ 2 (frozen claim) | below 1.5 × in the middle band (old K2) | descriptive as a kill; kept as a GO condition (6.4) |
| P-2 | PHASE-VOTE | flips between (0,0) and the 28-px shift ≤ 0.5 × flips between (0,0) and the 7-px shift | F28 ≥ 0.8 × F7 (K1) | **tested on all eligible questions away from the border** (height-free) |
| P-3 | PHASE-VOTE | the repeat floor R00 is below 0.5% of questions | above 0.5% (K4) | tested |
| new | merged | under D-HALF, mark-only errors among base-right items rise by more than a quarter (RR_m > 1.25, the inverse of TONE-FIX (d1)'s 0.8) | RR_m ≤ 1.25 on 2 of 2 evaluable backbones | **KILL-F** (6.2) |

## 6. One GO / KILL rule set (fixed now)

Notation: Δ_b(X) = EM(X) − EM(F0) on backbone b, in points on the full 4,585. Broken_b(X) = (F0-right items that X
makes wrong) / (F0-right items). Statistics: image-clustered paired percentile bootstrap, B = 10,000,
`numpy.random.default_rng(20261128)`, one index matrix for every arm and backbone. **Margin on b:** Δ_b ≥ +1.0, CI
lower bound > 0, Broken_b ≤ 0.5%.

### 6.1 Order of reads

1. J0 gates (section 7): fail-closed.
2. **R-d1′** right after D-HALF, on CPU, before any re-read job (section 6.2).
3. All other reads once, after the last job, by one decision script; its output is written once.

### 6.2 KILL-F, foundations (binds even if an arm meets its margin)

ViTextVQA has no OCR boxes, so text height is not in the data. TONE-FIX (d1)–(d3), PHASE-VOTE K2 and the interaction
part of MARK-PROBE K2 needed a height that would come from a model and cannot be validated on this set. Error in a
binning variable flattens the dose curve toward "no size effect", so each of those rules would fire falsely more
often than its reading says. They are replaced or demoted (text of `work/KILLF_SUBSTITUTE.md`, fixed before step 0, with its D-HALF construction as corrected in `work/KILLF_SUBSTITUTE_v2.md` after step 0 and its (d1′) rule and read population as set by ruling CC-542; where they differ, this section binds):

- **(d1′), D-HALF, the gold-free and height-free substitute (rule as set by ruling CC-542).** The dose is half of
  F0's processor target per side (v2; halving before the processor, as first drafted, would give no dose to 11.3% of
  Q7's and 29.4% of I8's questions). **Read population:** the eligible items whose information factor is at most 0.6
  on both sides, the factor per side being min(native, half target) / min(native, target) from the header sizes only
  (exactly 0.5 wherever F0 did not upscale; above 0.5 where F0 upscaled a small image, which dilutes the dose); its
  count is reported. On Q7 and I8, over that population: b = base-letter error rate; m = mark-only error rate over
  the items base-right in both conditions; RR_b = b_half / b_full, RR_m = m_half / m_full. A backbone is evaluable
  only if b rises (paired image-clustered CI lower bound of b_half − b_full > 0). **(d1′) fires on b if
  RR_m ≤ 1.25** (point estimate), that is m_full ≥ 0.8 × m_half: TONE-FIX (d1)'s own form and threshold, with the
  half-resolution decode in place of small text. **KILL-F if (d1′) fires on 2 of 2 evaluable backbones**; with
  fewer than 2 evaluable (a cap or out-of-memory stop of J4 included), NEEDS-PI, never GO. The comparison
  RR_m ≤ RR_b of the earlier draft is a descriptive row only: under T-F1's logistic model it can hold without any
  fault of the account (ruling CC-542's simulation, no size-free base part: 21 of 24 cells at a midpoint ratio of
  2.0–3.5, 1 of 12 at 1.3), so it could kill the account it tests. Population counted from header sizes and first
  answers only: Q7 3,272 of 3,796 eligible, I8 3,248 of 3,863. The pair is same-machine: if J0's determinism check fails on a backbone,
  R-d1′ on that backbone uses a fresh full-resolution pass F0′ (same batch, slice order and machine) in place of
  the stored F0.
  Effect: KILL-F stops V1, V4, PV and H1 (both sampling accounts, TONE-FIX's A/B and PHASE-VOTE's aliasing, assume
  marks are the resolution-limited layer); **MP continues**, because a KILL-F result is what the prior-override
  account predicts.
- **(d2), (d3), P-1, M-4: descriptive only**, with B-OCR's height. T-F4 on I8 uses the exact resize factor instead of a
  height. It is a **label, not a kill**: it says whether principle A or B carries a gain, comparing V1's fix rate
  among diac errors on I8 items with vertical factor < 1 against those with factor ≥ 1 (1,240 questions; "native"
  alone holds 9).

### 6.3 Per-line outcomes (each line decides on its own arms; one decision script computes all)

| Line | KILL | GO | Otherwise |
|---|---|---|---|
| TONE-FIX (V1, V4) | KILL-F; or **KILL-1**: V1 meets the margin on fewer than 2 of the 3 decision backbones (Q7, I8, third) that pass the floor; or **KILL-2 (eraser)**: V1 meets it but max(Δ(H1), Δ(H1-lock)) ≥ 0.8 × Δ_I8(V1) on H1's items, or Δ_b(P-FREQ) ≥ 0.8 × Δ_b(V1) on 2 of the backbones where V1 met it | V1 meets the margin on ≥ 2 of 3, no eraser fires, KILL-F does not fire, and both erasers were computable (if P-FREQ cannot be computed because ViTextVQA train answers are not staged, GO becomes NEEDS-PI). V4 enters the full study only if it meets the margin on Q7 | **PIVOT-OCR (NEEDS-PI):** V1 meets it, no eraser fires, but on ≥ 2 of 3 backbones the CI of Δ(V1) − Δ(B-OCR) includes 0 or lies below 0 |
| PHASE-VOTE (PV) | KILL-F; or K1: F28 ≥ 0.8 × F7 on eligible questions away from the border; or K3: Δ_Q7(V-lock) < +0.3 or Broken > 0.5%; or K4: the R00 floor > 0.5% (the night counts as spent) | DF4(u < 1) ≥ 3 × DF4(u ≥ 2) with B-OCR's height (conservative under dilution); F28 ≤ 0.5 × F7 with the ratio's CI upper bound below 0.8; V-lock meets the margin on Q7. No generic-ensemble eraser is run: a vote over {P00, G28, R00} equals P00 by construction when decoding is deterministic, so it could not show one; F28 ≤ 0.5 × F7 is the only phase-specificity condition, and a PV GO says so | HOLD to the investigator |
| MARK-PROBE (MP) | K1 (M-1 contradicted); K2: R_A < 1.3 overall; K3: Δ_Q7(MP) < +0.3 or Broken > 0.5% | M-1 holds with CI lower bound > 0, M-2 holds, R_A ≥ 1.3, MP meets the margin on Q7 | HOLD; NOT RUN while VinText is blocked |

- **NOT_ASSESSABLE (ruling CC-542).** A backbone whose arm is NOT_ASSESSABLE (cap stop or out-of-memory stop) counts
  neither as meeting nor as missing a margin. KILL-1 fires only if the backbones that meet the
  margin plus those NOT_ASSESSABLE are fewer than 2; GO needs at least 2 assessable backbones that meet it; anything
  else is NEEDS-PI. An eraser that is NOT_ASSESSABLE makes GO NEEDS-PI, as P-FREQ does.
- PV and MP run on Q7 only, so their GO is one-backbone and **indicative**: a GO opens their full registration with
  I8 and the non-Qwen backbone; it is never a paper claim.
- **Cross-line reading (descriptive, fixed now).** If V1, PV and MP all fail their margins and KILL-F fires, Q14 is
  reported in D5 as a mark error that the image does not resolve at these budgets and that the language prior decides
  (explanation P). If KILL-F does not fire and V1 fails on Q7 but passes on I8, the result supports A (gains only where
  pixels were lost). Several labels may hold; none changes an outcome.

## 7. Jobs, GPU-hours and caps (ONE 24 GB GPU, machine M_TONE named in the run manifest)

**Stated speeds.** Measured: the L1-a first passes took 0.512 s (Q7, batch 4), 0.460 s (Q3, batch 4) and 1.006 s
(I8, batch 2) per item, load included (from the preds headers' start and finish times). Batch-1 rates are not
measured; the card G5 figures are used as assumptions: 1.1 s per full-image generation or localisation, 0.6 s per crop
re-read, 1.0 s per constrained re-read, 2.5 s per tiled InternVL image (up to 13 tiles). J0 measures them before
anything else runs. Item counts: eligible Q7 3,796, Q3 3,792, I8 3,863; I8 eligible with vertical factor < 1 about
2,820 (72.9% of questions).

| Job | Night | Items x s | GPU-h | Cap (h) |
|---|---|---|---|---|
| J0 smoke, speed, determinism: a full-size smoke of every job type on its longest input at its registered batch (the largest image, 3468 x 4624, through H1's 13 tiles at batch 1 and through Q7 at max_pixels; the longest question with the largest crop), then 50 items per job type for speed, then the first 600 items in dev order re-decoded in L1-a's slices against the stored F0, on Q7 (batch 4) and on I8 (batch 2) | 1 | 600 x 0.512 + 600 x 1.006 + smokes | 0.67 | 1.0 |
| J1 non-Qwen first pass (G4 at batch 8; 0 if Q3 is the third backbone) | 1 | 4,585 x 1.1 | 1.40 | 2.1 |
| J2 LOC | 1 | 4,585 x 1.1 | 1.40 | 2.1 |
| J3 B-OCR: word boxes on the 1,520 images, then the crops | 1 | | 0.12 | 0.3 |
| J4 D-HALF Q7 + I8, all 4,585 in L1-a's slice order → **R-d1′** (CPU) | 1 | 4,585 x 0.512 + 4,585 x 1.006 | 1.93 | 2.9 |
| J4′ F0′, a fresh full-resolution pass in the same slices, only on a backbone whose J0 check failed | 1 | Q7 4,585 x 0.512; I8 4,585 x 1.006 | 0.65 / 1.28 | 1.0 / 1.9 |
| J5 V1 (one output serves V1 and U1) on three backbones | 1 | 11,451 x 0.6 | 1.91 | 2.9 |
| J6 H1 on I8 | 1 | 2,820 x 2.5 | 1.96 | 2.9 |
| model loads | 1 | | 0.30 | |
| **Night 1 (decision-critical for TONE-FIX)** | | | **9.69** (8.29 if Q3 is the third backbone; up to 11.62 with both J4′) | **12.0** |
| J7 PV, batch-4 mode: P70, P07, P77, G28 on all 4,585 in L1-a's slice order + R00 on 250 seeded slices (1,000 items, seed 20261129) | 2 | 4 x 4,585 x 0.512 + 1,000 x 0.512 | 2.75 | 4.1 |
| J8 V4 on Q7 | 2 | 3,796 x 1.0 | 1.05 | 1.6 |
| J9 MP: VinText vision features (1,500 x 0.2 s), the model's own reading of about 8,400 validation boxes (x 0.5 s), ViTextVQA vision features (1,520 x 0.2 s) | 2 | | 1.40 | 2.1 |
| J7′ PV, batch-1 mode, only if J0's Q7 check fails (replaces J7): P00, P70, P07, P77, G28 on eligible + R00 on 1,000 | 2 | 5 x 3,796 x 1.1 + 1,000 x 1.1 | 6.11 | 9.2 |
| model loads | 2 | | 0.20 | |
| **Night 2** | | | **5.40** (8.76 with J7′ in place of J7) | **12.0** |

- **Two nights.** Night 1 holds every arm that a KILL or GO of TONE-FIX needs (J0 to J6); night 2 holds PHASE-VOTE
  (J7, or J7′ if J0's Q7 check fails), V4 and MARK-PROBE (if VinText is cleared). J7 moved to night 2 by ruling
  CC-542: decoding PV over all 4,585 in slice order puts night 1 at 12.44 h with J7, above its 12.0 cap.
- **Order inside night 1:** J0, J1, J2, J3, J4 (and J4′ where needed), R-d1′, J5, J6. If KILL-F fires, J5 to J8 are
  not run; J9 still runs. If R-d1′ is NOT_ASSESSABLE, J5 and J6 still run.
- **Fail-closed.** Any smoke failure (out of memory included) stops that job type before its first output; it is
  never retried at another batch inside the night (G2's lesson). LOC must parse a box for at least 80% of J0's 50
  items, or the run stops before J2. PV reuses the stored F0 (batch-4 mode, J7) only if **0 of J0's 600** re-decoded Q7 items differ from it
  (then the 95% upper bound of the floor is 3/600 = 0.5%, K4's threshold); any difference selects J7′ (batch-1 mode)
  for night 2. For D-HALF the same check runs on Q7 and on I8: any difference on a backbone adds J4′ for it (6.2).
  Neither stops the night.
- **Caps and faults.** Each job stops at its cap (1.5 x plan) with a CAP_STOP record and the next job starts; a capped
  job's arm is NOT_ASSESSABLE (6.3). An out-of-memory error after a passed smoke is handled the same way (OOM_STOP
  record; no retry at any other batch; its partial output is not read). A stop of J4 makes R-d1′ NOT_ASSESSABLE
  (6.2). The night stops at 12.0 GPU-h. **Drop order if J0 projects night 1 above 12.0 h:** J6 is cut to a seeded
  half of its items (seed 20261129, recorded before any output is read), then J5's third backbone moves to night 2.
  No output other than job logs and counts is read between nights.
- **Machine (ruling CC-542).** M_TONE is one 24 GB GPU named in the run manifest before J0, by the investigator's
  newest decision: a rented card of the group's rental spec, or the investigator's PC after O31's G3. It never shares
  a GPU with O31's G2 or G3. The stated speeds come from an RTX 3090; J0 re-measures them on M_TONE, and the stored F0
  is reused only where J0's determinism checks pass on M_TONE.

## 8. What the pilot does NOT decide

- No test-set claim; no look at ViTextVQA test, MTVQA, TextVQA or VinText test.
- No English comparison (the PI's rule for papers): it comes only with the confirmation registration.
- Not the language-model family question if no non-Qwen backbone is cleared (then the scope label "Qwen-family LMs"
  of L1-a applies).
- Not V2 (crop re-rank) or V3 (mark LoRA): out of this night; the mechanism label "S" (scorer) of TONE-FIX cannot be
  read without V2.
- PV and MP on I8 and the non-Qwen backbone; seeds and stability; novelty (needs the full search before any
  registration); the venue.

## 9. Questions for the investigator (each with my recommendation and the default)

- **Q1, the non-Qwen backbone.** Rec: accept the Gemma Terms for google/gemma-3-4b-it on your own account (one
  click; already pinned in the L1-b registry), so G4 is the third decision backbone. Default if no click before the
  night: Q3 (stored, free), scope "Qwen-family LMs", the family question undecided.
- **Q2, VinText for MARK-PROBE.** Rec: yes to one ledger line for VinText train/validation as development data, after
  its terms are read. Default: MARK-PROBE is not run.
- **Q3, the machine.** Rec: a rented 24 GB GPU if your newest decision allows rentals (the coordinator's brief of
  2026-11-29 says the pilot runs on one); otherwise your PC after O31's G3, never before it. Default: your PC after G3.
- **What the defaults leave reachable.** With the defaults of Q1 and Q2 (Q3 third, no VinText): TONE-FIX can reach GO
  only through principle B on a Qwen backbone (section 1, expected outcomes (iv)); PHASE-VOTE can reach an indicative
  GO; MARK-PROBE is not run.
- **Q4, ViTextVQA train answers for P-FREQ and A(S).** Ruled by CC-542 (R3, ledger line L-542d): the train JSON
  (already on the group's disk, sha 915f569f) is staged before J0 as a text prior only; no train image is read and no
  train item is scored. MARK-PROBE's A(S) uses VinText train text if VinText is cleared.

## 10. Code to write, each with one synthetic self-test (no model, no real data)

| # | Computation | Self-test |
|---|---|---|
| C01 | EM, Δ, broken, fixed, changed, and the clustered paired bootstrap (reusing `l1a.classify` and its bootstrap form) | a synthetic table with a known Δ; a constant difference gives a zero-width interval; all questions of an image resample together |
| C02 | eligibility and the legal sets (reusing `l1b.variants` / `candidates`) | digits ineligible; a stop-final syllable gets only sắc / nặng; đ never changed |
| C03 | SPAN-LOCK on l1a tokens and l1a's skeleton | unique, non-unique and missing spans; 2,000 random draws keep K(final) = K(a); a d→đ change is refused |
| C04 | LOC prompt, parser, coordinate mapping to original pixels | absolute coordinates in the resized frame, 0–1000 normalised, malformed, two boxes; mapping on synthetic sizes |
| C05 | crop geometry and the patch-relative scale | boxes at the image edges, a degenerate box, 1 ≤ s ≤ 4, the post-processor height ≥ 56 px or s = 4 |
| C06 | re-read runner (V1, U1, V4, H1, D-HALF) with fixed batch per arm and append-only resume | a mock model; resume after a kill leaves no duplicate ids; refuses a batch other than the registered one |
| C07 | token mask over L(a) (V4) | a toy byte-level vocabulary splitting the 3-byte UTF-8 of ạ; the mask allows exactly the strings of a two-syllable L(a) and ends only on complete members |
| C08 | phase shift by pad-and-crop | a synthetic image with a one-pixel dot moves by 7 ± 1 resized pixels; resized size unchanged; realised shift logged |
| C09 | DF4, AF4, F7, F28, F0, border exclusion, plurality vote and V-lock | toy answer quadruples with known flags; ties go to P00; a winner with another skeleton is refused |
| C10 | D-HALF reduce and the (d1′) read | a synthetic table where RR_m ≤ 1.25 fires (1.25 exactly included) and RR_m > 1.25 does not; b not rising gives NOT EVALUABLE; items with information factor above 0.6 are left out |
| C11 | MP: box-to-merger-cell mapping, pooling, probe with image-grouped CV, control task, tau, override | planted values; separable features reach ≥ 99%; shuffled labels reach chance ± 3; the permutation keeps each skeleton's label multiset |
| C12 | P-FREQ | synthetic train answers with known counts; whole answer first, then per syllable; a tie keeps `a` |
| C13 | B-OCR wrapper and the K(a)-matched word-box height | a mock recogniser output goes through the lock; height from the matched box only |
| C14 | the decision script of section 6 | a truth table: each KILL alone, KILL-F with 0 / 1 / 2 evaluable backbones, (d1′) at RR_m = 1.25 exactly (fires), a floor failure, NOT_ASSESSABLE backbones and erasers (6.3), the third backbone missing, PIVOT-OCR |
| C15 | run manifest | refuses while any `<slot>` is unfilled (machine M_TONE, B-OCR, LOC prompt; G4's hashes if G4 runs); verifies every snapshot file against the B-N1 or L1-b registry hashes before load; records model, processor and library versions, the GPU, prompt and code sha256 values |
| C16 | J0: the determinism comparator (Q7 and I8, 600 each, byte-equal answers), the speed projection and the drop order | mock stored and re-decoded lists with 0 and 1 differences; a projection above 12.0 h cuts J6 to the seeded half first |
| C17 | D-HALF inputs (half target; smart_resize checked against the pinned processor source; I8 at 224 x 224) and 6.2's information-factor population | synthetic sizes: downscaled and native images give 0.5, an upscaled small image more than 0.5; the half target equals smart_resize(H, W) / 2 rounded; a source mismatch refuses |
| C18 | slice-order batching for J4, J4′ and J7, and the R00 slice draw | the batches equal L1-a's slices id for id; 250 slices drawn with seed 20261129 reproduce |
| C19 | MARK-PROBE reads: A(S) from a text prior, the tercile ratio R_A, M-1's band read a_probe − a_LM with the 300-instance band rule, M-2 | planted priors with a known R_A; a band below 300 instances is not read |
| C20 | labels T-F4, T-F5 and T-F7, G4's downscaled-only ceiling after J1, the descriptive dose rows | toy tables with known fix rates per factor class; no label changes an outcome of C14 |

The step-0 tools are already written and self-tested: `tools/s0f_passes.py`, `tools/q14_recount.py`,
`tools/s0g_resize.py`, `tools/s0a_coverage.py`, `tools/s0h_illegal.py` (shared loader `tools/lib_tone.py`).
