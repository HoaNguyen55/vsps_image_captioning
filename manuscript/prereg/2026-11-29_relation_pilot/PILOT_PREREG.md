# RELATION: one-night pilot, final registration text (development data only)

Status: final text for the coordinator, written 2026-11-29. Nothing is registered, committed or run. It replaces `PILOT_PREREG_DRAFT.md` of the m-verify_v2 package (read-only input). It keeps that draft's question, claim, thresholds, seeds and kill rules; every change is in section 11 with its reason. Estimates are AI opinion and uncalibrated. The code is in `code/`.

## 1. Question
On existing human spatial labels (VSR) on development images, how well does whole-image yes/no probing by three open verifiers decide spatial relations, in Vietnamese and in English? Does region evidence leave room for a fused verifier (GATE) to decide more statements at the same accuracy? Region evidence here means a fixed geometry rule on the captioner's own boxes, with human boxes as the ceiling.

## 2. Data (development role only)
- **Statements.** Every VSR random-split statement (train, dev and test files) whose image is in Karpathy train, after these removals:
  - **Dropped:** every UIT-ViIC id (the train pool, val 924 and test 231; the draft dropped only the train pool).
  - **Kept and counted:** the M0 dev-touched ids.
  - **Parsing:** the caption is parsed by the scouting's oracle pattern "The X is/are R the Y". Statements with an unparsed caption, an argument outside COCO-80, or the same class twice are counted and dropped.
  - **Expected size:** about 7,393 statements on 4,185 images before the drop. `relation.prep` prints the exact counts before any GPU job.
- **Vietnamese arm.**
  - **Predicates:** the frozen predicate lexicon of `g1/DATA.md` §7 (the code's `PRED_VI`): bên trái, bên phải, trên, dưới, bên cạnh, phía trước, phía sau, trong. "Bên ngoài" is added, because the contradiction graph needs it.
  - **Entities:** the first plain term per class of `coco80_vi.json` (sha 926e0857).
  - **Dropped:** false statements whose Vietnamese predicate is many-to-one (trên for on and above; bên cạnh for the proximity family). Unmapped relations are counted and not scored.
  - **Claim families:** left, right and below. "Above" keeps its true statements only, so it is a retention row.
- **Gold.** VSR's true/false labels. For R_gold and the noise model, the COCO train2014 instance boxes (`annotations_trainval2014.zip`).
- **Files.**
  - **Public, fetched by the g1 scouting:** VSR `random_{train,dev,test}.jsonl` (sha 8b725a86…, 90de24b8…, 8ade82a0…), `dataset_coco.zip` (4cfd7013…) and `annotations_trainval2014.zip` (031296bb…).
  - **Staged by the coordinator:** `drop_ids.txt` (slot), `m0_dev_touched_ids.txt` (91db7e2f), the train2014 images and `images.sha256` (slot).
  - Full hashes and the staging table are in `code/RUN_NOTE.md` section 0. `prep` refuses any missing image or any image whose hash differs.
- **Ledger.** Granted by ruling CC-545 as ledger line L-545a (its text is in CC-545, ruling R2), with the W25 clause kept and run before `night_t0`. The VSR statements used here (from VSR's train, dev and test files) become development data of this line; no later number on these images is reported as a held-out VSR result.
- **Fallback pool: barred.** The Karpathy-test fallback (`relation.prep --pool test`) is not run in any form while ruling CC-545 R1 holds (no use of Objective 3.1's tier-2 images before its tier-2 read). If L-545a's W25 pass cannot be completed, this pilot does not run.
- **Never used.** Restval, Karpathy val, GQA left/right, OpenViIC test, and box-derived labels as gold.

## 3. Models (exact pins; saved cards in `model_cards/`, fetched 2026-11-29 at the pinned revisions)

| verifier | pin | licence (card) | gated | environment |
|---|---|---|---|---|
| V1 Qwen/Qwen2.5-VL-7B-Instruct (captioner, probe, grounding) | cc594898137f460bfe9f0759e9844b3ce807cfb5; 14 file hashes (B-N1 registry) | apache-2.0 | no | venv A, transformers 4.51.3 |
| V2 OpenGVLab/InternVL3-8B-hf (probe) | 259a3b64a14623c0ec91a045cb43f7c5af5fa6af; 16 file hashes | "other: qwen". The project is MIT; the Qwen2.5 component is under the Qwen License, which is not an open-source licence | no | venv B, transformers 4.57.6 (needs ≥ 4.52) |
| V3 5CD-AI/Vintern-1B-v3_5 (probe) | b98f263eab246eb5269ade64edbdca8a887dc44d; 4 file hashes, the remote code included | MIT | no | venv A; `trust_remote_code` runs the pinned remote code |

- **Terms.** None of the three needs terms accepted on the hub. The Qwen License of InternVL3's language component is the investigator's to note: it is not an open-source licence.
- **Training data.** No card says whether VSR is in the verifiers' training data. That stays not verified, and it is handled by the VSR-split rows.
- **Probe score.**
  - s = p(yes) / (p(yes) + p(no)) at the answer position, over the first tokens of the yes and no word sets.
  - Vietnamese sets: the group's (Có, có, " Có", " có" / Không, …).
  - English sets: new (Yes, yes, " Yes", " yes" / No, …). The group's prefix check applies to both: the sets are non-empty and disjoint, and every id decodes to a prefix of the word.
- **Model specifics.**
  - Qwen: one forward pass, softmax at the last position; pixel budget 256 to 1,024 visual tokens, as `coco_probe.py`.
  - InternVL3: one forward pass through `decode_hf_vlm.py`'s path, processor defaults, **batch 1**. G2 ran out of memory at batch 8 on 24 GB.
  - Vintern: `rescap` VinternAdapter's first-step read through `chat()`, max 4 tiles, and m0's GEN_CFG (one new token, greedy, repetition_penalty 1.05).
  - All in bf16, sdpa, batch 1.
- **Question templates** (frozen now):
  - English: "In the image, is the {s} {relation} the {o}? Answer only 'yes' or 'no'."
  - Vietnamese: "Trong ảnh, {s} có ở {predicate} {o} không? Chỉ trả lời 'có' hoặc 'không'."
- **Grounding** (Qwen):
  - Prompt: "Locate every {class} in this image and output the bbox coordinates in JSON format."
  - Decoding: greedy, 256 new tokens.
  - Coordinates are read as absolute pixels of the resized input (Qwen2.5-VL report) and scaled to the original image.
  - Smoke guard: on the first 20 calls, if reading the same output as 0 to 1,000 relative coordinates gives a median IoU against the single gold instance higher by more than 0.2, the job does not start and the coordinator rules.

## 4. Exact quantities (per verifier × language × family × VSR split, as coded in `code/relation/stats.py`)
1. **W0** = s of the claim question.
2. **W1** = logit s(claim) − logit s(contradiction), with the frozen graph left↔right, above/on↔below, in front of↔behind, in↔outside. For a relation with no contradiction, W1 = logit W0, an order-equivalent form of the draft's "W1 = W0".
3. **R_own.**
   - Applies the scouting's C1 rule to Qwen's own boxes: centre offset in units of the pair's mean box size, margin 0.25.
   - ABSTAIN when a class has no box, more than one box, unparseable output or a box outside the image, and in every case where no rule exists.
   - There is no REJECTED branch for "on", and no rule for proximity.
4. **R_gold.** The same rule on the COCO boxes, as exists / for-all over the instance sets, as the scouting's oracle.
5. **Risk–coverage curves.**
   - **Threshold grid:** 41 points: the probability scale for W0 and the fusion scores; 41 label-free quantiles of the selection half for W1. That gives 861 pairs t_R ≤ t_S. SUPPORTED iff x ≥ t_S; REJECTED iff x < t_R.
   - **DR@85:** on each image half (2-fold by image, seed 20261128), take the pair with the largest decisive rate among pairs with accuracy ≥ 0.85 and ≥ 30 decided. Ties go to the higher accuracy, then the first pair. Read that pair on the other half and average the two readings. A selection half with no qualifying pair reads 0. The realised accuracy is printed beside every DR@85.
   - **DR@80:** a sensitivity row.
   - **Claim families, pooled:** left, right, above and below in English; left, right and below in Vietnamese.
6. **Complementarity.** At W1's DR@85 operating point, take the read-half statements that W1 leaves undecided or gets wrong. Report the share that R_own decides correctly and R_own's accuracy among its decisions there, and the same for R_gold.
7. **Fusion headroom (CPU).**
   - **Model:** a logistic model with ridge 1.0 on standardised features, out-of-fold over 5 image folds (seed 20261128 + 1).
   - **Features:** W0, logit W0, W1, W1 − logit W0, and R_own's features: has-geometry, signed and absolute offset in the claimed direction, horizontal and vertical overlap, the overlap share of each box, and the box counts (capped at 3). The family is one-hot coded.
   - **Headroom:** H = DR@85(fusion) − DR@85(W1).
   - **Geometry-only model:** the same model on R_own's features and the one-hot code; H_geo = DR@85(fusion) − DR@85(geometry-only).
   - **Ceiling of box evidence:** the same fusion on R_gold's features.
8. **Probe-only rows.** W0 and W1 AUROC and forced-choice accuracy on every VSR family in both languages. This is the group's first measurement of whole-image spatial probing.
9. **Foundations checks (CPU).**
   - **Noise prediction first:** `stats noise` runs right after the grounding job, before any probe exists, and writes `noise_prediction.json` with its sha256. `stats analyse` refuses without it.
   - **Noise model:** σ̂ is the robust SD (1.4826 × MAD) of the own-box centre error, in gold-box units, on boxes with IoU ≥ 0.5. g_eff is the share of single own boxes with IoU < 0.5. q is the share of gross outcomes caught as ABSTAIN. All three use classes with exactly one gold instance.
   - **Predicted R_own accuracy:** (1 − g_eff)² · ACC_gold + [1 − (1 − g_eff)²] · 0.5 per family, pooled over the four families by R_own's label-free decision counts.
   - **Known bias:** IoU < 0.5 also counts the tail of large jitter as gross, about +0.012 at σ = 0.1. The test checks the estimator against that expected value.
   - **Offset terciles:** over the claim statements R_gold decides, by gold |offset|. Error rates in the bottom and top terciles for W1 as a forced choice (true iff W1 > 0), for R_gold, and for R_own among its own decisions. The top/bottom ratio carries an image bootstrap interval. It is UNDEFINED with fewer than 50 scored statements in a bin, or a bottom error of 0.
   - **Contamination row:** W1's forced-choice accuracy by VSR split (train, dev, test).
10. **NOISE-CAL (CPU).**
    - The fusion of item 7 with the geometry feature set replaced by logit P_geo and has-geometry, where P_geo = (1 − g)² · [a · Φ(Δ̂/(√2σ̂)) + (1 − a) · (1 − Φ(Δ̂/(√2σ̂)))] + [1 − (1 − g)²] · 0.5.
    - σ̂, g and the plateau a (R_gold's accuracy in the top tercile) are estimated within each training fold.
    - It also reports the predicted against the observed R_own accuracy in each tercile.

## 5. Comparison and the GO / KILL rule (numbers fixed before the run; coded in `code/relation/decide.py`)
- **Stronger verifier:** the higher W1 AUROC on the claim families, with both languages pooled. It is fixed before H is read.
- **Intervals:** a paired, image-clustered bootstrap with 10,000 resamples, seed 20261128. The same resamples serve every method of one language, and the thresholds are re-selected in each resample.
- **GO** (GATE is worth drafting as a full study) **iff all of these hold:**
  - **G1:** H ≥ +5 DR points with lower bound > 0, in both languages, for the stronger verifier.
  - **G2:** DR@85(W1) < 0.85 in both languages.
  - **G3:** among the statements W1 leaves undecided or wrong, R_own decides at least 20 % correctly, with accuracy ≥ 0.80 among its decisions there, in both languages.
  - **G4:** another verifier that ran has H ≥ +5 points (point estimate) in both languages.
  - **G5:** H_geo ≥ +3 points with lower bound > 0, in both languages.
  - **G6:** the fusion's realised accuracy is at most 1.0 point below W1's, in both languages.
- **KILL iff any of these holds:**
  - G1, G2, G5 or G6 fails;
  - **pivot:** an H point estimate below +3 points for the stronger verifier in either language;
  - **no usable reading:** every DR@85 of W1 and of the fusion is 0 ("no verifier reaches 85 %");
  - **contradiction**, even if GO holds:
    - **(d1)** W1's tercile ratio ≤ 0.4 for the stronger verifier in either language;
    - **(d2)** |observed − predicted pooled R_own accuracy| > 0.05;
    - **(d3)** R_gold's tercile ratio > 0.8 in either language.
- **INCONCLUSIVE.** Without a KILL, a failed G3 or G4, or an UNDEFINED ratio, gives INCONCLUSIVE. The full study is not drafted without the lead's ruling.
- **NOT RUN.** InternVL3 rows are NOT RUN if its job did not finish; G4 is then read on the verifiers that ran, and the outcome cannot be GO: without a KILL it is INCONCLUSIVE, because the stronger verifier would then be chosen without the verifier that the predictions of section 6 expect to be the strongest (ruling CC-545 B01). A second night for InternVL3 alone needs the lead's ruling.
- **NOISE-CAL.** A stated claim read in the same pilot, not a GO route. It holds iff the 95 % paired interval of DR@85(P_geo fusion) − DR@85(feature fusion) lies within ±3 points and every tercile prediction is within 3 points.
- **Design note, no decision.** R_own's accuracy more than 5 points below R_gold's, at a decisive rate within 10 points, means the detector limits the result.
- **Power** (the draft's estimate). About 1,959 English and 1,672 Vietnamese claim statements before removals. The half-width of a paired DR difference is about ±1.4 to ±2.3 points before clustering.

## 6. Predictions made before any run (FOUNDATIONS.md (c); uncalibrated) and the contradicting results

| quantity | prediction | contradicting result (a KILL) |
|---|---|---|
| R_own accuracy among decided | 3 to 7 points below R_gold: left 0.78–0.81, right 0.81–0.84, above 0.74–0.76, below 0.69–0.71 | (d2): observed pooled R_own accuracy more than 5 points from the noise-model prediction made with the pilot's own g_eff |
| R_own decisive rate | R_gold's minus 5 to 10 points | – |
| σ̂, g_eff of own boxes | σ̂ ≤ 0.15 box units; g_eff ≤ 0.10 | – |
| R_gold error, top ÷ bottom tercile | ≤ 0.5 | (d3): > 0.8, so there is no measurable predicate |
| W1 forced-choice error, top ÷ bottom tercile | ≥ 0.7 | (d1): ≤ 0.4, so there is no complementarity |
| H = DR@85(fusion) − DR@85(W1) | Qwen2.5-VL-7B +5 to +15 (central +8); the strongest verifier 0 to +8 | the pivot: below +3 |
| H_geo | 0 to +10 | G5 |
| W1 accuracy, VSR train-split minus test-split statements | > 0 if contamination matters | reported only |

## 7. Seeds and determinism
- Greedy decoding, scores read from logits, deterministic rules.
- Image halves (seed 20261128), folds (20261129), bootstrap (20261128; terciles 20261135).
- The only fit is the CPU logistic fusion, out of fold.

## 8. GPU-hour arithmetic, caps and the cut order (one 24 GB card)
Counts are upper bounds; `prep` prints the exact numbers. Probes: at most 7,393 × 2 languages × (claim + contradiction) = 29,572 per verifier. Grounding: at most 5,394 (image, class) calls.

| job (in this order) | speed and its source | planned h | cap h |
|---|---|---|---|
| prep, noise prediction | CPU | 0 | – |
| Qwen2.5-VL grounding | 1.1 s per call: card G4's figure, **no group measurement**, assumed | 1.65 | 2.5 (1.5 ×) |
| Qwen2.5-VL probes | 0.47 s: the InternVL3 planning value used as a proxy, **no group measurement**, assumed | 3.86 | 5.8 (1.5 ×) |
| Vintern-1B probes | 0.07 s: group record, 0.05 s measured on a 4090 × 1.4 (COMPUTE_PLAN_O31_v3) | 0.58 | 1.0 (1.3 ×, rounded up) |
| InternVL3-8B probes, last | **0.72 s**: group record, G2 on the registered 3090 at batch 1 took about 35 h for about 176k probes (commit e273592, ERRATUM_O31_G2). That COCO images get the same 13 tiles as the KTVIC images of G2 is my inference from the tiling rule, an assumption that the smoke replaces | 5.91 | min(8.0, night time left) |
| smokes (four jobs) | estimate | 0.3 | – |
| **total** | | **12.3** | |

- **The night does not hold every cap** (17.3 h), so the cut order is fixed now. Each job starts only if its smoke passed and its smoke-measured projection is within its cap. InternVL3 runs last, with the night's remaining time as its cap (night = 12 h from `night_t0`).
- **On a 3090 at the planned speeds**, about 5.6 h remain when InternVL3 would start, against a projection of 5.9 h: InternVL3 is then likely NOT RUN, and G4 is read on Vintern.
- **On a 4090** (×1.4, an assumption) the four jobs take about 8.9 h and fit.
- **GPU (ruling CC-545).** One rented RTX 4090 24 GB, named before any smoke. Every job of this pilot runs on that one card; its `nvidia-smi` name and memory are written to the run folder before the first job. A 3090 is not used for this pilot: on it InternVL3 is expected to be NOT RUN, which by section 5 rules out GO. If no 4090 can be rented, the run waits for one; it is not moved to a 3090. The group's requirement "one 24 GB GPU" is unchanged.
- **No partial reading.** A job's partial output is never read for a decision.
- **The full-size smoke before each job.** It runs on the longest input: the largest image with the longest question (probes) or class name (grounding). It runs at batch 1, with grounding forced to the full 256 new tokens. It records peak memory and finiteness, and then the speed over 20 items.
- **A probe job also stops** on a non-finite score, or if the median yes+no mass of its first 20 probes is below 0.5.

## 9. Code and its checks
- **Package.** `code/relation/`: `prep`, `gpu` (one runner each for the grounding and probe jobs), `vintern`, `geo`, `stats` (the scorer) and `decide`.
- **Tests.** 40 offline tests on synthetic fakes. They include every self-test the draft named: the six toy statements, the 3.584 margin, the five planted box outputs, the rule cases, DR@85 on half-perfect and on pure-noise scores, the planted-label fusion and fold disjointness, identical-input bootstrap [0, 0], every decision branch, noise-model recovery, and the tercile ratio cases.
- **Mutants.** 48 own mutants, all killed (`code/mutants.json`).
- **Host paths.** The tests also drive `gpu.main` for grounding and for the Qwen and InternVL3 probes through stub torch and transformers libraries. They check one model load per job, `smoke.json`, the box-convention guard, the environment refusal and NOT RUN when the projection exceeds the cap. That last check found and fixed a bug: a cap of 0 was taken as the default cap.
- **Not covered.** Vintern's vendored loader (`relation/vintern.py`) is not driven by the tests: it needs torchvision and the model's remote code. It is checked only by the host smoke.
- **Class sets.** `prep` refuses unless the 80 COCO category names equal the classes of `coco80_vi.json`.
- **Run note.** `code/RUN_NOTE.md`: exact host commands, two pinned requirement files, and the token read from stdin.

## 10. Owed before the run
1. The ledger line, from a judge through the coordinator.
2. The coordinator's staging of the drop list, the images and their sha list.
3. The group's judge read of this text and `code/`.
4. The host self-test.
5. A native speaker's check of the Vietnamese templates and predicate renderings: a slot that cannot change the text after the first output.

## 11. Changes from the draft, before any data, and why
1. **Every UIT-ViIC id is dropped.** The draft dropped the train pool only. Val 924 is K2 development, whose sharing needs a PI and judge line; test 231 is O31's tier 1.
2. **InternVL3's speed is the group's measured 0.72 s** (G2), not the 0.47 s planning value. The Qwen probe and grounding speeds are marked as assumptions with 1.5 × caps; the over-full night and the cut order are stated; a 4090 is recommended.
3. **InternVL3 runs at batch 1**, in its own venv with transformers 4.57.6.
4. **The English yes/no token sets are new** and frozen, with the group's prefix check.
5. **W1 without a contradiction is logit W0**, so W1 is on one scale; the order is the same as the draft's W0.
6. **The box-convention guard** is added to the grounding smoke.
7. **The noise prediction runs right after grounding and before any probe.** The draft fixed it only before the fusion's DR@85 was read; this is stricter.
8. **The fusion's model is fixed:** logistic, ridge 1.0, standardised features, the listed features. The text-only margin stays out, as in the draft.

## 12. What the pilot does not decide
- Caption propositions (Visual Genome matching, in the full study).
- Interactions.
- Depth and contact families beyond probe-only rows.
- Whether GATE's two-sided bounds hold on a held-out set, and any restval or test number.
- Any effect on fine-tuning supervision.
- Whether Vietnamese probes are worse because of translation or because of the model.
