# A-CONF (Paper A): a registered known-null validity test of count removal by the per-image count-matched control, with its development pilot and rehearsal

DRAFT v3, written from the `date -u` reading 2026-11-19T01:35:37Z (08:35 Vietnam time, 2026-11-19). It replaces v2 (`A_CONFIRM_PREREG_DRAFT_2026-11-19_v2.md`, sha256 `e712ceb5b276163e4552f40cad8e348721228e96e78678e75f74eca76c5ce38c`, pinned on the LOG at CC-463, kept unchanged) and applies only: the benchmark pre-read edits E1 and E2 (`manuscript/benchmark/A_PREREAD_CONFIRM_2026-11-19.md` §7, LOG OPS-1119x); the non-blocking items of CC-463 round 1 J3 N2 (§7.4), J1 N1, N9, N10 and J2 N8 (already in v2, verified, no edit); and Annex C filled (§5.2). The v2 → v3 diff, item by item, is in `FINAL_REPORT_a-confirm-v3.txt`. v2 replaced v1 (sha256 `930b0f54f58004951e0e26ddb0d5605f7f61941f2a942df5456af0977633638a`) under the BLOCKING items of CC-463 round 1 and the coordinator's decisions (a)–(d) (`FINAL_REPORT_a-confirm-v2.txt`). Not registered, not committed, no LOG line. Nothing in it has run. By the records of §1.3, no image of the test pool exists on any machine of the group. This draft licenses no download, no host rental, no decode and no test look. One block of this file, the PILOT SLOT of §1.4, is filled from the development pilot's result file before the commit; nothing else changes between this draft and the registered text except OLD/NEW edits ruled by the panel. Companion: `A_CONFIRM_DESIGN_2026-11-19_v3.md`. Pilot run document: `A_CONFIRM_PILOT_RUN_DOC_2026-11-19_v2.md`.

**Goal.** Benchmark r5 (`manuscript/benchmark/A_BENCHMARK_2026-11-18_r5.md`, sha256 `8a04fc51…`), §8.3 action a: "a registered confirmatory test of the per-image count-matched control (`sec3_measurement_setup.md:30`–`:40`) on images not yet looked at, with the protocol, rule and power fixed before the run; run on a rented host … the design must secure enough pairs". Target criterion: C5 3 → 4 (rubric `RUBRIC_v1.md` sha256 `3071ed8d…`, anchor 4: "a clearly specified method with a justified design, compared with suitable baselines or alternatives; its parts are tested at least in part"). A PASS does not secure C5 4; the benchmark reads it (judges' estimates of P(anchor 4 read as met | PASS): 0.45–0.7).

## 0. Bindings

1. **The claim under test is the control's validity, not a ranking of methods.** It is: on images not used before by the group's records, when a caption is shortened without any change in how the objects are chosen, raw precision rises (the count artefact of Section 3.2), and the matched prefix (the primary control of Section 3.3) removes that rise to within ±1.0 precision point, while the order-free alternative (uniform random subset) does not, and the matched prefix still detects a planted object-choice gain. Object choice does not differ between the two arms; E[mcp] is zero only if the sentence-aligned stopping point is unrelated to the correctness order, and any residual boundary bias is part of what H1 tests. Nothing here tests the reporting proposal of Section 3.7; it stays "untested".
2. **One test set, one look.** The test set is the n_test images of §5.3. It is decoded and scored once for each entered backbone, on that backbone's own test host (§6.5, §7.4 reporting order), only after the rehearsal passes and the investigator's yes is on the LOG (§6.4); the one look covers both backbones, and which backbones enter is fixed by the rehearsal decision file before the token. Any read of a test image, of its gold or of a test caption counts as the look, even a partial or crashed one. **One registered exception:** block 0 (§5.2) opens each pool image, test images included, only to compute its file sha256, pixel hashes and SSCD copy descriptor, to check that it decodes as RGB, and to check that its annotation row exists with at least one box (exclusion (i); no category, box, class or count is written or printed per image), before the split exists. These are custody data: no caption or score of a test image is made or read in block 0, and its gold is read only for the box-presence check of exclusion (i); block 0 reads no category and builds no gold set G_i, and on the rehearsal host the per-image gold is built for the carve list only. The test images, both patch archives and the annotation file are deleted from the rehearsal host after the freeze commit and checked absent, before any carve decode (§5.2 step 6, §9.1 K-custody). This exception is not the look (§11 Q-J2).
3. **Three tiers.** Exploration is closed: E1 and K2 (§1.1) are the development records, and the development pilot of §1.4 on the K2 captions is the last development step, run before this registration's commit. One rehearsal on a carve of 8,000 images of the same pool (§5.2), never used before. Nothing is retuned after the rehearsal: no model, seed, sampler, prompt, truncation rule, gold map, margin, threshold, size or rule. A claim that does not reach the rehearsal bar never touches the test set.
4. **No new gold labels. No AI label.** The gold is the released Objects365 v2 boxes, mapped to the COCO-80 classes by a name-level table fixed before any decode (§5.4). No caption is scored by a model.
5. **No held material.** The design uses no XM3600 image, no Open Images label, no file of the other-family arm A-E3 (`manuscript/prereg/2026-11-12_a_e3_arm/`, under hold H-2; not opened by the author), and nothing of Paper A Section 6.7, Supplementary S11 or any held line (hold H-1, CC-429 ruling 13). The model pins are copied from the A-N2 registration of 2026-10-19 (§3). Ruled by the panel before anything else (§11 Q-J1).
6. **No published-number gate.** No step depends on reproducing a published score (the N9 fidelity gate failed twice, LOG OPS-1028o-op, OPS-1028q-op) or on released outputs of other authors (A-1 found 3 eligible pairs, LOG A1-PRE). Every caption is decoded here, so the number of pairs is set by this registration.
7. **Hardware.** One RTX 3090 or 3090 Ti (24 GB) per host. All runs of one model on one set come from one host and one software stack.
8. **Never committed:** images, captions, per-image ledgers, gold files. Committed: this file, the gold map, the id lists (ids, file names and image sha256 only), Annex C, the code with its SHA256SUMS, decision and result files (numbers and labels only), run records. A-CONF captions and per-image rows are not deposited (the Zenodo plan of PI-1118a does not cover them).
9. **A failed rule is reported** beside the rule, in the main text of Paper A (§7.10). Registered verdicts are quoted verbatim.
10. **Only the rows of family F (§7.4) are confirmatory.** Every other row carries the label "secondary, no family-wise error control" in every file and paper sentence.

## 1. What existed before, and what the author of this file saw

### 1.1 Development records (non-held; read for this draft)

- **K2 seed placebo** (`manuscript/prereg/2026-10-18_e1_k2_placebo_addendum.md`; result `.session_backup/2026-10-18/n9k2_scoring/k2/k2_scores.json`, sha256 `0f0e952e…`; caption runs `.session_backup/2026-10-18/n9k2_scoring/k2/runs/e1_k2_placebo/k2_seed1.json` sha256 `2485ef58…` and `k2_seed2.json` sha256 `ac320fe8…`): two sampling seeds of LLaVA-1.5-7B (temperature 1.0, top-p 1.0, top-k 0, 512 new tokens, batch 8) on the 495 scored CHAIR-500 images. Seed 2 minus seed 1: matched prefix −0.143 [−1.92, 1.699]; sentence tie-average −0.024 [−1.807, 1.865]; uniform random subset +0.81 [−1.27, 3.00] (2,000 resamples). It ran in the decode harness that later failed the N9 fidelity check, so Section 3.3 says it "calibrates the paired control only".
- **E1, 15 published comparisons, post hoc** (`.session_backup/2026-10-13/r10_cpu/e1_x1pb_verification_v2.json`, sha256 `184f9cca…`): mean precision gain +3.41 raw, +0.62 matched prefix, +0.65 sentence tie-average, +2.76 uniform random subset. Per pair, the count term of the decomposition divided by −ln(M ratio) is 22 to 43 precision points per unit of ln M (median about 33). The four shortening pairs (M ratio 0.81 to 0.87) had raw gains +3.5 to +7.9 and matched-prefix values −1.23, −1.23, +1.08, −0.20 (their truth is unknown, so these are not evidence about bias either way). Bootstrap standard errors of the matched-prefix difference between correlated decodes of one model: 0.25 to 0.96 at n = 495 to 499.
- **E1 K3 positive control, CHAIR-500:** replacing each baseline's first hallucinated class by a correct one gave +8.7 to +12.5 matched-prefix points on the 8 baselines (`positive_controls_K3.*.dP_MCP_replace1_prefix`); the registered drop-one variant was FAIL_UNDERPOWERED (2 of 8 below +3.0 at n ≈ 500).
- **N9 leaderboard:** NOT TESTABLE (fidelity |ΔCHAIR_i| 1.49 at batch 8, 1.59 at batch 1). No method output was scored.
- **A-1 meta-analysis of released outputs:** not run, N = 3 eligible pairs (LOG A1-PRE, 2026-10-27).
- **Development pilot on the K2 captions** (§1.4): the last development record, post hoc to K2; its values are in the PILOT SLOT of §1.4.
- **Paper A text** at `vsps-paperA-spic` `ad9e69b` (Section 3 unchanged since `3923c1f`): `sec3_measurement_setup.md` l.28–40 (Section 3.3) and l.58–64 (Section 3.7, "untested"); `sec1_introduction.md` l.11 ("No count-control result is confirmatory …").

### 1.2 What the author read, scanned and did not open

- **Not opened or displayed (apart from the pattern scan of the next item):** Paper A Section 6.7, S11, the held lines of sec10 and sec11, any A-E3 file, any key or assignment file, any `gt_cache.json`, `~/.vsps_sealed`, `~/vsps_labels*`, `.session_backup/machines/HBT1/`, any Objects365 val file. One count-only grep of `sec11_limitations_ethics.md` for "count-matched|count control" printed the number 1 and no line.
- **Pattern-scanned without display (custody disclosure).** The first name scan of §1.3 passed `grep -l` over every `*.json, *.tsv, *.txt, *.md, *.csv, *.py, *.sh, *.log` file under 300 MB in the run repo and `/mnt/d/vsps_papers`, with the exclusions listed in §1.3. Its scope therefore included the paper repos' `paper/` folders (held text among them), the A-E3 registration folder, `b_pa1_lists.json` if present, and the label-type folders under `data/` (for example `data/human_eval/`, `data/object_gold/`). grep read their bytes for the pattern only; the scan printed six file names, none of them held or label files, and no content. The second scan (§1.3) excluded those folders and files. The coordinator records this scope once as an INC line before the commit (CC-463 J2 N10, J3 N5).
- **Read:** The Objects365 category list (`.session_backup/2026-11-02/b_pa1/o365_categories_v1.json`, sha256 `2c7bf111…`, 365 names) was read for the map of §5.4. The B frame `.session_backup/2026-11-02/b_pa1/o365_train_frame.tsv` (sha256 `863ad3e9…`) was counted by patch only.
- **v2 author (names, shas and code only):** the three CC-463 judge files; `score_k2_n9.py` (the loader, `per_image_ext`, `pair_arrays`, `stats`, mode k2) and `e1_chair_count.py` (function list, `load_gt`); the K2 `command.txt`, `inputs.verified` and `outputs.sha256`; sha256 of `k2_seed1.json`, `k2_seed2.json`, the COCO annotations zip and the N9 prereg json (no caption opened); LOG lines by id (INC-1119a, PI-1119b, rates, balance).

### 1.3 Every earlier contact of the group with the image pool (names and counts only)

The pool is the Objects365 v2 **train** archives `patch2.tar.gz` and `patch3.tar.gz` (§5.1).

| check | result (2026-11-18) |
|---|---|
| Objects365 files on the laptop | `data/datasets/objects365_v2/incoming/` holds `patch0.tar.gz`, `patch1.tar.gz`, `zhiyuan_objv2_train.tar.gz` only; `zhiyuan_objv2_train.json` one level up. Downloaded 2026-11-02 under PI-1102g, which named exactly these three files (LOG OPS-1102b-p4-done) |
| B-PA1 frame (the only per-image Objects365 record of the group) | 69,519 rows: 34,797 `images/v1/patch0/…`, 34,722 `images/v1/patch1/…`, 0 rows of any other patch |
| name scan: every `*.json, *.tsv, *.txt, *.md, *.csv, *.py, *.sh, *.log` under 300 MB in the run repo and `/mnt/d/vsps_papers`, excluding `.git`, `.session_backup/machines/HBT1/`, `.session_backup/2026-10-27/a1_precheck/raw/`, the Objects365 folder, `gt_cache.json`, `key.json`, `assignment.json`; pattern `objects365_v[12]_<8 digits>` or `images/v1/patch<N>/` | 6 files: the B frame, `scripts/b_pa1/b_pa1.py`, `scripts/b_pa1/b_pa1_mid.py` and three copies of `b_pa1.py` (snapshots and the M1 mirror). Under this v1-only pattern every match names patch0 or patch1; **0 matches name patch 2 or higher.** A wider pattern (`images/v[12]/patch…`, judge J2 of CC-463) also finds `images/v2/patch2/c.jpg` in `scripts/b_pa1/b_pa1.py` l.565, a synthetic self-test fixture, not a record of a real image. `xargs` returned 123 and stderr was not kept, so the scan was repeated (next row) |
| second name scan, 2026-11-18T20:11:33Z to 20:16:05Z, same pattern and file types, also excluding `data/human_eval/`, `data/object_gold/`, `data/supervision*`, every `/mnt/d/vsps_papers/*/paper/` folder, every `2026-11-12_a_e3_arm` folder and `b_pa1_lists.json`; stderr kept | 30,421 files scanned; 0 `find` errors; 0 `grep` errors, so `xargs` rc 123 comes only from batches with no match (grep exit 1). 7 files match: the same 6, plus the v1 draft, which names the archive layout. **0 group records name an image of patch 2 or higher** |
| not covered by either scan | `.session_backup/machines/HBT1/` (barred; B's host, which received only patch-0/1 images by B's run doc), the investigator's Google Drive, and the home folder (barred). Both are covered for Objects365 only by the download record: PI-1102g named three files; the only later Objects365 fetch on the LOG is PI-1109i (2026-11-09), which let B's host stream listed members of patch0.tar.gz and patch1.tar.gz into tmpfs; no LOG line records a fetch of patch 2 or higher |
| owner register `manuscript/prereg/2026-11-02_c_pvr_tier1/c_pvr_owners.json` (sha256 `0cf330d3…`; 40 owners, 155 lists) | no owner draws from Objects365 train; "Objects365 v2 val" is listed as B's sealed one-look set |
| Objects365 val | never downloaded (B's sealed set); not used here |
| the train annotation file | parsed by B-PA1 code to build the patch-0/1 frame; no per-image record of another patch was written (frame count above). The annotations of the pool images were therefore inside a file the group parsed, but none was written, printed or scored |

**Reading.** On the records above, no image of patch 2 or patch 3 has been downloaded, decoded, embedded, hashed or scored by any study of the group. The scopes not scanned and the owners not checked by near-copy (§5.2 step 3) mean that no file and no paper sentence states this absolutely (PI-1110n); the paper wording is "by our records, no earlier study of ours had downloaded" (§7.9). The pool size (about 69,000 images) is inferred from patches 0 and 1 (34,798 and 34,723 archive members); the true member counts of patches 2 and 3 are recorded on arrival, and block 0 stops with FAULT if fewer than 32,000 images survive (§5.2 step 4). Cross-dataset near-copies (Objects365 and COCO or Open Images both draw on Flickr) are not excluded by this argument; block 0 removes near-copies of the caches of Annex C by the group's registered near-copy rule (§5.2).

### 1.4 Development pilot on the K2 captions (run before the commit; it fixes the primary truncation only)

Ruling CC-463 (J3 B3, coordinator decision (c)). Run document: `A_CONFIRM_PILOT_RUN_DOC_2026-11-19_v2.md`.

- **Data:** `k2_seed1.json` sha256 `2485ef58b865a7f824b2821f78dad6603a3418cee6f6e5f878e6587ab7716535`, `k2_seed2.json` sha256 `ac320fe84f62bca22c6d3a9e319a1380a6e1dda618e87d0abd559f2980e17977` (CHAIR-500, n 495, LLaVA-1.5-7B, K2 sampler), CHAIR gold as K2 (`e1_chair_count.load_gt` on the registered COCO annotations zip, sha256 `031296bb…`). Development data only. No Objects365 file, no pool image.
- **Compute:** T1 and T2 per §2; X = the truncated seed-1 caption, B = the seed-2 caption (the reverse of K2's X and B labels, as in §2: C1 = seed 1, C2 = seed 2), through `pair_arrays`/`stats` unchanged. Report, for T1 and for T2: M ratio = ΣM_X / ΣM_B over the scored images; the share of images where the truncation lowers M; raw, mcp, sent, rand, gap, plant, trf with 95% percentile intervals (5,000 paired resamples, `default_rng(0)`); per-image σ of mcp = bootstrap SD of mcp × √n.
- **Decision rule, fixed now:**
  - PRIMARY = T1 if its dev M ratio <= 0.92 AND dev raw >= +1.0;
  - else T2 if T2 meets both;
  - else STOP: no registration, design back to the panel.
  - If the dev 95% CI of mcp under the chosen truncation excludes 0: STOP and back to the panel (the control shows bias on dev).
- **Not set by the pilot:** sizes (carve 8,000; test = every kept image after the carve, §5.2, §5.3), margin, thresholds, the 0.98 bar, models, sampler, seeds, gold map rule, SESOI ±1.0 (E1). The planning σ = max(23.0, dev σ_mcp × 1.25) and the §7.8 admission figures recomputed from it are printed in the slot for the record only.
- **Stop condition:** one run, on a rented host (PI-1111j), CPU only, cap 1 h. Output json pinned on the LOG. No second dev set, no re-run except a FAULT re-run. Label: "development record (K2 captions), post hoc to K2".

<!-- PILOT SLOT begin: filled once, by key, from a_conf_pilot.json before the commit; no other text of this file is filled from data -->
- Pilot record: `.session_backup/2026-11-19/a_conf_pilot/run/a_conf_pilot.json` sha256 `636c94f1ad4e886f65b6991932311ba9a7f69175769e9c9fbac12f2b25fbf134`, LOG `OPS-1119ah-aconf-pilot-go`; script `scripts/a_conf/a_conf_pilot.py` sha256 `36a7e4b453b45067696b10f3b483ded599a5192c11b01d5b24b03b83e6f8ca5d`, `scripts/a_conf/a_conf_trunc.py` sha256 `60f51a91f5e59677dd304b3eeb964c8e8a3fd8507106f2ffffe016f20e012386`; n = 495.
- T1: M ratio 0.912; share lowered 0.277; raw 4.015 [1.5, 6.474]; mcp 1.356 [-0.538, 3.18]; gap 1.297; plant 10.249; σ_mcp 21.099.
- T2: M ratio 0.673; share lowered 0.614; raw 15.411 [12.764, 18.013]; mcp 1.959 [-0.091, 3.925]; gap 9.148; plant 8.116; σ_mcp 22.884.
- **Primary truncation T\* = T1** (rule above); the other truncation is the secondary S-alt (§7.6). Planning σ 26.37; admission at n_test 60,000, b = 0 / 0.30: 0.96 / 0.85 (record only).
<!-- PILOT SLOT end -->

## 2. Arms and comparisons

For each model m and image i, two independent sampled captions: **C1** (seed 1) and **C2** (seed 2), same sampler and prompt. They are exchangeable draws of one system, so any true difference in object choice between them is zero.

- **Truncations.** Split a caption into sentences with `re.split(r"[.!?]+", caption)`, keeping non-empty pieces (the splitter of `score_k2_n9.per_image_ext`); let s be the number of pieces. **T1:** if s ≥ 2, the text up to the start of the last piece; otherwise the caption unchanged. This emulates stopping one sentence earlier, the mechanism by which the shortening methods of E1 gained precision. **T2:** if s ≥ 2, the text up to the start of piece ⌈s/2⌉ + 1 (the first ⌈s/2⌉ pieces kept); otherwise the caption unchanged. Both are the functions of `scripts/a_conf/a_conf_trunc.py`, written and pinned for the pilot (§1.4) and imported unchanged by the scorer.
- **Primary truncation T\*:** T1 or T2, as the PILOT SLOT of §1.4 states.
- **S1 = C1 shortened by T\*.**
- **Primary comparison:** S1 ("method") against C2 ("comparator"). Raw precision should rise because later mentions are less often correct (assumption A2 of Section 4.1); the count controls should remove the rise because object choice is unchanged in expectation.
- **S1⁺ (planted object-choice gain, the positive control):** S1's per-image class list with its first class outside the gold replaced by a gold class S1 does not mention, when both exist; otherwise unchanged. The class count is unchanged; only the per-image `tp` list changes (no text is edited).
- **Reverse orientation S2 vs C1** (S2 = C2 shortened by T\*) and the **other truncation** are secondary rows (§7.6).
- **Not used as the primary:** the average of the two orientations. On every image where both truncations leave the same matched count, its two terms cancel exactly, so part of it is zero by construction (design note §3, D4).

## 3. Models (pins copied from `manuscript/prereg/2026-10-19_a_n2_lvlm_gold_ladder.json`, sha256 `d5714e2b…`, key `models`)

| key | hub id @ revision | licence | dtype | batch | processor kwargs | role |
|---|---|---|---|---|---|---|
| `llava15_7b` | `llava-hf/llava-1.5-7b-hf@b234b804b114d9e37bb655e11cbbb5f5e971b7a9` | Llama 2 Community License | float16 | 8 | – | primary backbone: the E1 baselines and K2 are this family; K2 gives the development standard error |
| `qwen25vl_7b` | `Qwen/Qwen2.5-VL-7B-Instruct@cc594898137f460bfe9f0759e9844b3ce807cfb5` | Apache-2.0 | bfloat16 | 4 | min_pixels 262,144; max_pixels 1,048,576 | second family; enters the test family only through its own rehearsal (§7.5) |

Every snapshot file is checked against the A-N2 file hashes before loading (A-N2 `models.*.files`). `trust_remote_code` is False. Loader: `decode_hf_vlm.load()` (A-N2 decoder `scripts/lb/decode_hf_vlm.py`, sha256 `e2de1881…`), unchanged. The N9 harness `decode_llava.py` is not used.

## 4. Prompt and decoding (identical for both models and both seeds)

- **Prompt:** "Please describe this image in detail." (the CHAIR-500 question of E1, K2 and N9), one user turn with the image, through the model's own chat template (`apply_chat_template(add_generation_prompt=True)`), as `decode_hf_vlm.make_generate` builds it.
- **Sampler:** `do_sample=True`, temperature 1.0, top-p 1.0, top-k 0, repetition_penalty 1.0, num_beams 1, `max_new_tokens` 512 (the K2 sampler). Every other setting from the snapshot's `generation_config.json`, recorded.
- **Seeds:** 1 and 2. Each fixed slice of the manifest order is seeded with `torch.manual_seed(seed * 1000003 + index of the slice's first image)` (the K2 rule), so a resumed run repeats its draws.
- **Batching:** fixed slices of the registered batch size (8 and 4); the same slices for both seeds.
- **Text:** tokens up to the first EOS, `skip_special_tokens=True`, stripped; `n_tokens` and `hit_max` recorded per caption (descriptive; no exclusion).

## 5. Sets

### 5.1 Pool

The members of `train/patch2.tar.gz` and `train/patch3.tar.gz` of the Objects365 v2 release, from the public KS3 bucket used under PI-1102g (`dorc.ks3-cn-beijing.ksyuncs.com/data-set/2020Objects365数据集/train/`; not verified as the official host, disclosed as in OPS-1102b-p4-done), fetched by the host directly, with size, gzip check and sha256 recorded on arrival. Each pool image must have an `images[]` row in `zhiyuan_objv2_train.json` (from `zhiyuan_objv2_train.tar.gz`, sha256 `d5c10d84863718a332421c2aeaa0563a1dc3d6ce9c4b20f680cb4dd239da8e21`, the file already logged by B) whose `file_name` is `images/v1/patch2/…` or `images/v1/patch3/…`. Licence terms as recorded for B: academic use only; annotations CC BY 4.0; images are not redistributed. **Downloading patches 2 and 3 needs the investigator's yes (a data-licence item; §11 Q-PI-1).** After the commit of this registration, patches 2 and 3 of Objects365 train are added to the owner register as A-CONF's (carve, test, reserve), so that no later study draws from them unknowingly.

### 5.2 Block 0: order, exclusions, split (before any decode)

Block 0 runs on the rehearsal host, except the commit of its lists (laptop, gatekeeper). **No feature cache of a test-role owner travels to a rented host:** several caches belong to test-role sets (for example OV-test, KTVIC test, Karpathy test), and C-CONF binding 2 and ruling CC-295 (ruling 12) keep such material off hosts without its own token. Only the lists and the block-0 record travel from the host to the laptop.

1. **Order (host).** Pool images sorted by `sha256("a-conf-o365|" + file_name)` ascending.
2. **Host walk.** Take every image of the order and drop an image if:
   - (i) it has no annotation row, or no box of any of the 365 categories;
   - (ii) it cannot be opened or decoded as RGB;
   - (iii) its Objects365 id is in the B frame (impossible by patch; checked);
   - (iv) its byte sha256 equals that of an image earlier in the order.
   
   For every image left, the host computes the near-copy rows of `build_memory.features` (file sha256, pHash, dHash, their mirrored versions, SSCD descriptor; code unchanged). The rows file (custody data: no image, caption or gold) stays on the host for step 3.
3. **Host near-copy check (a custody check, not a test or a score; on the rehearsal host, PI-1111j).** Drop an image if:
   - (v) it is a near-copy, under the group's registered rule (`build_memory.near`: min(pHash, dHash) Hamming ≤ 10 with mirrored hashes AND SSCD cosine ≥ 0.5, or equal sha256), of any image in a feature cache of Annex C.
   
   The caches are the files listed in Annex C (path, sha256, row count, owner, role), fixed in this registration (Annex C below; `scripts/a_conf/annex_c_caches.tsv`), re-hashed at the code read and committed with the code before block 0; no other file is opened. Annex C excludes the never-list folders of the RULES, every A-E3 folder (hold H-2), every Paper A held-zone file (hold H-1), and keeps one copy where machine mirrors hold equal-sha256 copies of a cache. Only caches of owners with no test role in the owner register travel to the host. Each is listed by name, sha256 and row count before the push. Every test-role owner, and every owner that overlaps a test-role set, is listed by name as "not checked by near-copy". The output is counts per cache and the dropped pool file names only. An owner with no such cache (status "deferred" in the owner register) is listed as "not checked by near-copy". This step runs on the rehearsal host (PI-1111j; the C-CONF precedent of CC-450 X1).
4. **Count.** K-pool: FAULT if fewer than 32,000 images are kept after steps 2–3; nothing is then decoded.
5. **Split (host):** the first 8,000 kept images, in order, are the **carve** (rehearsal set); every later kept image is the **test set** (its size n_test is printed in the block-0 record and fixed by the commit of step 6).
6. **Freeze:** two lists (`a_conf_carve_ids.txt`, `a_conf_test_ids.txt`: Objects365 id, file name, image sha256) and a block-0 record (counts by exclusion reason, the reserve file names of §5.3, the Annex C cache list with counts per cache, the pool archive shas, n_test) are pulled, hashed, and committed by the gatekeeper with a LOG line **before any decode**. Then, before any carve decode, the rehearsal host writes the per-image gold of the 8,000 carve images only (the gold builder accepts a frozen list and refuses any other), and deletes both patch archives, every extracted pool image whose file name is not in `a_conf_carve_ids.txt`, the annotation archive and `zhiyuan_objv2_train.json`. It then lists every image file under its work and data folders, outside the synthetic dry-run fixture folder named in the run doc, and checks that each one's sha256 is in the carve list and that no patch archive and no `zhiyuan_objv2_train.*` file remains; the counts go to an OPS line. Test images, the archives and the annotation file return only on a test host after the token. The block-0 rows file and the Annex C caches are deleted from the host at the same time.

Block 0 computes pixel hashes and SSCD copy descriptors of every pool image, test images included. SSCD is a copy-detection network, not a captioning model, and its output reveals no caption, gold or score. Together with the box-presence check of exclusion (i), this is the only contact with test images and their gold before the token, and it is the registered exception of binding 2 (§11 Q-J2).

**Annex C (filled in v3; the full table, one row per owner of the register with its source, is `scripts/a_conf/annex_c_caches.tsv`, sha256 `31c1684ebd1da2c8251c98a655aba372cd5afdb4b0204ca348be197002a2ca11`; the code read re-hashes each file and commits the tsv with the code before block 0).** One row per cache: path, sha256, row count, owner, role (non-test only). Excluded by rule: the never-list folders of the RULES, every A-E3 folder, every Paper A held-zone file, every cache of a test-role owner or of an owner that overlaps a test-role set, every equal-sha256 mirror copy after the first. Sources: the owner register `c_pvr_owners.json` (`0cf330d3…`, 40 owners) and the LOG lines named in the tsv. A cache travels only if every owner the register maps to it is a non-test owner that overlaps no test-role set; where the record does not settle an owner's role or a cache's origin, the owner is not checked.

| path | sha256 | rows | owner | role |
|---|---|---|---|---|
| `.session_backup/machines/M1/root/outputs/w25/feats_ut.npz` (the M3 mirror has the equal sha256 and is not listed) | `17d3ebf07ebf95bcd0c8bf123ff65fb8f2df65c52cd4e17ac492e05976b98c1d` | 2,402 | `ut2402` | training: UIT-ViIC train Gate-1 pool of the GRL pilot; 0 ids in the exclusion.json sources, Karpathy val or the C-EN test lists (`2026-10-27_grl_pilot/PILOT_RULE.md` l.35–42), 0 ids in A-T3's `val2017_ids.txt`; it holds 88 "A-touched" ids, which that record calls training-side facts, not test exposure (l.42) |
| `~/c_pvr_w25_in/of_h_bdt1_739.npz` | `10a49f179a9e86b638964a2b94d7f87d7d84fc65504b56ac71a236257fd93775` | 739 | `h_bdt1_739` | KTVIC training images (BD-T1 H and T2); a near-copy owner of the C-CONF registration (CC-450 X1) |
| `~/c_pvr_w25_in/of_ktvic_dev299.npz` | `be2b121bf795b1b1aac9ef0d948a21754aad45f1e72b24d6f55c1a1ede9c5604` | 299 | `ktvic_dev299` | development; a near-copy owner of the C-CONF registration |
| `~/c_pvr_w25_in/of_openviic_dev_c1.npz` | `cfbf24f9d88adcd61c3c9fd62afb12d567beac1b602bd8fe51246a741f489bf4` | 1,836 | `openviic_dev_c1` | development (C stage-1 spent OpenViIC dev); a near-copy owner of the C-CONF registration |

The three `of_*.npz` files are those of the owner-feats manifest `c_pvr_owner_feats.json` (`8f707edd…`, LOG OPS-1103c-owner-feats). In all, 5,276 cache rows travel. **Not checked by near-copy (36 owners, each with its reason in the tsv):** the test-role owners `karpathy_test_5000`, `kv5000`, `ktvic_test_558`, `openviic_test_2001`, `uitviic_test_231`, `a_t3_val2017`, `pascal50s_a`, `xm3600_all`; the owners that overlap a test-role set `nocaps_val_4500` (43 XM3600 rows), `refused_ktvic_dup` and the four exclusion.json refused sets `refused_chair500`, `refused_coco2500`, `refused_cv295`, `refused_pope500`; the owners whose only caches also hold test-role or refused rows `coco_gap_val2014_734`, `coco_restval_b4`, `m0_dev_touched_3454`, `uitviic_train_pool`, `uitviic_val_924`; `t2_2000` (the record gives it both a rehearsal and a test-set role), `vitextvqa_dev` (`2026-10-29_l1b/l1b_split.json` splits it into an exploration and a confirm part) and `oiv7_val_41164` (cache origin not established, LOG OPS-1104c-cc250r2-erratum); `flickr30k_c_t3_carve` (id join, no cache); and the 13 owners with status "deferred" (no cache). The images of these sets, and every COCO, Open Images and Flickr image among them, are therefore not compared with the pool.

### 5.3 Test set

The n_test images of `a_conf_test_ids.txt`. All of them are decoded and scored; no subsetting after the freeze. The test set is not a sample: it is every kept pool image after the carve (route (a) of ruling CC-463 J1 B4; the full-datasets rule, PI 10-26), so its size is set by the pool and the registered exclusions, not by power or budget. Every pool image in neither list (the images excluded in block 0) is the reserve: named in the block-0 record by file name, never decoded, captioned or scored under this registration, and never used as a second test of claim C(m); any later use needs its own registration, which cites this test's result.

### 5.4 Gold

- **Per image:** G_i = the set of COCO-80 classes c such that at least one Objects365 box of image i has a category mapped to c by the gold map. Instance gold only: Objects365 has no reference captions. This is Paper A's "instance gold" family (Section 3.1), not the CHAIR gold of E1. It is built on a host for a frozen list only (the carve on the rehearsal host; the test set on a test host after the token).
- **Gold map (draft; the final file `a_conf_o365_coco80_map.json` is part of the code read and is committed before any decode):** start from passing each of the 365 category names through the CHAIR matcher of `e1_chair_count.py` (`nodes()`, synonyms `data/coco_probe/chair_synonyms.txt` sha256 `b685537b…`). That pass maps 111 categories to 77 classes, none to two classes (to be reproduced by the code read). Then apply the name-level corrections below, under the both-directions consistency rule of CC-170a W2′ (a category enters the gold for class c only if a caption naming its objects would be matched to c).

| Objects365 category | matcher pass | final | reason |
|---|---|---|---|
| Table Teniis paddle | dining table | – | a paddle, not a table |
| Table Tennis | dining table | sports ball | the category is the ball |
| Meat ball | sports ball | – | food |
| Head Phone | cell phone | – | headphones |
| Toilet Paper | toilet | – | not a toilet |
| Trolley | bus | – | Objects365 trolley is a cart; CHAIR's "trolley" is a tram |
| Hair Dryer | – | hair drier | name variant |
| Skiboard | – | skis | name variant |
| Stuffed Toy | – | teddy bear | CHAIR class of stuffed toys |
| Baseball, Basketball, Soccer, Volleyball, American Football, Tennis | – | sports ball | the categories are balls |
| Chicken | – | bird | a caption "bird" for a chicken is correct |

  All other matcher-pass entries stay (for example Desk → dining table, Stool → chair, SUV and Van → car, Hamburger → sandwich, Gas stove → oven, Street Lights → traffic light, Computer Box → laptop, Telephone → cell phone, Urinal → toilet), because CHAIR's own synonyms make the same mapping on the caption side. After the table, all 80 COCO classes have at least one category. The code read checks the full table in both directions once more (every CHAIR synonym against every category name) and may add entries before the commit; after the commit the map is fixed.
- **Matcher on captions:** `e1_chair_count.nodes()` unchanged (CHAIR rules, COCO-80, synonyms).
- **Scored images:** every image of the set (all have at least one box by exclusion (i)). An image with empty G_i is kept: its mentions are all false.

## 6. Runs

### 6.1 Rates (planning; replaced by the measured speed step)

LLaVA-1.5-7B, batch 8, sampling, 512 tokens: 1.2 s per caption (K2 on M2: about 10 min per 500 at batch 8). Qwen2.5-VL-7B, batch 4: 2.5 s per caption (A-N2 planning value 2.26 s at batch 1 for greedy captions, raised for 512-token sampling). A speed step on 64 carve images sets the cap (§9.2). Host prices: the logged RTX 3090 rates 6,788 to 10,058 VND per hour (LOG l.2959, l.1542, l.2227, l.2179).

### 6.2 Block 0 (rehearsal host for steps 1–5; the laptop hashes and commits the lists of step 6)

Before the host step, the coordinator repeats the second name scan of §1.3 (names and counts only) with the wider patterns `images/v[12]/patch…` and `patch[2-9][0-9]*\.tar`, lists fixture hits as fixtures, and logs it. Host: code and SUMS check; host bundle; venv from the pinned freeze (`pip freeze | sha256sum` equal to the pin); the 16-image synthetic dry run of §10.3; push of the Annex C caches (sha256 checked); fetch of the two patch archives and the annotation archive with size and sha256 recorded; §5.2 steps 1–2. Host: §5.2 steps 3–5; the lists and the block-0 record are pulled. Laptop: hash and commit (step 6). Output: the two lists and the block-0 record. No decode before their commit. Between the pull and the commit the GPU waits only for the gatekeeper (expected under 1 h); if the wait is expected to exceed the setup time (about 1.5 h), the delete rule of PI-1109g applies.

### 6.3 Block R: rehearsal on the carve (8,000 images)

After the deletion and absence check of §5.2 step 6: parity gate G-par (8 carve images, each model: greedy decode with the A-conf wrapper at `do_sample=False` must equal `decode_hf_vlm` greedy output string for string; a mismatch is a FAULT and a code read). Speed step. Then C1 and C2 for each model (4 runs, 32,000 captions), K-protocol checks (§9.1), one scoring call (§7.11) on the host, and the decision file `a_conf_rehearsal_decision.json` (pulled, hashed, LOG line).

### 6.4 Between the rehearsal and the test

- The decision file is read by one judge (labels recomputed from the file).
- The investigator is asked for the test-look yes, with the decision file's sha256 (FP-3 practice: the look is reserved to him). Recommended: yes if the primary backbone entered; default: no look.
- **Token:** a LOG line holding his yes and the decision sha. If Qwen2.5-VL-7B entered, the same line states whether T-Q starts together with T-L or after T-L ends (§7.4); that choice is not changed later. Without it no test image is staged.
- The rehearsal host is deleted if the expected wait exceeds the setup time (about 1.5 h).

### 6.5 Block T: the test (only with the token)

One host per entered backbone: LLaVA-1.5-7B's host (T-L) starts first; Qwen2.5-VL-7B's host (T-Q), if Qwen entered, starts together with T-L or after T-L ends, as the token line states (§6.4, §7.4 reporting order). Each: setup, SUMS, fetch of the two patch archives and the annotation archive (same shas; each archive streamed with its sha256 taken by `tee`, and only the listed members extracted into tmpfs, the archive never on disk, as under PI-1109i), extraction of the n_test test images by the frozen list (sha256 checked), the per-image gold of the test list only, parity gate G-par on 8 carve images, C1 and C2 decodes, K-protocol checks, one scoring call for its backbone, the result file `a_conf_test_result_<model key>.json` (`llava15_7b` or `qwen25vl_7b`, §3), pull, wipe, delete.

### 6.6 Totals (planning; n_test about 60,000 = a pool of about 69,500 less the carve and about 1,500 exclusions)

Per 1,000 test images: LLaVA 0.67 GPU-h, Qwen 1.39 GPU-h.

| block | content | GPU-h | VND at 6,788–10,058/h |
|---|---|---|---|
| pilot (§1.4) | CPU only, cap 1 h; at most about 3 h of host time if a host is rented for it | 0 GPU decode; at most 3 host-h | at most 20,000–30,000 |
| R (one host) | setup 1.5; block 0 over the whole pool about 1.4; host near-copy check about 0.5; speed 0.2; LLaVA 8,000 × 2 × 1.2 s = 5.3; Qwen 8,000 × 2 × 2.5 s = 11.1; scoring 0.3 | about 20.3 | 138,000–204,000 |
| T-L (host 1) | setup 1.8; LLaVA 60,000 × 2 × 1.2 s = 40.0; scoring 0.5 | about 42.3 | 287,000–426,000 |
| T-Q (host 2, only if Qwen entered) | setup 1.8; Qwen 60,000 × 2 × 2.5 s = 83.3; scoring 0.5 | about 85.6 | 581,000–861,000 |
| **total** | | **about 148.2** | **1,006,000–1,491,000** |
| caps (§9.2) | decode hours × 1.5 plus setups, block 0 and scoring (R 28.5, T-L 62.3, T-Q 127.3) | at most about 218.1 | at most about 2,194,000 |

Wall clock: block R about 20 h; T-L about 42 h, after which LLaVA's result is read and transferred (§7.4 reporting order); T-Q about 86 h, in parallel with T-L or after it, reported when it ends. Storage: patch archives about 7.7 GB, annotation archive 1.34 GB (5.2 GB extracted), two model snapshots about 31 GB; captions under 0.5 GB. The balance was 646,740 VND at 2026-11-18T20:44Z with another host running (LOG INC-1119a), so a top-up is needed before block T.

## 7. Statistics

### 7.1 Per-image rows

`score_k2_n9.per_image_ext(caption, G_i)` unchanged (it wraps `e1_chair_count.per_image`): distinct classes in order of mention `u`, their gold membership `tp`, the sentence groups, mention and word counts.

### 7.2 Estimands (each "S minus comparator", in precision points)

`score_k2_n9.pair_arrays` and `stats` unchanged, with X = S1 and B = C2, per image k_i = min(M_i^X, M_i^B):

- **raw** = 100 (ΣTP_X / ΣM_X − ΣTP_B / ΣM_B);
- **mcp** = matched prefix, 100 (Σ tp of the first k_i classes of X − same for B) / Σ k_i;
- **sent** = sentence tie-average at k_i;
- **rand** = uniform random subset at k_i, exact expectation k_i·TP/M;
- **trf** = residual at X's mean count on B's truncation frontier (E1 `trunc_curve`, K = 12; corpus-level count matching);
- **gap** = rand − mcp, computed per bootstrap draw;
- **plant** = mcp(S1⁺ vs C2) − mcp(S1 vs C2), computed per bootstrap draw.

### 7.3 Interval

Paired bootstrap over images: 5,000 resamples, `numpy.random.default_rng(0).integers(0, n, (5000, n))`, the same draws for every statistic and both models. Percentile intervals: 90% for the equivalence rule, 95% otherwise.

### 7.4 The registered family F (the only gate)

For backbone m, claim **C(m) PASSES** if all four conditions hold on the test set:

| id | condition | rule | role |
|---|---|---|---|
| M1(m) | the count artefact is present and larger than the margin | the 95% lower bound of raw > +1.0, so that the raw difference itself fails the H1 equivalence rule | manipulation check |
| H1(m) | the matched prefix removes it | the 90% interval of mcp lies inside (−1.0, +1.0) (two one-sided tests at 0.05; margin = the registered SESOI of E1, +1.0 point) | specificity, the primary claim |
| H2(m) | the order-free alternative does not | gap ≥ +1.0 and its 95% lower bound > 0 | comparison with an alternative |
| H3(m) | the matched prefix still sees a real gain | plant ≥ +1.0 and its 95% lower bound > 0 | sensitivity |

**Labels per condition:** PASS as in the table. For H1: FAIL if |mcp| ≥ 1.0; UNRESOLVED otherwise. For M1: FAIL if the 95% lower bound of raw is at or below +1.0. For H2, H3: FAIL if the point is below +1.0 or the lower bound is at or below 0.

**Claim verdict:** PASSES if M1, H1, H2, H3 all PASS. FAILS if H1 FAILS (|mcp| ≥ 1.0), whether or not M1 passes: a matched-prefix difference outside the margin is evidence against the control even when no artefact larger than the margin is present (CC-463 J3 N2). Otherwise INCONCLUSIVE if M1 fails (no artefact larger than the margin to remove) or H1 is UNRESOLVED. FAILS otherwise.

**Multiplicity.** C(m) is an intersection-union test: it passes only if every condition passes, so its error rate is at most the largest single-condition level (0.05). The two backbones are reported separately; no family-wise statement is added across them. Only F rows may be called confirmatory.

**Primary backbone:** LLaVA-1.5-7B. The look takes place only if C(LLaVA) entered (§7.5).

**Reporting order (benchmark pre-read edit E2).** C(LLaVA)'s verdict is final when its own test block (T-L) ends: its result file is pulled, hashed and logged, read by one judge, and transferred into Paper A by §7.9 without waiting for Qwen2.5-VL-7B. Qwen2.5-VL-7B, if it entered at the rehearsal, is a second backbone, decoded and scored on its own host (T-Q) in parallel with T-L or after it, with its own result file; its row is added to Section 3.3 when T-Q ends. No Qwen result, of any kind, changes C(LLaVA)'s verdict, its interval or its sentence. Which backbones enter, and that T-Q runs, are fixed by the rehearsal decision file and the token. Whether T-Q starts together with T-L or after T-L ends is written on the token line (§6.4) and is not changed later; T-Q is never started, stopped, delayed or re-timed because of LLaVA's test result. **If C(Qwen) FAILS**, its failed condition with its numbers is printed in the Section 3.3 main text beside LLaVA's verdict (§7.10) with the Qwen sentence of §7.9, and every place that states LLaVA's PASS (contribution 3, the abstract clause if used, Section 11, the cover letter) states in the same sentence that the same registered test failed for Qwen2.5-VL-7B, so that count removal is described as shown for one of two model families only.

### 7.5 The rehearsal rule (fixed before any carve decode)

For each backbone m, on the carve (8,000 images):

1. **Carve conditions:** M1, H2 and H3 PASS at carve size (rules of §7.4).
2. **Share of replicates:** B_r = 2,000 resamples of size n_test drawn with replacement from the 8,000 carve images, `numpy.random.default_rng(1).integers(0, 8000, (2000, n_test), dtype=int32)`, one matrix for both backbones. With SE_t(x) = the carve bootstrap SD of statistic x (§7.3) × √(8,000 / n_test), replicate b passes C(m) when |mcp_b| ≤ 1.0 − 1.645·SE_t(mcp), raw_b ≥ 1.0 + 1.96·SE_t(raw), gap_b ≥ max(1.0, 1.96·SE_t(gap)) and plant_b ≥ max(1.0, 1.96·SE_t(plant)). These replicate thresholds are the registered normal approximation of the percentile rules of §7.4. P_m = the share of passing replicates. **Required: P_m ≥ 0.98.**
3. No margin for a drop from development to test is added: carve and test are one random split of one pool, so no shift is expected between them.

**Entry.** C(m) enters the test family iff 1 and 2 hold. **The look takes place only if** C(LLaVA) entered and the token exists (§6.4). Qwen2.5-VL-7B is decoded on the test set only if C(Qwen) entered. Otherwise the test set is not decoded for that backbone, and its carve rows are reported as development rows with the sentence "not taken to test (rehearsal bar not reached)".

The decision file prints, per backbone: every §7.2 statistic on the carve with its intervals, each condition's label at carve size, SE_t per statistic, P_m, the status (ENTERED / NOT ENTERED with the failing item), and every secondary of §7.6 on the carve as a development row with no rule.

### 7.6 Secondaries on the test set (no gate; each "secondary, no family-wise error control")

| id | row | rule (label only) |
|---|---|---|
| S-sent(m) | sent, S1 vs C2 | the H1 rule |
| S-trf(m) | trf, S1 vs C2 | the H1 rule |
| S-rev(m) | M1, H1, H2, H3 with S2 = C2 shortened by T\*, against C1 | §7.4 rules |
| S-alt(m) | the four conditions under the truncation that is not T\* (T1 or T2, §2) | §7.4 rules |
| S-cal(m) | C1 vs C2 without truncation (the K2 design on the test images), mcp, sent, rand | K2 admissibility: |x| ≤ 0.5 and the 95% interval covers 0 |
| S-desc(m) | per run: CHAIR_i, CHAIR_s, recall, mean M, mean k, words, hit_max count; share of images where T\* lowered the class count | printed |

### 7.7 Assumption check

A2 (salience ordering) is checked by M1 itself and, descriptively, by the truncation frontier of C2 (precision of the first k classes, k = 1..12), printed per backbone.

### 7.8 Power (planning values, fixed with the design; normal approximation)

- **Development standard error.** K2 matched prefix at n = 495: SE = (1.699 + 1.92) / 3.92 = 0.923, so σ = 0.923 × √495 = 20.5 points per image.
- **Inflation.** Truncation T1 lowers k: the E1 shortening methods had M ratios 0.81 to 0.87, so k is assumed to fall by up to 20%, σ × √1.25 = 1.118 (σ = 23.0). Objects365 and Qwen2.5-VL have no development record: a further 1.25 is carried as an unmeasured allowance (σ = 28.7). The pilot (§1.4) measures σ for LLaVA on CHAIR-500 under T1 and T2; its planning σ is printed in the slot for the record only.
- **Bias.** The bias b of mcp is an assumption: no development record supports b ≤ 0.5 (E1's four shortening pairs gave −1.23, −1.23, +1.08, −0.20, with unknown truth).
- **Chance the rehearsal admits a backbone** (rule §7.5 item 2, carve 8,000), at b = 0 / 0.15 / 0.30 / 0.50:

| n_test | σ 20.5 | σ 23.0 | σ 28.7 |
|---|---|---|---|
| about 60,000 (planning) | 1.00 / 0.99 / 0.96 / 0.80 | 0.99 / 0.97 / 0.91 / 0.72 | 0.92 / 0.89 / 0.79 / 0.58 |
| 40,000 | 0.99 / 0.98 / 0.92 / 0.70 | 0.97 / 0.95 / 0.86 / 0.61 | 0.86 / 0.81 / 0.69 / 0.46 |
| 24,000 (the K-pool floor) | 0.97 / 0.94 / 0.82 / 0.52 | 0.92 / 0.87 / 0.72 / 0.42 | 0.67 / 0.62 / 0.49 / 0.28 |

  **The rehearsal bar, not the test, is the binding constraint.**
- **H1 power at the test, bias b of mcp:** at n_test about 60,000, 1.00 at b ≤ 0.50 for σ 20.5 and 23.0, and 1.00 for σ 28.7; at the floor of 24,000, σ 28.7: 0.98 at b = 0.30, 0.85 at b = 0.50.
- **M1:** expected raw gain = slope × −ln(M ratio) ≈ 33 × 0.16 ≈ +5 points for LLaVA (E1); for Qwen2.5-VL, whose captions are longer, one sentence is a smaller share and the gain may be about +2. M1 passes on the test if the 95% lower bound exceeds +1.0, i.e. if the gain is at least 1.0 + 1.96 × SE(raw): about +1.4 at n_test 24,000 (SE about 0.2) and about +1.25 at 60,000 (SE about 0.13). At the carve (8,000; SE about 0.35) the carve condition needs raw of about +1.7 or more, so Qwen's entry is marginal if its gain is near +2.
- **H2:** in E1 the random subset kept 81% of the raw gain (2.76 / 3.41), so gap ≈ +4 for LLaVA; power about 1.
- **H3:** the planted gain counts on every image whose first non-gold class lies within k_i; K3's analogous replacement gave +8.7 to +12.5; power about 1.
- These are planning values. The true standard errors and the true bias are unknown until the carve is scored (chưa đo).

### 7.9 Sentences for Paper A, fixed now (filled from the result file by key, each with a `<!-- src -->` comment)

In every template, {shortening} is "removing the last sentence" if T\* = T1 and "keeping only the first half of the sentences" if T\* = T2.

| outcome | Section 3.3 sentence (replaces "No count-control result in this paper is therefore confirmatory.") | may enter |
|---|---|---|
| C(LLaVA) and C(Qwen) PASS | "In a registered test on {n_test} Objects365 images that, by our records, no earlier study of ours had downloaded, {shortening} of one sampled caption raised raw precision against an independent full caption of the same model by {raw_L} (LLaVA-1.5-7B) and {raw_Q} points (Qwen2.5-VL-7B); under the matched prefix the difference was {mcp_L} [{ci90_L}] and {mcp_Q} [{ci90_Q}], inside the registered ±1.0-point margin, the uniform random subset kept {gap_L} and {gap_Q} points more of the artefact, and a planted object-choice gain was detected ({plant_L}, {plant_Q}). The matched prefix thus passed a registered test of count removal under a sentence-deletion null, in which the shortened caption is a prefix of an independently sampled caption of the same model; it was not tested on real method pairs, and the reporting proposal of Section 3.7 remains untested." | Section 3.3, contribution 3, abstract (one clause), Section 11 |
| C(LLaVA) PASSES; Qwen not entered, not passing, or still running (E2: LLaVA's sentence enters when T-L ends) | the same for LLaVA-1.5-7B, then "for Qwen2.5-VL-7B the test {was not run (rehearsal bar not reached) \| is still running; its registered result is added here when it ends, whatever it is \| was INCONCLUSIVE: {failed condition and its numbers} \| FAILED: {failed condition and its numbers}, so count removal is shown for one of the two model families only}." If C(Qwen) later PASSES, the sentence of the row above replaces this one; LLaVA's numbers and verdict are unchanged. | Section 3.3, contribution 3 with the backbone named, Section 11 |
| C(LLaVA) FAILS | "FAIL: in a registered test on {n_test} Objects365 images that, by our records, no earlier study of ours had downloaded, {the matched prefix left {mcp_L} [{ci90_L}] points of the count artefact, outside the ±1.0-point margin \| with no count artefact above the margin ({shortening} raised raw precision by {raw_L} points, with a 95% lower bound not above +1.0), the matched-prefix difference was {mcp_L} [{ci90_L}], outside the ±1.0-point margin \| the uniform random subset removed as much of the artefact as the matched prefix ({gap_L}) \| a planted object-choice gain was not detected ({plant_L})}. No count-control result in this paper is confirmatory." | Section 3.3, Section 11, and the abstract's count clause gains "and a registered known-null test of count removal failed". **Dependent sentences (benchmark pre-read edit E1), if the FAIL is by H1 (with or without M1) or by H3:** the same edit aligns three sentences of `sec3_measurement_setup.md` (paper commit `ad9e69b`), each by an exact OLD string: (a) l.34, "the primary control of the re-scoring protocol; post hoc, Supplementary S3" becomes "a candidate control that failed its registered known-null test of count removal, this section; post hoc, Supplementary S3"; (b) l.40 (the E1 application paragraph), after "against +3.41 raw." the sentence "Because the matched prefix failed its registered known-null test of count removal (this section), its values here are post hoc descriptions, not count-controlled gains." is added; (c) l.63 (Section 3.7, column 2), "the per-image control of Section 3.3 for selection and decoding methods" becomes "a per-image count control for selection and decoding methods (none in Section 3.3 has passed a registered test)". No other control is promoted in their place. A FAIL by H2 alone (the matched prefix removes the artefact, but the random subset removes as much) leaves (a)–(c) unchanged. |
| C(LLaVA) INCONCLUSIVE (M1 fails with \|mcp\| < 1.0, or H1 UNRESOLVED; §7.4) | "In a registered test on {n_test} Objects365 images that, by our records, no earlier study of ours had downloaded, {{shortening} raised raw precision by {raw_L} points, with a 95% lower bound not above the registered +1.0, so count removal could not be shown \| the matched-prefix difference {mcp_L} [{ci90_L}] was not resolved against the ±1.0-point margin}. No count-control result in this paper is confirmatory." | Section 3.3, Section 11 |
| rehearsal not passed for LLaVA | "A registered test of the matched prefix on Objects365 images that, by our records, no earlier study of ours had downloaded did not reach its rehearsal bar ({failing item}); the test images were not decoded. No count-control result in this paper is confirmatory." Carve rows go to Supplementary S3 as development rows. | Section 3.3, Section 11 |

Dependent sentences to align by the paper's own text chain (not by this file): `sec1_introduction.md` l.11, the matching sentence of `sec11_limitations_ethics.md` (l.36 per benchmark r1), the contributions list, the abstract, the cover letter, and Paper A's data-availability and declarations sentence (Objects365 v2 train patches 2–3, from a third-party bucket not verified as the official host, academic use only, annotations CC BY 4.0, images not redistributed; committed lists hold ids, file names and sha256 only; A-CONF captions and per-image rows are not deposited). Any transfer into sec11, the abstract or sec1 runs under CC-429 ruling 13 (locations and counts only toward the investigator; held-value checks before delivery). Section 3.7 stays "untested" in every branch. No file states C5 3 → 4 as secured.

### 7.10 What is reported if a rule fails

Every F row is printed with its estimate, interval, rule and label in Section 3.3 (main text), whichever way it falls. A FAIL or INCONCLUSIVE verdict is never moved to the supplement alone. Secondary rows never replace a failed F row.

### 7.11 Order of scoring (binding)

Rehearsal: (1) K-protocol checks; (2) all carve runs scored in one call; (3) decision file hashed and logged. Test, per backbone on its own host (§7.4 reporting order): (1) K-protocol checks; (2) H3 and S-cal; (3) family F; (4) secondaries. The scorer runs once on the carve and once per backbone on the test set; a second call for a set and backbone with an existing decision or result file is refused.

## 8. Controls (same decodes; CPU)

- **Positive control:** H3 is inside the family. It shows that the matched prefix is not blind: a control that always returned zero would pass H1 and fail H3.
- **Placebo:** S-cal repeats the K2 design on the test images (secondary).
- **What the controls do not show:** that the matched prefix ranks real methods correctly. The planted gain is built from the gold, and the null is built from one model's own draws. Real method pairs stay out of scope (design note D2).
- **Where the confirmatory weight sits.** H1 carries it. The other three conditions are not independent evidence about the control:
  - M1 is a manipulation check.
  - H3 is positive by construction; it only rules out a blind control.
  - H2 follows largely from salience ordering. When S1 names fewer classes than C2 (k_i = M_i^X), `pair_arrays` gives `tx_rand` = `tx_pref`. On those images the gap reduces to the comparator's own prefix advantage, 100·(tb_pref − tb_rand)/Σk_i, which is assumption A2 measured on C2. H2 therefore shows that the order-free alternative fails under this null, for the reason the paper states; it is not a second test of the matched prefix.
  
  A reader who credits only H1 still has a registered known-null validity test of count removal.

## 9. Stop rules, caps, custody, monitoring

### 9.1 Kill gates (any failure makes the run invalid; it is re-run before scoring, and the failure is disclosed)

- K-pins: every snapshot file, the decoder, the scorer, the map, the lists, Annex C and the freeze equal their pins.
- K-protocol: per run, the same image sha256 per image, the same prompt-ids sha256, sampler, seeds, slices and batch size; caption count = list length.
- K-par: the parity gate G-par (§6.3).
- K-pool: block 0 keeps at least 32,000 images (§5.2 step 4).
- K-custody: no test image on any host before the token, **except** during block 0 steps 1–5 on the rehearsal host and until the deletion of §5.2 step 6 (the registered exception of binding 2: sha256, pixel hashes, SSCD, the RGB check and the box-presence check of exclusion (i) only; on the rehearsal host the per-image gold is built for the carve list only). After the freeze commit (§5.2 step 6), the test images, both patch archives and the annotation file are deleted from that host and checked absent as §5.2 step 6 states, before any carve decode. No feature cache of a test-role owner is pushed to any host (§5.2).

### 9.2 Compute caps

Per block, cap = 1.5 × (measured seconds per caption from the speed step × captions of the block) + setup. A cap stop is final for that block. A block R cap stop means no test. A test-block cap stop means "not completed", reported as such, and the backbone's claim is not tested.

### 9.3 Custody

Images on hosts only, under a lock, wiped at the end (`/dev/shm` or a 0700 folder). Annotations: the archive goes to the host; the per-image gold is built there (for the carve on the rehearsal host, for the test set only on a test host after the token) and never committed. Captions are pulled only as the run files the scorer needs, kept outside the repo, never committed, never deposited. No host name or address in any file.

### 9.4 What may be opened while a run is going

Counts, progress, timing, FAULT and STOP lines. No caption, gold or score before the scoring call.

### 9.5 Deviations

Any deviation gets its own OPS line with the reason and the registered check that still catches errors. A deviation that changes a rule, threshold, set, model, sampler or map is not allowed after the commit of this registration; it needs a new registration before data.

## 10. Code

### 10.1 To write (`scripts/a_conf/`)

- `a_conf_trunc.py` (written for the pilot, §1.4, and pinned there): T1, T2 and the plant; imported unchanged by the scorer.
- `a_conf_pilot.py` (the pilot only; run before the commit).
- `a_conf_decode.py`: the sampling wrapper. It imports `decode_hf_vlm` unchanged (`load`, the slice, resume and output-schema machinery) and adds only a generate function with the sampler and per-slice seeds of §4, plus the G-par greedy mode.
- `a_conf_o365.py`: block 0 (order, exclusions, near-copy gate through `build_memory.features` and `near` unchanged over the Annex C caches only, split, lists, deletion and absence check), the gold-map builder (matcher pass plus the committed correction table; both-direction check), and the per-image gold builder, which accepts only the frozen carve or test list.
- `a_conf_score.py`: the §7.2 statistics through `score_k2_n9.pair_arrays`, `stats` and `per_image_ext` unchanged, T\* and the plant from `a_conf_trunc.py`, the bootstrap, the labels, the rehearsal rule, the decision and result files, refusal of a second call.
- `a_conf_job.sh`: host stages (block0, par, speed, rehearsal, test, cleanup) with lock, SUMS and freeze checks.
- `annex_c_caches.tsv` (Annex C), `SHA256SUMS`; `--selftest` in every script; a mutant runner.

### 10.2 Reused unchanged (sha256 checked at code freeze)

`scripts/lb/decode_hf_vlm.py` `e2de1881…`; `scripts/g2b/decode_qwen3vl.py` `8a855ef4…` (helpers it imports); `scripts/lvlm/e1_chair_count.py` `1e59ff12…`; `scripts/lvlm/score_k2_n9.py` `b0f270c4…`; `scripts/c_stage1/build_memory.py` `e771b92d…`; `data/coco_probe/chair_synonyms.txt` `b685537b…`; the A-N2 venv (torch 2.5.1+cu121, transformers 4.57.6, accelerate 1.15.0).

### 10.3 Self-tests and dry run

Every self-test, mutant run and the map check run on a rented host, not the laptop (PI-1111j), before the code read; the run doc names the host. The laptop only writes and hashes files.

- **Decoder (CPU, tiny random model):** a seeded slice repeats after a resume; sampling kwargs reach `generate`; greedy mode equals `decode_hf_vlm` on the same tiny model.
- **Scorer (synthetic):** (a) a built null where S is a sentence prefix of an exchangeable draw: raw > 0, mcp ≈ 0 within tolerance over many synthetic images, rand > mcp; (b) a built plant: plant equals the hand-computed value; (c) the reused functions give `score_k2_n9`'s own selftest values; (d) T1 and T2 on fixed strings (one sentence, trailing fragment, "e.g.", no punctuation); (e) the rehearsal rule on fixed arrays, including a P_m just below and just above 0.98; (f) refusal of a second call.
- **Block 0 (synthetic folder):** a planted byte duplicate, a planted mirrored near-copy, an unreadable file and a box-less image are each excluded for the right reason; the order is reproducible; the gold builder refuses a list other than the frozen ones; the absence check fails on a planted leftover image and on a planted archive.
- **Map:** the committed table equals the builder's output; "111 categories → 77 classes, none to two classes" is reproduced; all 80 classes covered; the both-direction check passes.
- **Mutants:** at least 30, covering every rule threshold, the seed formula, the truncation, the plant, the split, the deletion check and the refusals; the kill table is part of the code read.
- **Host dry run (PI 2026-11-11: on the rented host, not the laptop):** on the rehearsal host, every stage on 16 synthetic images and then G-par plus the speed step on carve images; no carve run is scored before all four carve runs exist.

## 11. Rulings applied (CC-463) and the investigator's items

**Rulings applied (CC-463 round 1; the judge questions of v1 are closed)**
- **Q-J1 (held material):** none used, on every file read by the three judges (binding 5).
- **Q-J2 (block-0 pass over test images):** accepted as the registered exception of binding 2, with the box-presence read of exclusion (i) inside it and the deletion and absence check of §5.2 step 6 (J1 B2, J2 B1, J2 B2).
- **Q-J3 (size and the full-datasets rule):** route (a): the test set is every kept image after the carve; the excluded images are the reserve, barred from any second test (J1 B4, J2 B5, coordinator decision (b)).
- **Q-J4 (family):** LLaVA-1.5-7B required; Qwen2.5-VL-7B enters through its own rehearsal.
- **Q-J5 (margin):** ±1.0 point, E1's registered SESOI; M1 needs its 95% lower bound above +1.0 (J1 B1).
- **Q-J6 (gold):** Objects365 instance gold through the CHAIR matcher with the correction table; the map and its 111 → 77 pass are reproduced at the code read.
- **Q-J7 (where the near-copy comparison runs):** on the rehearsal host, against the Annex C caches of non-test-role owners only; test-role owners listed as "not checked by near-copy" (J1 B3, J3 B4, J2 B4, coordinator decision (a)).
- **Primary truncation:** by the development pilot of §1.4 (J3 B3, coordinator decision (c)).
- **Applied in v3:** J3 N2 (an H1 FAIL with M1 failed is FAIL, §7.4); benchmark pre-read edits E1 (dependent Section 3 sentences of the H1/H3 FAIL row, §7.9) and E2 (reporting order and the T-Q timing fixed on the token line, §7.4, §6.4, §6.5, §7.9, §7.11); Annex C filled (§5.2).

**For the investigator (reserved items)**
- **Q-PI-1 (data).** Download `train/patch2.tar.gz` and `train/patch3.tar.gz` (about 7.7 GB) from the same public bucket as PI-1102g, academic use only, by the host. Recommended: yes. Default: no download until he answers. With it, one line: "Have you ever downloaded any Objects365 file yourself (Drive or elsewhere)?" Recommended answer: no (PI-1102f: the BAAI download failed).
- **Q-PI-2 (test look).** Given after the rehearsal decision (§6.4). Recommended: yes if LLaVA entered. Default: no look.
- **Q-PI-3 (budget).** About 148 GPU-h planned, about 1.01–1.49 million VND at the logged rates of 6,788–10,058 VND per hour; at most about 218 GPU-h, about 2.19 million VND, under the caps; the pilot at most about 30,000 VND. A top-up is needed before block T. Recommended: yes. Default: pilot and rehearsal block only.

## 12. Risks (size of each is the author's opinion; details in the design note §8)

| risk | effect | what the registration does |
|---|---|---|
| A real matched-prefix bias at sentence boundaries: S1 always ends at one, C2's first k classes may end inside a sentence | at bias ≥ 0.5 the rehearsal admits LLaVA with chance about 0.6 to 0.8 at n_test about 60,000; H1 may FAIL | the pilot stops the study before registration if the dev CI of mcp excludes 0; nothing is retuned; S-sent shows whether the sentence tie-average handles the boundary; a FAIL is printed in Section 3.3 |
| The truncation makes no artefact (a dropped last sentence names no new class) | M1 fails; INCONCLUSIVE (FAIL if \|mcp\| ≥ 1.0, §7.4) | the pilot picks T1 or T2 by M ratio and raw on dev, or stops |
| σ larger than planned (Objects365 gold, Qwen captions) | rehearsal P below 0.98, so no test | the rehearsal stops the study at the cost of block R only (about 0.14 to 0.20 million VND) |
| Qwen degenerate or very long captions at temperature 1.0 | slower decoding; smaller M1 (carve entry marginal near +2) | caps; Qwen is not required for the look |
| Host loss in the long Qwen test block (about 86 h on one host) | delay of Qwen's row only; LLaVA's result is not held for it (§7.4) | resumable slices; a re-rental needs a short machine-loss addendum and the investigator's licence |
| Gold-map errors | none on the null (same gold for both arms); small on H3 | map fixed and read before any decode |
| Near-copies of group images in the pool | an image "already seen" in another form | block 0 step 3 against Annex C; test-role owners and owners without hash rows listed as not checked |
| Download source not verified as the official host | integrity | size, gzip check and sha256 on arrival, as for B |
| Qwen2.5-VL pretraining may include Objects365 | none on a within-model null | disclosed |
| The benchmark reads a constructed null as short of anchor 4 | no C5 gain despite a PASS | the paper sentence says what was and was not tested (§7.9, §14) |

## 13. Schedule (earliest, if every gate is GO at the first round)

Pilot script with self-test on a host and its one-judge read, about 0.5 day; pilot run under 1 h; slot filled → registration read round 2 (panel, irreversible tier ≥ 85) about 1 day → code with selftests and mutants on a host, Annex C, then code read, about 1.5 days → run doc and its read, about 0.5 day → block 0 and block R, about 1 day → decision read and token, a few hours → T-L, about 1.8 days → LLaVA's result read and the Section 3.3 transfer, about 1 day; T-Q, about 3.6 days in parallel with T-L or after it, then Qwen's row (§7.4). About 7 to 8 days from now to LLaVA's transfer, and 9 to 10 days to Qwen's row.

## 14. What this draft does not do

It does not test the reporting proposal (Section 3.7). It does not test real method pairs, so it cannot say that the matched prefix ranks real methods correctly; it is a registered known-null validity test of count removal under a sentence-deletion null, with responsiveness to a planted gain. It does not reproduce any published number. It does not use the CHAIR gold of E1 on the test; the gold here has no references. It changes no earlier registration and no registered verdict.
