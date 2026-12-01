# TONE GO/NO-GO: does regrouping at the merger move Qwen2.5-VL's decision on the tone mark? Registration

**Status: DRAFT for the investigator and a judge, 2026-12-01.** Nothing has run on a GPU. This is a development measurement on synthetic rendered stimuli: no dataset file and no test set are used in any role, and no label is new. It runs once and is not re-run. Every probability is an AI opinion.

## 1. The question and what each answer licenses

**Question.** On Qwen2.5-VL-7B-Instruct, hold the pixels and the vision encoder's output fixed and change only which patches the merger groups into one LLM token. Does the model's six-way decision on a Vietnamese tone mark change?

**Why this question.** The TONE-LADDER line stopped at v5 (`tone_ladder_v6/NOTE_STOP_v6.md`). Its value depends on this one number.

**What each outcome licenses, and what it does not license.**

| outcome | licenses | does not license |
|---|---|---|
| GO | writing v6 around do(grouping), with I8, ID3 and a French control | any claim about the model, real text, other sizes or other models |
| CLOSE | closing the line, plus one descriptive sentence (the `decide.py` LICENCE text) | "grouping never matters"; anything about real text |
| EXTEND | writing the same measurement for InternVL3-8B under the same rule | any claim |
| NOT_ASSESSABLE or a terminal state (4.3) | nothing | — |

## 2. The intervention: how regrouping is done at the pinned revision

**Sources.** The source is transformers 4.57.6, `models/qwen2_5_vl/modeling_qwen2_5_vl.py` (sha256 f5051523…, copied to `ref/`).

**What the encoder does to the order of the patches.** In `Qwen2_5_VisionTransformerPretrainedModel.forward` (l.406–464):
- the patch rows are re-ordered into window order of 2 × 2 merge units at l.429, using `get_window_index` (l.365);
- the 32 blocks run;
- `self.merger(hidden_states)` is called at l.460;
- `argsort(window_index)` restores raster order at l.461–462.

`Qwen2_5_VLPatchMerger.forward` (l.118) RMS-normalises each patch vector, views every 4 consecutive vectors as one 5,120-dimensional input, and applies an MLP. So the merger groups **consecutive quadruples of its input rows**.

**Order of the patches inside a unit.** The slow image processor (`image_processing_qwen2_vl.py`, l.292, `transpose(0, 3, 6, 4, 7, 2, 1, 5, 8)`, copied to `ref/`) writes them as patch row a, then patch column b. The driver asserts per image that the processor neither resizes nor reorders: it recomputes `pixel_values` by hand and requires agreement within 2/255, and it requires `image_grid_thw` = (1, 38, 38).

**The regrouping** (`code/gonogo.py::regroup`, installed as a forward pre-hook on `visual.merger`; nothing is recomputed, only rows of the merger input are re-indexed):
1. the merger input x (1,444 × 1,280, window order) is put back into raster unit order with `argsort(window_index)`;
2. the units are unfolded to the 38 × 38 patch grid;
3. the grid is shifted up by k patch rows, and its k bottom rows are repeated. The bottom 28 px of every stimulus are white, which is checked per image;
4. the grid is folded back into 2 × 2 units, the window order is re-applied, and the result goes to the merger.

**The three conditions.**
- **k = 0, natural:** the identity.
- **k = 1, regrouped:** every token now holds patch rows (2i+1, 2i+2) instead of (2i, 2i+1).
- **k = 2, control:** every token holds the same 2 × 2 patches as a natural token, one token row higher.

M-RoPE positions in the LLM depend only on `image_grid_thw` and the token ids, so they are identical in all three conditions. The control therefore separates "a one-token-row shift of the content" from "a change of grouping". R is read only where the control leaves the decision within 0.02.

Two limits are named before the run. (i) At k = 1 the content also moves by half a token row against the M-RoPE grid; the control moves it by a whole row, which brackets but does not equal that. (ii) At k = 1 the top slot of every merged token holds an odd patch row, whose feature the windowed encoder computed as the lower row of a unit; at k = 2 every patch keeps its slot. A change of slot assignment is therefore not separable from a change of grouping here, and a GO reads "grouping or slot assignment". On these stimuli the ink lies in patch rows 17 to 19 (pixel rows 244 to 268). At h = 8 and h = 10 natural grouping splits it across two token rows in 1,224 of 1,296 images, and k = 1 joins it into one token row in all of them. At h = 12 the direction is mixed (654 split to joined, 51 joined to split, 570 split in both, 21 joined in both), so a net R near 0 can hide offsetting changes; the flip rates of k = 1 and k = 2 against k = 0 are reported beside R and C for that reason (descriptive, no gate).

**CPU proof** (`proof/selftest_cpu.txt`). It uses a random-weight copy of the pinned architecture: the pinned config with small widths and the real 112-px windows, the real 38 × 38 grid and window index, and the real processor and tokenizer files of the revision. The merger input is captured inside the forward pass on a real stimulus:
- **k = 2:** it equals the natural merger input translated by one token row exactly (maximum absolute difference 0.0; the repeated bottom row is also equal, 0.0);
- **k = 1:** it differs from every translate of the natural input by at least 2.77, against a natural maximum of 3.39;
- **identity:** the hook at k = 0 gives scores identical to no hook (difference 0.0);
- **embeddings:** the merger output at k = 2 equals the translated natural output within 1.6 × 10⁻⁸ (relative).

On the GPU the smoke repeats these checks in bfloat16 with the tolerances of 4.2.

## 3. Stimuli, model, environment

**Stimuli.** These are the v5 rendered stimuli, re-rendered on the laptop and checked byte-equal to the v5 rows:
- arm VI, canvas 532 px, phase 0, x-height h ∈ {8, 10, 12};
- 72 families × 6 tones × 3 fonts = **3,888 images**, 1,296 per size.

Records and shas:
- v5 MANIFEST sha256 2f21289c…;
- `stimuli/manifest_gonogo.tsv` (the 3,888 rows plus the PNG names);
- `stimuli/stimuli_gonogo.tar` sha256 6e113250aa8a815f861f6d4d5920bc03ebd350ce1aaab258c6368eb112a83995.

Every PNG's array sha is checked against the manifest when it is loaded (STOP_STIM otherwise).

**Model.** Qwen/Qwen2.5-VL-7B-Instruct at revision cc594898137f460bfe9f0759e9844b3ce807cfb5:
- every file is checked against `model_meta/model_files_Q7.tsv`, taken from the Hub API at that revision: LFS sha256 for the weights, git blob sha1 for the small files;
- loaded offline in bfloat16 with sdpa attention, with the slow image processor asserted;
- TF32 off.

**Prompt.** "Transcribe the text in the image exactly. Answer with the text only." (chat template of the revision).

**Score.** log q(v | x) is the sum of the log-probabilities of the canonical (NFC) tokens of v and the end-of-turn token. It is teacher-forced, from one cached prefix of 397 tokens. The decision is the arg-max over the six variants of the family.

**Deviation from v5.** The canonical path replaces v5's path marginal, which is an owed code item. The same scorer is used in all three conditions, so R compares like with like.

**Environment.** `code/requirements_lock.txt`: Python 3.12, torch 2.5.1+cu121, transformers 4.57.6, accelerate 1.15.0. The driver refuses any other version and records the sha of the full pip freeze.

## 4. Estimand, intervals, rule

**4.1 Estimand.** For each size h, A_k(h) is the share of correct six-way decisions under condition k over its 1,296 images. The quantities are:
- R(h) = A_1(h) − A_0(h);
- C(h) = A_2(h) − A_0(h).

Intervals are 99% percentile intervals from a family bootstrap: 72 families resampled with replacement, each with all its images, B = 10,000, `numpy.random.default_rng(20261206)`. One index matrix serves every size and condition, so the differences are paired. The family order of the run is seeded (20261205); it affects nothing but the shard order.

**4.2 Smoke gate** (30 images, 5 sextets, all three sizes and fonts; on the GPU before the run). The smoke PASSES only if every one of these holds:
- **files and pins:** the model file shas, the processor asserts and the version pins all pass;
- **identity:** hook k = 0 against no hook, maximum |Δ score| ≤ 10⁻³ nats;
- **control:** the k = 2 embeddings against the natural embeddings translated by one token row, relative difference ≤ 10⁻²;
- **regrouping changes the input:** the k = 1 embeddings differ from both by more than 10⁻²;
- **writer:** a write–read round trip;
- **memory:** peak memory ≤ 22.5 GB;
- **time:** projected run time ≤ 9 h.

**Scoring mode.** The cached score must equal a full-sequence forward within 0.05 nats with every arg-max equal; otherwise the run uses full-sequence mode. That choice is made by the smoke, by this rule, before the run.

**4.3 Entry guard and terminal states** (`code/decide.py::entry_guard`). Any of the following gives a terminal state and **no outcome**:
- a run state other than DONE (S_CRASH, STOP_NUM, STOP_STIM, STOP_PROC);
- a missing, duplicated or unexpected record;
- a non-finite score;
- `pred` or `correct` inconsistent with the scores;
- a sha sidecar mismatch;
- an empty folder;
- a laptop dry run.

The terminal states are INCOMPLETE_RUN, INPUT_REFUSED and DRY_RUN. The run itself refuses to start without a PASS smoke made by the same code.

**4.4 Rule** (fixed now; `decide.py::size_state`, `overall`). Per size:
- **CONTROL_FAIL** if |C(h)| > 0.02 (point estimate);
- otherwise **GO_SIZE** if R(h)'s interval lies outside ±0.05 (lower > 0.05 or upper < −0.05);
- otherwise **FLOOR_OR_CEILING** if A_0(h) ≤ 1/6 + 0.05 or A_0(h) ≥ 0.95 (the band of v5 1.3(f)): an effect cannot show in both directions there, so such a size never reads NULL;
- **NULL_SIZE** if it lies inside [−0.05, +0.05];
- otherwise **UNSURE_SIZE**.

Overall, the first that applies:
- **NOT_ASSESSABLE** if every size is CONTROL_FAIL or FLOOR_OR_CEILING;
- **GO** if any size is GO_SIZE;
- **CLOSE** if all three sizes are NULL_SIZE;
- otherwise **EXTEND**.

The test is two-sided: grouping may help or hurt.

**4.5 Operating characteristic.**
- **Precision.** The paired difference of 1,296 images per size has a 99% half-width of about 2.58·√(d/1,296), where d is the share of images whose decision differs between the two conditions. That is ≈ 0.023 at d = 0.1 and ≈ 0.039 at d = 0.3, before clustering by family. So CLOSE needs a true |R| of about 0.01–0.025 or less, and GO needs about 0.08–0.09 or more.
- **Error under the null.** With three sizes and two sides at 99%, a GO under |R| ≤ 0.05 has probability ≤ about 0.015.
- **With family clustering** (judge's simulation in ruling CC-571, script embedded there: A_0 = 0.6, 100 studies per cell, the registered interval, achieved effects printed): a true |R| of 0.05 to 0.10 read CLOSE in 0 of 100 studies in every cell. A true R = 0 read CLOSE in 0.99 (flip rate 0.1, equal families), 0.48 (nominal family SD of R 0.10) and 0.06 (flip rate 0.2, nominal SD 0.10). A true |R| = 0.075 (achieved 0.073 to 0.075) read GO in 0.34 to 0.97. EXTEND is therefore the likely reading of a heterogeneous null, and more images per family would not change that, because the interval resamples the 72 families.
- **Synthetic checks** (`decide.py --selftest`): planted worlds read GO, CLOSE, EXTEND and NOT_ASSESSABLE as built, and 4 rule mutants are killed.

## 5. Cost

The time estimate is in `RUN_NOTE.md` §3:
- about 2 to 2.5 h of wall time on one RTX 3090 in cached mode, smoke included;
- 6.6–9.9 h in full-sequence mode, and the smoke aborts above 9 h.

Peak memory is about 17.5 GB.
