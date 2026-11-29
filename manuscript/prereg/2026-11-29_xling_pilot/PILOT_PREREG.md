# XLING-AGREE: one-night pilot, round-2 registration text (development data only)

Status: round-2 text for the coordinator, written 2026-11-29, for one judge's read as a diff against the frozen round-1 package (`p_xrel` SHA256SUMS 9831cad9). Nothing is registered, committed or run. It implements ruling CC-545 (R1, R3, X1-X9, W1-W3, L-545c); every change from round 1 is listed in section 11 with its ruling item. Values the ruling leaves open are listed in `OPEN.txt`; the code refuses until each is filled. All estimates are AI opinion and uncalibrated. The code is `code/`.

## 1. Question
For Qwen2.5-VL-7B-Instruct, are the model's Vietnamese object hallucinations repeated less often in its own English caption of the same image than its real objects are? And are they repeated less often in English than in a second Vietnamese caption written from a paraphrased prompt, once the two arms' different coverage of real objects is adjusted for (section 4, c_H*(vp))?

## 2. Data (development role only; no test set is opened)

| role | set | gold | ledger status |
|---|---|---|---|
| decision set | The first 3,000 ids of a seeded shuffle (seed 20261128) of the COCO Karpathy split "train" minus every UIT-ViIC image id; the W25 pass then runs on the 3,000 drawn images and a hit leaves without replacement. The VSPS-J M0 dev-touched ids are kept and counted. `draw` and `prepare` print every count. | COCO-2014 instance classes (`instances_train2014`) | ledger line L-545c (below), effective only when this package passes its judge read |

**Not used in any role (CC-545 R1, W1, L-545b).** COCO Karpathy test 5,000 and UIT-ViIC test 231, while R1 holds. Also not read in any role, apart from the W25 descriptors of L-545a's clause: Karpathy val, restval, UIT-ViIC (all splits), and any dataset, store, record or model output of Objective 3.1 or Paper C. The stored Vietnamese captions of round 1 are not read; all three captions are decoded fresh. The code reads `dataset_coco.json` only to take the "train" split, and `draw` refuses a draw that touches a Karpathy test, val or restval id, a UIT-ViIC id, or an image outside train2014.

**Ledger line (CC-545 X9; the ruling's text, copied as given).**

> L-545c (IRREVERSIBLE, CONFIDENCE 87, effective only when XLING's round-2 package passes its judge read) | XLING-AGREE (m-found line; package p_xrel round 2; ruling CC-545) | DEVELOPMENT pool, no test role: the first 3,000 ids of a seeded shuffle (seed 20261128) of the COCO Karpathy split "train" (dataset_coco.zip 4cfd7013) minus every UIT-ViIC image id, drawn first; the W25 pass of L-545a's clause then runs on the 3,000 drawn images, and a hit leaves the pool without replacement (the removed count is printed); the M0 dev-touched ids (91db7e2f) kept and counted. Zero-shot decodes of Qwen2.5-VL-7B-Instruct (cc594898) with the vi, en and vp prompts; gold: COCO train2014 instance classes. Not read in any role, apart from the W25 descriptors: Karpathy test, Karpathy val, restval, UIT-ViIC (all splits), and any dataset, store, record or model output of Objective 3.1 or Paper C. A second role beside Paper C's D-EN; nothing it writes enters Paper C or Objective 3.1.

> L-545b (IRREVERSIBLE, CONFIDENCE 90) | XLING-AGREE | COCO Karpathy test 5,000 and UIT-ViIC test 231: NOT GRANTED in any role until R1 no longer holds; a later request may then ask the Karpathy test as this line's development confirmation, under its own ledger line.

The round-1 ledger request is withdrawn and is not entered (W1).

**The W25 order.** The code follows L-545c: draw 3,000 first, W25 on the drawn images, hits removed without replacement, so the work order can be shorter than 3,000. X1's wording ("after the W25 pass ... run for these images; the work order is the first 3,000 ids") is read the same way; `OPEN.txt` item R-1 asks the judge to confirm this reading.

**Files the run needs.**

| file | source | who stages it | sha256 |
|---|---|---|---|
| `dataset_coco.zip` | public (Karpathy splits) | coordinator, from the g1 scouting download | `4cfd7013…0244817`, checked by `draw` |
| `uitviic_all_ids.txt`, every UIT-ViIC image id (train pool with UT-2,402, val 924, test 231), one per line | group store (the list staged for L-545a) | coordinator | slot: its sha256 is written in `draw.json` |
| `m0_dev_touched_ids.txt` | group store, M0 folder | coordinator | `91db7e2f…`, checked by `draw` and `prepare` |
| `w25.json`, the record of the W25 pass on `drawn.txt` | the committed W25 rule (CC-153, scripts/w25), run by the coordinator on descriptors only | coordinator | slot: `prepare` refuses unless it names the sha256 of this `drawn.txt`, says `"complete": true` and lists only drawn ids |
| COCO train2014 images of the kept ids | group store, or public train2014 | coordinator | slot: `images.sha256`, one line per image; `prepare` refuses any missing or differing image |
| `annotations_trainval2014.zip` (only `instances_train2014.json` is read) | public (images.cocodataset.org) | coordinator | `031296bb…3bf009` |
| `gpu.txt`, one `nvidia-smi` line (name, memory) of the one card | the rented host | operator, before the smoke | slot: the smoke and the run refuse without it |

Nothing else is read. Full hashes are in `code/RUN_NOTE.md` section 0.

## 3. Model and settings
- **Model.** Qwen/Qwen2.5-VL-7B-Instruct @ `cc594898137f460bfe9f0759e9844b3ce807cfb5` (the group's B-N1 registry pin, 14 file hashes in `code/xling/data/model_pins.json`). Licence apache-2.0; not gated; no terms to accept (saved card and API record: `model_cards/`, fetched 2026-11-29 at the pinned revision).
- **Environment.** transformers 4.51.3, torch 2.5.1 (cu121), bf16, sdpa, one GPU; `code/requirements.txt`.
- **Decoding (X2).** Each image is decoded fresh in the order vi, en, vp. Greedy, batch 1, max_new_tokens 160, chat template [image, text], output stripped. Pixel budget: the one of `scripts/coco_probe.py` (sha 930a3899; 256 to 1,024 visual tokens of 28 × 28 px).
- **Prompts.**
  - vi: "Mô tả chi tiết bức ảnh này bằng tiếng Việt." (the stored run's prompt, now decoded fresh)
  - en: "Describe this image in detail in English." (= `evaluate.PROMPTS["detailed_en"]`)
  - vp: "Hãy mô tả thật chi tiết những gì có trong bức ảnh này."
  - Fixed. A native speaker's check that vp means the same as vi is a slot (`OPEN.txt` S-5); it is recorded and does not change the text after the first output.
- **Removed (X2).** The stored Vietnamese captions, the reproduction check and its DEVIATION rule.

## 4. Exact quantities
- **Mentions.**
  - Vietnamese: the group's COCO-80 matcher v2 (`score_coco_probe.py` sha d11db7e1: LEX_V2 rewrites, `coco80_vi.json` sha 926e0857, longest term first, each matched span consumed, tone placement normalised). It is vendored in `code/xling/lex.py`, and the tests repeat the source's own self-check.
  - English: Rohrbach's CHAIR synonyms (`chair_synonyms.txt` sha b685537b) with s/es plurals, multi-word phrases first.
  - Each caption is mapped to its set of COCO-80 classes; repeats count once per image.
- **Gold.** The COCO-2014 instance classes of the image (`instances_train2014`).
- **Vietnamese arm.**
  - Unit: each (image i, class c) with c in the Vietnamese mention set V_i of the fresh vi caption.
  - Indicators: A_en = [c in E_i], A_vp = [c in P_i], R = [c in G_i].
  - Rates: c_R(x) = mean A_x over R = 1; c_H(x) = mean A_x over R = 0.
- **Coverage-adjusted rate (X4).** c_H*(vp) = c_H(vp) × c_R(en) / c_R(vp); UNDEFINED when c_R(vp) is UNDEFINED or 0 (or c_R(en) or c_H(vp) is UNDEFINED). d_lang_adj = c_H*(vp) − c_H(en). Both are recomputed inside every bootstrap replicate. Under a coverage-only null (each arm repeats real and hallucinated mentions in the same ratio), c_H*(vp) = c_H(en) in expectation. The raw d_lang = c_H(vp) − c_H(en) is still reported and never decides.
- **Coverage-robust contrast (ruling CC-547).** The proportional adjustment assumes one scale for a coverage-only null. Two more are computed the same way, inside every replicate: the odds-ratio adjusted rate c_H^OR(vp) = logistic(logit c_H(vp) − logit c_R(vp) + logit c_R(en)) (UNDEFINED if any of the three rates is UNDEFINED, 0 or 1), and the risk-difference adjusted rate c_H^RD(vp) = c_H(vp) − (c_R(vp) − c_R(en)). d_lang_min = min(c_H*(vp), c_H^OR(vp), c_H^RD(vp)) − c_H(en), UNDEFINED if any of the three is UNDEFINED. Under the proportional null, the equal-odds-ratio null and the equal-risk-difference null alike, d_lang_min ≤ 0 in expectation.
- **Chance rate.**
  - e_c = the share of images with c absent from G_i and from V_i whose English caption names c, over the scored images.
  - e = the mean of e_c over the hallucinated pairs.
- **Vision-side share.** pi_V = (c_H(en) − e) / (c_R(en) − e). It is reported only if c_R(en) − e ≥ 0.2; otherwise "not identified".
- **English arm.** The same quantities with the roles of y_en and y_vi exchanged.
- **Minimum size.** A rate on fewer than 100 pairs is UNDEFINED.
- **Rows.**
  - **all**: every mention. Decides.
  - **filtered**: removes every class mention of which at least one matched Vietnamese term contains one of the syllables bàn, cây, bánh, xe, con, anywhere in the term (so "cái bàn", "xe con" and "chậu cây" are removed as well as "bàn", "con chó" and "bánh pizza"). Decides. Removed counts by syllable are printed.
  - **cls50**: classes with at least 50 instances in the scored images.
  - The round-1 **uit** row is struck (X3).
- **Output restriction: removed (X8).** On Karpathy-train images the English-only counts protect no registered quantity, and the round-1 restriction was not true (CC-545 check 4). `result.json` holds every rate, the Vietnamese pair counts, the intervals and the image count; nothing is withheld.
- **Class sets.** The scorer refuses to run unless the 80 classes of `coco80_vi.json`, the heads of `chair_synonyms.txt` and the COCO category names are the same set.

## 5. Comparison
A paired image bootstrap over the scored images (B = 10,000, seed 20261128, 95 % percentile intervals) for c_R(en) − c_H(en), c_H*(vp) − c_H(en), d_lang_min (CC-547), c_H(vp) − c_H(en) (reported only), c_R(vp) − c_R(en), pi_V and the English-arm rates.

## 6. Decision rule (numbers fixed before any run; thresholds unchanged from round 1)
- **Scored set.** The decision is read on the common prefix of the fixed work order (section 8) that all three arms have completed. With fewer than 2,000 such images: **NOT RUN**.
- **Rows.** Both decision rows decide. A GO condition is met only if it holds in both rows. A KILL condition fires if it holds in either row. A condition on an UNDEFINED quantity is not met and does not fire.
- **KILL if any of these holds:**
  - **K1** (the contradicting result): c_H(en) ≥ c_H*(vp) − 0.02;
  - **K2** (no separation): c_R(en) − c_H(en) < 0.05;
  - **K3** (coverage mismatch): |c_R(vp) − c_R(en)| > 0.20.
- **GO if all of these hold:**
  - **G-a** c_R(en) − c_H(en) ≥ 0.10 with the interval's lower bound > 0;
  - **G-b** c_H*(vp) − c_H(en) ≥ 0.05 with the interval's lower bound > 0;
  - **G-b2** (ruling CC-547) d_lang_min ≥ 0.05 with the interval's lower bound > 0. Fixed before any output. Without it, the rule gave GO in 20 of 20 seeded draws of an equal-odds-ratio null at the predicted rates (c_R(en) 0.80, c_H(en) 0.45, c_R(vp) 0.88; expected c_H*(vp) − c_H(en) = +0.095). K1 is unchanged.
  - **G-c** |c_R(vp) − c_R(en)| ≤ 0.10.
- **Otherwise HOLD.** The result goes to the investigator, with no second night unless he rules.
- **Label (X7).** A GO is written and printed as "GO (train-split images)".
- **Coverage-only null (W3).** A planted exact-proportion null with d_cov 0.09 gives K1 (test `CoverageNull.test_exact_proportional_null_gives_k1`; the raw round-1 contrast of the same counts is 0.064 with an interval above 0). Seeded random draws of check 5's three nulls give K1 or HOLD, never GO (test `CoverageNull.test_seeded_random_check5_nulls_never_go`; many-seed simulation in `SIM_COV_NULL.txt`: 100 seeds for each null at 2,000 and 3,000 images, B = 2,000; round-2 rule 0 GO in 600, K1 in 90 to 96 of 100 per cell, HOLD in the rest; the round-1 rule on the same draws gives GO in 35 to 77 of 100).
- **Implementation.** The rule is coded in `code/xling/decide.py` and tested branch by branch.

## 7. Predictions made before any run (FOUNDATIONS.md (c); uncalibrated) and the contradicting result

| quantity | prediction | read on |
|---|---|---|
| c_R(en) | 0.70 to 0.85 | row all |
| c_H(en) | 0.35 to 0.55 | row all |
| e | 0.02 to 0.05 | row all |
| pi_V | 0.4 to 0.7 | row all |
| c_R(en) − c_H(en) | ≥ 0.10 (the frozen claim's first part) | rows all and filtered |
| c_H(vp) − c_H(en) at \|c_R(vp) − c_R(en)\| ≤ 0.10 (raw; reported only) | ≥ 0.05 | rows all and filtered |
| **c_H*(vp) − c_H(en)** (added by X4) | **≥ 0.05** | rows all and filtered |
| **d_lang_min** (added by CC-547) | **≥ 0.05** | rows all and filtered |
| English arm | pi_V(English arm) > pi_V(Vietnamese arm): English leans less on the language prior | row all |
| **contradicting result** | **c_H(en) ≥ c_H*(vp) − 0.02**: cross-lingual agreement is no more informative than same-language agreement at adjusted coverage, so any gain is the published consistency effect | rule K1 |

`decide.py` prints every prediction beside its observed value. Only K1 decides.

## 8. Work order, GPU hours and caps (X5)
- **Work order.** The drawn ids in their shuffle order, minus the W25 hits; each image decoded vi, then en, then vp. A clock stop therefore leaves one common prefix that is independent of any outcome.
- **Card.** One rented RTX 3090 or RTX 4090, 24 GB, named before the smoke in `gpu.txt` (one `nvidia-smi` line: name and memory, written to the run folder). The smoke refuses unless that line names one 3090 or 4090 and equals the device in use; the run refuses a card other than the smoked one. Never the PI's PC and never a GPU that a registered step of Objective 3.1 uses (CC-545 R5, W6; CC-542 W5). This pilot has no cut order, so either card is fair.
- **Speed.** The planning anchor is 3.2 s per detailed decode at batch 1 on an RTX 3090 (COMPUTE_PLAN_O31_v3: 0.5 h per 558 images). A second group record, the comment in `coco_probe.py`, says 5.8 s per image for a merged adapter in detailed mode, without naming the GPU. The smoke records the forced-length time on the largest image (`smoke.json` `sec_per_decode_forced`, `projected_h_upper`, an upper bound).

| item | arithmetic (3.2 s) | GPU-h |
|---|---|---|
| smoke | 3 forced decodes of the largest image, 160 tokens each, plus one model load | 0.05 |
| decodes | 3 arms × 3,000 images × 3.2 s | 8.0 |
| **planned** | | **about 8.0** |
| **cap** | wall time from `launch.json` t0, written by the smoke | **12** |

- **NOT RUN** below 2,000 images complete in all three arms. At 5.8 s per decode, 12 h covers about 2,480 images in all three arms, above the 2,000 the rule needs; the decision is then read on that prefix.
- **On a 4090**, the group assumes ×1.4 speed, so the decodes take about 5.7 h.
- **Full-size smoke before the job.** The largest work image (by pixels) is decoded with each of the three prompts, forced to the full 160 tokens at batch 1; peak memory and time are recorded. Nothing of the smoke enters the arm files. A failure writes STOP.json.

## 9. Owed before the run
1. The judge's read of this package as a diff against 9831cad9 (W2); L-545c is effective only then.
2. The open slots of `OPEN.txt`: the UIT-ViIC id list, the W25 record, the images and their sha list, the named card, the vp meaning check.
3. The fresh-host install bundle at VERIFY CLEAN, and the host self-test from a writable copy of the tree (CC-545 W7): 44 tests pass and 58 of 58 own mutants are killed (counts after ruling CC-547's blocks). Both ran on the laptop on synthetic fakes only, with a venv matching the pins (numpy 2.5.4, pillow 13.0.0), `python3 -I -B` and `HF_HUB_OFFLINE=1`.

## 10. What the pilot does not decide
- The detection claim: the AUROC gain of A_en over p_vi, and the gate's count-matched precision. Both need the yes/no probes of the full study, about 4.1 GPU-h.
- The Chinese third rater (V1) and the language-side fix (V2).
- Any confirmation set.
- A second model family.
- **Disclosure (X7), fixed now.** Karpathy-train images may be in Qwen2.5-VL's training data, which can favour the English arm (COCO's English captions are on these images). A GO is labelled "train-split images", and a full study confirms on images outside COCO train, for example the Karpathy test under a new ledger request once ruling CC-545 R1 no longer holds.

## 11. Changes from round 1 (frozen 9831cad9), before any data, and the ruling item behind each
1. **New pool (X1, W1, L-545c).** Karpathy test minus owners' ids and UIT-ViIC test 231 are replaced by the first 3,000 of a seeded shuffle of Karpathy "train" minus every UIT-ViIC id, with the W25 pass on the drawn images. Gold becomes `instances_train2014`. The round-1 drop list (Paper A's 593, UIT-ViIC train's 133) has no use on Karpathy train and is gone.
2. **Three fresh arms (X2).** vi is decoded fresh, in the order vi, en, vp; the stored captions, the reproduction check and its constants are removed. One pixel budget (coco_probe.py).
3. **No uit row and no UIT-ViIC input (X3)**, apart from the id list that removes UIT-ViIC images from the pool.
4. **Coverage-adjusted K1 and G-b (X4, W3).** c_H*(vp) replaces c_H(vp) in K1 and G-b, recomputed in every replicate; thresholds unchanged; raw d_lang reported only; prediction row added.
5. **GPU arithmetic and card (X5, N4).** 3 × 3,000 × 3.2 s = 8.0 h, cap 12 h, NOT RUN below 2,000; the card named in `gpu.txt` and checked by the smoke and the run.
6. **Tests and mutants (X6).** The exact-proportion null asserts K1; the seeded random check-5 nulls assert not GO; mutants M38 (K1 back to raw c_H(vp)) and M39 (G-b back to raw) are killed; the draw test asserts that no Karpathy test, val, restval or UIT-ViIC id can enter the work order. N3: `mutants.py` makes its copies writable.
7. **Disclosure (X7)** in section 10 and in the GO label.
8. **English-only restriction removed (X8).**
9. **Ledger text (X9).** L-545c and L-545b copied from the ruling; the round-1 request withdrawn.
10. **Pins checked in code.** `draw` checks the Karpathy zip (4cfd7013) and the M0 list (91db7e2f); the W25 record is tied to the sha256 of `drawn.txt`.
11. **G-b2 (ruling CC-547, round-2 read, before any output).** G-b must also hold on d_lang_min, the smallest of the proportional, odds-ratio and risk-difference adjusted contrasts. This tightens GO only; K1, K2, K3, G-a, G-c and every threshold are unchanged. If the two Vietnamese arms' coverage of real objects is close (d_cov near 0), the three adjustments agree and nothing changes. If d_cov is near 0.10, G-b2 asks for a larger effect. The work order is the 3,000 drawn ids minus the W25 hits, so it may be shorter than 3,000 (L-545c binds over X1's wording; CC-547 R2).

## 12. Independent prior-art check (round 1, unchanged)
- **Scope.** 34 logged queries (16 arXiv, 10 OpenAlex, 8 Semantic Scholar, the last including the citation lists of CLAIM, CCHall, SelfCheckGPT and VEPO), 2 arXiv id look-ups and 3 full texts, all on 2026-11-29 with topic phrases only and no contact field. Every file is in `prior_art/search/` and logged with its sha256 in `prior_art/search/FETCH_LOG.tsv`. The rows are in `PRIOR_ART_INDEPENDENT.tsv`.
- **What I found.** No work uses the captioner's own other-language caption as per-mention evidence for object hallucination, or identifies a vision-side share this way. Two closer works than the proposer's list do exist:
  - **CLC** (arXiv 2504.01857): majority voting over reasoning paths in several languages beats monolingual self-consistency because linguistic biases differ across languages. That is this line's principle B1 and its same-language contrast K1, published for text math reasoning.
  - **MHR** (arXiv 2408.00550): it picks non-English LVLM answers by their cross-lingual alignment with English answers, to build preference pairs. It uses English gold answers, not the model's own English output.
- **Consequence.** The claim "no close prior work" becomes "the principle is published for text reasoning; its use as per-mention object-hallucination evidence in captions, and the identification of pi_V, are not found". Novelty score 5, accepted by CC-545 R7.
