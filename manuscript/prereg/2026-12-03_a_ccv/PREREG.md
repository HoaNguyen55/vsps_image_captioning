# Registration A-CCV: Paper A, a placebo and controlled-truncation validation of the count-matched (matched-prefix) control

- **Registration ID:** `2026-12-03_a_ccv` (folder `manuscript/prereg/2026-12-03_a_ccv/`). Every output in `data/results/a_ccv/` carries `registration: "2026-12-03_a_ccv"` and the sha256 of this file.
- **Date:** registration text written 2026-12-03T03:16Z onward (`date -u`; 10:16 Vietnam time, 2026-12-03), from the design text written 2026-12-03T02:36Z.
- **Source design.** `~/vsps_out/a_issue4/` (SHA256SUMS 066f57f8…, DESIGN.md 2a8d84f0…, SELFTEST_PLAN.md acb24e19…, TOM_TAT.md 560d4ebe…), one design written in one pass; no review round (PI-1203a, LOG l.3989: no further panel rounds, one pass then the registration judge; OPS-1202hf). This registration is that design turned into a registration by the registration judge (ruling CC-614): Part I below is written by the judge and binds; Part II is the design text with the edits listed in `FIXES.tsv`; Section 14 is the ruling.
- **Authority.** PI-1203h-goal (LOG l.4022), issue 4: "count-matched control validated by controlled truncation or placebo; not presented as a quality metric without evidence". OPS-1202hn (LOG l.4057): the coordinator's earlier advice not to run was withdrawn because it would override the PI's words. Ledger rows A-59 (MAJOR) and A-60 (MINOR) of `~/vsps_out/a_prof_frozen/ledger/LEDGER.tsv`.
- **Commit order.** The registration commit (gate G0-REG) holds this file, `UML.md`, `SELFTEST_PLAN.md`, `OPEN_ITEMS.md`, `FIXES.tsv` and `SHA256SUMS`. No code exists before it. Then, in this order: G1 (code under `scripts/a_ccv/`, its SHA256SUMS and the self-test records, one ruling); the list walk and the list commit (G-list, R.3); then decoding. No decode starts before the CCV list is committed.
- **Fixed before any value, by section:**

  | What | Where |
  |---|---|
  | The question, the three labels and the sentences each prints | Part II Sections 1, 6; R.6 |
  | The image list: pool, exclusions with exact registered counts, the candidate order and its sha256 | R.3, R.4 |
  | Models, language-model lines, decoding | Part II Sections 4.1, 4.3; R.5 |
  | Estimators, statistics, power | Part II Sections 4.4–4.7, 5; R.7 |
  | Hosts, GPU ceiling, stop conditions, custody | R.8–R.11; Part II Sections 9, 10 |
  | Outputs and keys | Part II Section 12 |
- **Tier.** Registered validation study on development images (COCO train2017 images; never a test set). **No registered verdict of Paper A changes.** No outcome enters Paper A's Table 1 PASS/FAIL tallies, the S4.0 ledger or the failure count; Supplementary S4 lists it as a validation registration outside the confirmatory tally. No test set is read. No new gold label is made or read (COCO 2014 public instance annotations and reference captions are the CHAIR gold, as in E1 and K2).
- **Status: registration text with the G0-REG ruling CC-614 written in (Section 14); nothing has run; no code exists.** Repo HEAD at writing: b57ac18 (branch paper-v10). Paper A text read at `vsps-paperA-spic` cdb9322 (the lines Part II cites by 83bf868 are unchanged between the two commits: `git diff 83bf868 cdb9322` is empty for sec1, sec3, sec10, sec11 and the supplement).

---

## Part I. Registration decisions (judge; binding; Part I prevails where Part II differs)

### R.1 Precedence and scope

Part I fixes what the design left open (its items O-1 to O-6) and closes the defects found at G0-REG (FIXES.tsv J01–J09). Where a sentence of Part II and a sentence of Part I differ, Part I applies. Part II keeps the design's numbering (Sections 0–13).

### R.2 Rulings this registration touches

- **DEC-1119a (LOG l.3012), overruled in part, explicitly.** DEC-1119a decided that the Paper A known-null test is "NOT registered and NOT run". PI-1203h (LOG l.4022) asks for the control to be validated by controlled truncation or placebo; OPS-1202hn records that a recommendation cannot override his words. That part of DEC-1119a is overruled for this registration. Its other clause stands: "No design rescue (no T2, no re-pilot, no margin change)". T1 stays the primary truncation, ±1.0 stays the margin, T2 is descriptive only, and no new pilot is run.
- **CC-472 (LOG l.3009).** The A-CONF development pilot stays post hoc development data in Paper A. Its ruling (3) ("no post hoc control switch") is respected: the text changes of Part II Section 6.3–6.4 are fixed here, before any value, and follow only from the registered label.
- **CC-183 r7.** The pool rule (Karpathy restval minus val2017 minus every `exclusion.json` COCO list, ordered by sha256 of the id string) is reused unchanged; this registration continues A-T3's order after position 2,020.
- **CC-545 R7/R8 and PORTFOLIO §2.3.** Ruled in R.4 (ownership of restval).
- **A-59 option (a)** asked for "a harness that passes fidelity". This registration departs from it: both seeds share the harness, so the null does not need a fidelity check. The price is scope: sentence V says "on captions decoded in this way" and does not extend to the released outputs of Table S3.1 (Part II Section 8).
- **CC-612, CC-608 (format).** The folder follows the committed `2026-12-03_a_gonogo/` layout.

### R.3 The image list (design item O-1; FIXES J01, J02)

**R.3.1 The pool, rebuilt without any caption file.** The A-T3 pool is rebuilt from id files only: the `COCO_val2014_` rows of `manuscript/prereg/2026-10-27_c_en/cen_memory_allowed.tsv` (sha256 175907e23fc0f78e2d304e09a4b8bb5364943c9f2208cc24f8e59e215ad771af; columns `#id`, `file`, `url`, `licence`; 29,770 such rows), minus `manuscript/prereg/2026-10-30_a_t3/val2017_ids.txt` (ea37cee0…, 5,000 ids), minus every COCO list of `manuscript/prereg/2026-10-21_dev_pools/exclusion.json` (c52a96d1…), ordered by sha256 of the id string (`scripts/a_t1/a_t1.py` `order`). Measured by the judge at G0-REG (`python3 -I -B`, counts and hashes only): 26,077 ids, `pool_ids_sha256` 1bacbc770aaf1444665b27b82b6162937f678be4494226fee0a73b93534d5009, equal to `a_t3_lists.json` (84abf5b3…); the first 1,000, next 1,000 and next 20 reproduce the `ids_sha256` of D1, D2 and smoke. The Karpathy file `dataset_coco.json` (it holds captions) is **not** an input of any CCV step. The remaining order, positions 2,021 to 26,077 (24,057 ids), has ids sha256 dddc05b22b3633df38fecf3d432069dd818e5a0794dfbf276391fd02bf78f849.

**R.3.2 Step (i), laptop, ids only: the named exclusion lists.** The design's clause "any list of the owner register `c_pvr_owners.json` other than `coco_restval_b4`" is **struck** (J01). That register is a data file of the C-PVR study, is not opened by any CCV step, and is not needed: C-PVR's PREREG v1.2 §7.1 (l.488–492) builds it from PORTFOLIO §2.3 and the one-look and spent lists under `manuscript/prereg/`, which this rule names directly. Step (i) drops, from the remaining order, every id on the following lists, compared by COCO image id (integer). Counts are exact, over all 24,057 remaining ids, measured at G0-REG:

| List (role) | Path | sha256 (first 8) | n | On the remaining order |
|---|---|---|---|---|
| Paper C COCO test (A-FAM §13.6) | `manuscript/prereg/2026-10-27_c_en/cen_coco_test.tsv` column `#id` | 67555b28 | 5,000 | 0 |
| Paper C COCO test near-duplicate flags (A-FAM §13.6) | `manuscript/directions/integrity_2026-11-10/ids/pin_c2_coco_test.json` `arms.*.*.ids` | 90743d9c | 1 | 0 |
| A-T3 reserved val2017 test list (A-FAM §13.6) | `manuscript/prereg/2026-10-30_a_t3/r9/a_t3_testlist_r9_drop_all.json` key `ids` | 5aaa479f | 3,232 | 0 |
| VSPS-J M0 Karpathy-test probes (A-FAM §13.6) | `manuscript/prereg/2026-10-31_vsps_j_m0/karpathy_test_val_ids.txt` | 88e40e3c | 91 | 0 |
| UIT-ViIC test uv231 (spent) | `data/lb/sets/uitviic_test.tsv` column 1 | dbadc287 | 231 | 0 |
| **MT4 tier-2 rehearsal set T2-2000** (restval; MT4 DEV_RULE, CC-188 W1) | `manuscript/prereg/2026-10-30_mt4_k1k6/t2_ids.txt` | 298ae5e1 | 2,000 | **2,000** |
| UIT-ViIC train pool (owner: L1-P3 evaluation pool, PORTFOLIO §2.3) | `manuscript/prereg/2026-10-27_grl_pilot/ut2532.txt` (UT-2,402 `ut2402.txt` 3969bfd4 is a subset) | 288340b8 | 2,532 | 793 |
| UIT-ViIC val 924 (K2 development) | `manuscript/prereg/2026-10-27_grl_pilot/val924.txt` | 92bb3794 | 924 | 0 |
| VSPS-J M0 dev-touched (M-HalDetect images) | `manuscript/prereg/2026-10-31_vsps_j_m0/dev_touched_ids.txt` (train, val, fetch and dropped lists are subsets: 0 outside) | 91db7e2f | 3,454 | 2,070 |
| Karpathy val (KV-4,224 owner L3-P1; disjoint from restval by the Karpathy split) | `manuscript/prereg/2026-10-27_grl_pilot/kv5000.txt` | b7a7a89d | 5,000 | 0 |

The union leaves the **candidate order: 19,255 ids, ids sha256 2e7ef6d574cedcf3ea374f250be580272053d5b970781cfee82b56a69cfa9df2** (ids joined by "\n" with a final "\n", in the A-T3 order). The design's walk would have decoded all 2,000 images of MT4's T2-2000 (which C-PVR §7.4 places inside the restval owner): that is the defect J02 closes.

- **Lists in other id spaces are never compared with COCO ids** (KTVIC, OpenViIC, NoCaps and Open Images, XM3600, OpenViVQA, QA ids): they collide by number only (A-FAM §13.6). The judge's scan of every tracked integer list under `manuscript/prereg/` found hits on the remaining order only in the COCO lists above and in lists of those other spaces (KTVIC lists of S3, S5, B1, B-R1, BD-T1; NoCaps lists of C-EN; QA ids of L1a, L1b).
- **Image-sha comparison (KTVIC test, OV-test).** These two held-out sets are keyed by image sha256 (A-FAM §13.6). After steps (ii)–(iii), on the laptop, before the list commit, the image sha256 of the 9,000 kept images are compared with `data/lb/sets/ktvic_test.tsv` column 3 and `manuscript/prereg/2026-10-25_c_test/ov_test_files.tsv` column 2 (hashes only). Registered count: 0. Any other count stops (no decode) and goes to team-lead and a judge.
- **Excluded on purpose:** `cen_memory_allowed.tsv` as a list (it is the source of the pool; C's D-EN datastore yields to every other owner, PORTFOLIO §2.3 rule 1); `a_t3_lists.json` (its 2,020 ids are positions 1–2,020, already skipped).

**R.3.3 Steps (ii)–(iii), host A, unchanged from Part II Section 4.2:** along the candidate order, drop an id with no instance annotation in `instances_val2014` or whose file is absent from `val2014.zip` or does not decode as RGB; stop at 9,000 kept. Only the candidate order (ids) travels to the host; no exclusion list does.

**R.3.4 G-list (stop rule).** At G1 and again in the walk, the code recomputes R.3.1 and R.3.2. Any of these stops the walk, and no decode starts: the pool hash differs from 1bacbc77…; D1, D2 or smoke hashes differ; any list sha256 differs from the table; any count differs from the table; the candidate count is not 19,255 or its sha256 differs; a kept image's sha256 matches the KTVIC-test or OV-test sha lists; fewer than 9,000 ids survive steps (ii)–(iii). The walk record (counts, hashes, the number dropped at (ii) and at (iii), the position of the 9,000th kept id) and the list (COCO id, file name, image sha256) are committed through the gatekeeper under a one-judge read before any decode.

### R.4 Ownership: restval is B4's unspent set (FIXES J03)

PORTFOLIO §2.3 (l.176) lists COCO Karpathy restval (about 30.5k) as owned by B4 ("feature cache only"), and CC-545 R7/R8 treat restval as an unspent COCO neighbour. Decoding 9,000 restval images gives them a second role. **Ruling: allowed, on these terms.** (a) Precedent: B4 has no registration; A-T3 took 2,020 restval ids as development images (CC-183 r7), MT4 took T2-2000 from restval (DEV_RULE, CC-188), and VSPS-J M0 dev-touched ids are dropped from restval for B4 (PORTFOLIO l.189). (b) The CCV list becomes Paper A development data (object hallucination, COCO instance gold, sampled captions). If B4 is ever registered, it drops the CCV list from restval the same way it drops M0's ids; no relation gold (Visual Genome) is read by any CCV step, so B4's estimand is not looked at. (c) After the list commit, the coordinator writes one ledger line (OPS) naming the CCV list, its sha256 and this rule; RELATION, XLING and every later line keep treating the remainder of restval as unspent. (d) The investigator is informed (OPEN_ITEMS Q-614a); his "no" before the walk starts stops this registration at G-list, and the walk does not run.

### R.5 Models and language-model lines (design item O-2)

The four primaries and the reserve are as Part II Section 4.1; their hub ids, revisions, dtypes, batch sizes and processor kwargs were re-checked by the judge against `manuscript/prereg/2026-10-19_a_n2_lvlm_gold_ladder.json` (d5714e2b…) and all match. The language-model line of each model is read at G1 from the `config.json` of the pinned snapshot (the `text_config` model type and architecture, or the model's documented language-model base on its model card at the pinned revision), recorded in the G1 record with the file's sha256. Expected: llava15_7b Llama (Vicuna-7B v1.5), qwen25vl_7b Qwen (Qwen2.5-7B), internvl3_8b Qwen (Qwen2.5-7B; A-T3 registry: "qwen2.5 (Qwen2.5-7B)"), smolvlm2_2b SmolLM2, idefics3_8b Llama (Llama-3.1-8B). If a recorded line differs from the expected line, the recorded line is used in condition 6.2 item 3(b); the model set does not change.

### R.6 The decision rule and the sentences (FIXES J04–J06)

The first-match list of Part II Section 6.2 is unchanged, with this precision: in item 2, a row "survives" when its Holm-adjusted two-sided p < 0.05 **and** |point| ≥ 1.0, **in either direction**. The sentences of Part II Section 6.4 are corrected as follows (the corrected text is written into Part II):

- **J04, sentence F has two forms.** F-row (at least one row survives): the rows are listed with their sign, and the sentence says "a real difference", not "a real gain", so it is true for a negative surviving row. F-plant (no row survives, and a model with contrast failed sensitivity): its own sentence; the design's F had no valid text in this case. The sec10 l.11 and sec11 l.30 replacements are made true in both forms ("it failed a registered placebo test").
- **J05, sentence I's closing sentence has two forms**, chosen by whether any row of F failed its TOST: the design's single closing ("neither keeps the known zero effect within ±1.0 point nor …") was false when every TOST passed and only conditions (a), (b), (d, count), (e) or (f) failed.
- **J06, branch V leaves no "not validated" text behind.** V also replaces sec3 l.65 ("no registered test confirms it (Section 3.3)"), sec10 l.15 ("a control that is proposed and not validated (Section 3.3)") and sec10 l.19 ("(proposed, not validated)"). Without this, the paper would call the control validated and not validated at once.
- In branches F and I the number of models in a sentence is `{n_models}`, never a fixed "four"; V needs four; N has a fixed wording without a count (J11: with no model entered, `{n_models}` would print "0 models").
- **J10, word budget.** The design's budget ("sentence V or F adds at most 130 words to Section 3.3, net") was broken by the design's own V (136 words net at the widest number format), so self-test T14 would have failed at G1 on a committed registration. F-row is shortened (Part II 6.4: at most two rows are named; with three or more, the count of rows and the largest row are named and every row goes to Supplementary S3). Registered budgets, net of the sentence replaced, at the widest number format and the longest model names: **V ≤ 140 words (worst case 136), F ≤ 140 (worst case 120: three or more rows plus the plant clause), I ≤ 160 (worst case 153, all six reason clauses; I is inserted, so net = full)**. Counted by the judge at G0-REG (`wc_f.py`); T14 and T17 check them.

### R.7 What was fixed after which data were seen (disclosure; FIXES N1)

- **Contrast threshold.** A-CONF's pilot slot chose the primary truncation by "dev M ratio ≤ 0.92 and dev raw ≥ +1.0", and A-CONF's M1 needed a 95% lower bound of raw above +1.0. This registration's contrast condition (Mratio ≤ 0.95, raw ≥ +1.0, 95% lower bound of raw > 0) was written after the LLaVA-1.5-7B pilot values were seen (Mratio 0.912, raw +4.02 [1.5, 6.47], n 495); it does not change the pilot's classification under either rule, and it was not chosen on any CCV value (none exists). It is looser than A-CONF's M1 so that longer-caption models, where one sentence is a smaller share, are not dropped as uninformative by an M1 written for one model; the price is that VALIDATED is easier to reach on a weak contrast, which condition 6.2 item 3(d) and the plant check partly offset.
- **The cliff** (Part II Section 5): accepted as written; it is the paper's own rule applied to a null.
- **Power** (Part II Section 5) recomputed by the judge (normal approximation, `statistics.NormalDist`): every entry of the table matches to the printed digits; joint n = 8,861 at σ 26.37; per-model n 5,956 (σ 26.37) and 3,813 (σ 21.10); the worst Holm z (0.05/8, two-sided) is 2.73 against z = 3.60 for a point of 1.0 at σ 26.37.

### R.8 Hosts, GPU ceiling and cost (design items O-3, O-4; FIXES J07)

- **Hosts.** Development decoding only, never the laptop. First choice: the investigator's PC (one RTX 3090, 24 GB) when it is on and free (PI-1129b keeps it first). Otherwise, or in parallel: rented hosts, RTX 3090, 4090 or 5090 with ≥ 24 GB, CPU and RAM as PI-1126b, from the host bundle (`scripts/host_bundle/`); renting is allowed (PI-1129b, LOG l.3533; the newest STATE file, 2026-11-28, still says "no rental" and is stale; the LOG wins). With two hosts: host A `llava15_7b`, `qwen25vl_7b`; host B `internvl3_8b`, `smolvlm2_2b`; each model's two seeds on one host (Part II Section 9.1). With one host, all four in the order of Section 4.1. The host used for each model is recorded.
- **GPU ceiling (absolute and order-free; J07).** (1) **Pre-decode check:** after the speed steps of all four models that will run (a reserve replaces the model it replaces), their projected decode GPU-h for both seeds on the full list are summed. If the sum exceeds **58 GPU-h** (1.5 × the 38.5 GPU-h plan), no decode starts beyond the speed steps and the case goes to a judge; no model is cut by the order in which hosts finish. (2) **Per model:** 1.5 × its own projection; a model that passes it stops at the next slice and is NOT_RUN. (3) **Backstop:** if the GPU-h used by all CCV decoding together reaches 87 (1.5 × 58), every decode stops and the whole study is NOT_RUN (no scoring), whichever model was running. No cap is raised after the first decode. Host hours are recorded, not capped.
- **Speed (O-4).** The InternVL3-8B and SmolVLM2-2.2B rates are assumptions; the speed step on the first 64 list images of each seed replaces them before the per-model cap is fixed, and the measured rates are in the decode records.
- **Cost.** About 22 h wall on two hosts (Part II Section 9.3). Money is not a constraint (PI rule of 2026-11-10); the coordinator tells the investigator when the balance falls below his top-up line (PI-1127j).

### R.9 Stop conditions (in addition to Part II Section 6.1)

The run stops, and nothing is scored, on any of: a G-list failure (R.3.4); a G1 self-test failure; the investigator's "no" to Q-614a before the walk; a custody breach (a caption, a per-image row or an exclusion list on a host or in a commit where R.11 forbids it), which is logged and goes to a judge. A model stops (NOT_RUN for it) on a gate failure of Part II Section 6.1 or on its cap. A verdict of NOT VALIDATED is a result, not a stop.

### R.10 Promotion (design item O-5)

A VALIDATED label does not make the control a numbered contribution. Any promotion needs its own judge ruling after the result, and the investigator's line; the default is no.

### R.11 Custody of the captions (design item O-6; FIXES J08)

- Captions, images, snapshots and per-image rows are never committed or deposited. Captions never enter the repository tree, a dashboard, a paper or an agent prompt.
- Where they are kept after scoring: when the investigator's PC is a host, on its disk (one tar per model with sha256); when only rented hosts were used, the tars are pulled sha-checked to the laptop's ext4 home outside the repository (mode 600), never under `/mnt/d`; copies on rented hosts are deleted at host clean-up (PI-1115s). An upload to the investigator's Drive (PI-1115w) needs his yes (OPEN_ITEMS Q-614b). The tar sha256 goes into the run record.
- The design's rule that captions never reach the laptop is relaxed only for this storage copy; no laptop step reads a caption, and scoring stays on host A.

### R.12 Self-tests added by this ruling (SELFTEST_PLAN T16–T18)

T12 is replaced by T16 (the walk of R.3 with the registered lists, counts and candidate hash on a synthetic copy and on the real id files in laptop mode); T17 (the sentence forms and word budgets of R.6); T18 (the GPU ceiling of R.8). All run before G1 on the investigator's PC or a rented host, except T16's real-id-file leg, which is the G-list recomputation itself and runs on the laptop over id lists (ids and hashes only; the one exception to the self-test plan's "never on the laptop" and "no test file"). Where T10 and T14 name "sentence F", both F forms are meant.

### R.13 What this registration licenses

The registration commit only. It licenses no code, no fetch, no rental, no walk, no decode and no score. G1 (code and self-tests) needs its own ruling; the list commit needs its own one-judge read; decoding starts only after both and after Q-614a has had its chance (R.4 (d)).

---

## Part II. Design text (DESIGN.md 2a8d84f0) with the edits of FIXES.tsv

## 0. Inputs read, not opened, slips (design author, 2026-12-03T02:36Z; the judge's own are in Section 14)

**Read (text, code and registration files only).** Paper A at 83bf868 by `git show`, comment-stripped: `sec3_measurement_setup.md` l.25–40 and l.58–66 (Sections 3.2–3.4), `sec1_introduction.md` (grep: l.11, l.25, l.31, Table 1 rows), `sec10_discussion.md` (grep: l.9–19, l.29–30), `sec11_limitations_ethics.md` (grep), `supplementary.md` l.306–435 (S3: specification curve, Tables S3.1–S3.3, placebos and positive controls). `sec7_verbosity_sign.md` and Supplementary S7 (l.822–1198) were grepped, comment-stripped, for "matched prefix", "count control", "count-matched", "truncat" and "placebo": no hit. The count-control text is in Sections 1, 3.3, 3.4, sec10 (Section 8), sec11 and Supplementary S3. (A-FAM's TRUNC and TRUNC-Q truncate captions to measure the verbosity slope within a caption; CT_L here truncates captions to put a known null under the control. They share no estimand.) Ledger rows A-59, A-60. Template registration `manuscript/prereg/2026-12-03_a_gonogo/` (headings, header, Section 0, SELFTEST_PLAN, SHA256SUMS). A-FAM `PREREG.md` (decode-pin lines by grep, Section 13.6 held-out table, l.60–80), `AN2PRINT_BLOCK.md` l.45–58 (language-model column). K2 addendum `manuscript/prereg/2026-10-18_e1_k2_placebo_addendum.md`. A-CONF prereg draft v4 Sections 0–2, 6.1, 6.6. A-N2 registration JSON: keys, `models` (hub id, revision, dtype, batch, attention, processor kwargs), `venv`, `decoder`, `decode`, `cost`, `families` (names only). A-T3 `a_t3_lists.json`: label, rule, pins, counts, set sizes and ids_sha256 (**no id printed**). `c_pvr_owners.json`: `spent`, `rule`, owner entries for COCO-related owners, list-to-owner map for COCO lists (no id printed). `2026-10-21_dev_pools/DESIGN.md` l.1–60. Code by function list: `scripts/a_conf/a_conf_trunc.py`, `a_conf_pilot.py`, `scripts/lvlm/e1_chair_count.py`, `scripts/lvlm/score_k2_n9.py` l.71–160 (`per_image_ext`, `pair_arrays`, `stats`, `summarize`, `two_sided_boot_p`, `holm_adjust`). Decisions LOG by grep (A-CONF lines 3000–3016, DEC-1119a, PI-1203h, CC-612, rate lines).

**Not opened.** No label, key, assignment, practice, result or test file; no caption or reference text; no file in `~/vsps_labels*`; no image. The A-CONF pilot record `a_conf_pilot.json` was not opened; its values are quoted from the committed A-CONF v4 text (§1.4 PILOT SLOT) and from Paper A S3, which print them.

**Slips of this package.** (1) About forty shell invocations ran outside `timeout 300`: six `ls`, two `cat`, four `head`, one `wc -c`, one `echo`, about twenty `sed`, `grep` and `awk` reads (registration text, code, Paper A text piped from a `git show` that itself ran under `timeout`, and the decisions LOG, several times), and the `cd` prefixes of most commands. Every `git`, `python3`, `sha256sum`, `mkdir` and `date` call ran under `timeout 300`. (2) One `python3 -I -B` command ran `json.load` on `manuscript/prereg/2026-10-21_dev_pools/exclusion.json`, a file that holds refused **test-set ids and image sha256**; it printed its top-level keys and the lengths of its containers only, no id. (3) LOG greps for model names and run speeds printed fragments of Paper C result lines (CC-099, CP-116, CEN-NOCAPS), of the P50 score line (OPS-1029g-op) and of L1-b run lines; only the P50 line's GPU seconds and caption count were considered for speed, and nothing else from them is used. (4) The Write and Edit tools (not shell commands) wrote the files of this folder without `timeout`. No network, no ssh, no sudo; writes only under `~/vsps_out/a_issue4/`.

---

## 1. Question and the decision rule in one paragraph

**Question.** When two caption sets differ in how many objects they name but not in how objects are chosen, does the matched prefix (the primary control of Section 3.3) return a precision difference within ±1.0 point of zero (the SESOI of the re-scoring protocol), for each of four models from at least two language-model lines and pooled, while still detecting a planted object-choice gain?

**Rule (Section 6).** Two sampling seeds per model on the same 9,000 COCO development images; seed-1 captions shortened (primary: last sentence removed, T1; controlled truncation: cut at 20, 40 and 60 words) and compared with full seed-2 captions. **NOT VALIDATED** if any row of the decision family would count, under the paper's own "Holm + SESOI" rule, as a real difference (in either direction) on this known null, or if the control misses the planted gain. **VALIDATED** if every model and the pool pass two one-sided tests within ±1.0 under T1, every informative cut depth passes pooled, every model shows the count contrast and detects the planted gain. **INCONCLUSIVE** otherwise. Each label prints a sentence fixed in Section 6.4.

---

## 2. What is new and what is assembly

- **Assembly (prior work and earlier project steps):** the matched prefix and the specification curve (Paper A S3); the seed placebo idea (K2, registered 2026-10-18, LLaVA-1.5-7B, CHAIR-500; "calibrates the paired control only"); T1 and the planted gain (A-CONF dev pilot, pre-specified, not registered); TOST for equivalence (Schuirmann 1987) and the intersection-union principle (Berger 1982); the CHAIR gold and matcher (Rohrbach et al., 2018; E1 scorer).
- **New here:** (i) a known-null test of the control on **four models** with **three language-model lines** instead of one; (ii) a **controlled truncation** ladder at fixed word positions, where the stopping point is set by position, not by sentence content, so a residual that appears only under T1 points at sentence-aligned stopping (the A2-plus-stopping assumption that Section 3.3 names) rather than at count matching itself; (iii) a **three-label verdict** whose failure branch is the paper's own survival rule applied to a null; (iv) n fixed for joint power (Section 5).

---

## 3. Notation (each symbol has one meaning)

| Symbol | Meaning |
|---|---|
| m | model, m ∈ {llava15_7b, qwen25vl_7b, internvl3_8b, smolvlm2_2b} (Section 4.1) |
| i | image of the CCV list, i = 1..n, n = 9,000 (Section 4.2) |
| C1_mi, C2_mi | caption of model m on image i from seed 1, seed 2 (Section 4.3) |
| U(c) | ordered list of distinct COCO-80 classes in caption c, in order of first mention, by `e1_chair_count.nodes` (E1 matcher, synonyms `chair_synonyms.txt` b685537b) |
| M(c) | \|U(c)\| |
| tp(c) | 0/1 list over U(c): class in the CHAIR gold G_i (instance labels plus all reference captions of image i) |
| T1(c) | split c into pieces with `re.split(r"[.!?]+", c)`, keep non-empty stripped pieces, s = their number; if s ≥ 2, the text up to the start of the last piece; otherwise c unchanged (A-CONF §2 definition, re-implemented; Section 11) |
| W_L(c) | the first L whitespace-separated words of c; c unchanged if it has ≤ L words; L ∈ {20, 40, 60} |
| X_mi, B_mi | X = truncated seed-1 caption (T1 or W_L); B = full seed-2 caption |
| k_mi | min(M(X_mi), M(B_mi)) |
| mcp_m | 100 · Σ_i [Σ_{j≤k} tp(X)_j − Σ_{j≤k} tp(B)_j] / Σ_i k_mi: matched-prefix precision difference, X minus B, in points (`score_k2_n9.stats` key `mcp_pref`) |
| raw_m | 100 · (ΣTP_X/ΣM_X − ΣTP_B/ΣM_B) (`stats` key `raw`) |
| Mratio_m | ΣM(X)/ΣM(B) over the list |
| plant_m | mcp of X⁺ against B minus mcp of X against B, where X⁺ is X with the tp entry of its first non-gold class set to 1 when X has one and G_i holds a class X does not name (A-CONF S1⁺; count unchanged, no text edited) |
| θ̄ | pooled value: the unweighted mean of θ_m over the models that entered (Section 4.1) |
| F | the decision family: P_m (T1, each model that entered), P_pool (T1 pooled), CT_20, CT_40, CT_60 (W_L pooled); 8 rows when four models enter, 4 + (models entered) in general |

---

## 4. Design

### 4.1 Models and language-model lines

Pins are copied from the A-N2 registration `manuscript/prereg/2026-10-19_a_n2_lvlm_gold_ladder.json` (sha256 d5714e2b…, key `models`: hub id, revision, every snapshot file hash, dtype, attention, batch size, processor kwargs), loaded by `scripts/lb/decode_hf_vlm.py` `load()` (sha256 e2de1881…, unchanged), `trust_remote_code=False`.

| Key | Hub id @ revision (first 12) | dtype, batch | Language model (AN2PRINT column; checked against the model card at G1) | Line |
|---|---|---|---|---|
| `llava15_7b` | `llava-hf/llava-1.5-7b-hf@b234b804b114` | fp16, 8 | Vicuna-7B v1.5 (Llama 2 base) | Llama |
| `qwen25vl_7b` | `Qwen/Qwen2.5-VL-7B-Instruct@cc594898137f` | bf16, 4; min/max pixels 262,144 / 1,048,576 | Qwen2.5-7B | Qwen |
| `internvl3_8b` | `OpenGVLab/InternVL3-8B-hf@259a3b64a146` | bf16, 2 | Qwen2.5-7B (InternViT vision encoder) | Qwen |
| `smolvlm2_2b` | `HuggingFaceTB/SmolVLM2-2.2B-Instruct@482adb537c02` | bf16, 4 | SmolLM2-1.7B | SmolLM2 |
| reserve: `idefics3_8b` | `HuggingFaceM4/Idefics3-8B-Llama3@fddb4ff79181` | bf16, 2 | Llama-3.1-8B | Llama |

- **Family = language-model line**, from the AN2PRINT column (proposed there, "not verified"); the G1 judge checks each entry against the model card at the pinned revision. Four models, three lines (Llama, Qwen, SmolLM2). InternVL3 shares Qwen's language-model line and is counted with it; it differs in vision encoder and training (the family PI-1203h issue 3 names).
- **Reserve rule (pre-decode only).** If a primary model fails G-load, G-snap or G-par (Section 9.2) before any of its CCV captions exists, `idefics3_8b` takes its place. No replacement after a model's first CCV caption exists; a model that stops later is reported NOT_RUN. "Entered" means both seeds complete for all 9,000 images. The verdict uses the models that entered: NOT VALIDATED (Section 6.2 item 2) can fire on any of them, while VALIDATED needs all four (Section 6.2 item 3(a)), so with fewer than four the label is NOT VALIDATED or INCONCLUSIVE.
- **Why these four.** LLaVA-1.5-7B is the family of the E1 baselines and of K2, and gives the only development standard error. Qwen2.5-VL-7B was A-CONF's second backbone. InternVL3-8B is the independent family named by PI-1203h. SmolVLM2-2.2B adds a third language-model line at low cost.

### 4.2 Images: the CCV list (development, not a test set)

- **Pool (committed rule, reused).** The A-T3 COCO development pool of `manuscript/prereg/2026-10-30_a_t3/a_t3_lists.json` (sha256 84abf5b3…): Karpathy restval (30,504) minus val2017 (3,799 removed) minus every COCO list of `manuscript/prereg/2026-10-21_dev_pools/exclusion.json` (CHAIR-500: 319, POPE-500: 314, COCO-2500, COCO Karpathy test, cv295, UIT-ViIC test: 0 each) = 26,077 ids (`pool_ids_sha256` 1bacbc77…), ordered by sha256(str(cocoid)). A-T3 used the first 2,020 of that order (D1 1,000, D2 1,000, smoke 20).
- **Pool rebuild (edited at G0-REG, FIXES J01).** `a_t3_lists.json` holds only the D1, D2 and smoke ids, so the pool is rebuilt from id files only, as PREREG Part I R.3.1 fixes it: the `COCO_val2014_` rows of `cen_memory_allowed.tsv` (175907e2…) minus `val2017_ids.txt` minus every `exclusion.json` COCO list, in the A-T3 order. The rebuilt order hashes to `pool_ids_sha256` 1bacbc77… and its first 2,020 ids reproduce D1, D2 and smoke (checked by the G0-REG judge); otherwise stop. The Karpathy file `dataset_coco.json` (it holds captions) is not an input.
- **Walk, step (i), on the laptop, ids only (replaced at G0-REG, FIXES J01, J02).** From position 2,021 of the A-T3 order (24,057 remaining ids), drop every id on the named COCO-id lists of PREREG Part I R.3.2 (the held-out lists of A-FAM §13.6, UIT-ViIC test, MT4 T2-2000, the UIT-ViIC train pool and val 924, VSPS-J M0 dev-touched, Karpathy val), compared by COCO id. The C-PVR owner register is not an input. The output is the candidate order (ids only): 19,255 ids, ids sha256 2e7ef6d5…. The lists are read by id only, on the laptop; they never travel to a host.
- **Walk, steps (ii) and (iii), on host A.** Along the candidate order, drop an id if (ii) it has no instance annotation in `instances_val2014` (the CHAIR scorer drops such images) or (iii) its file is absent from the fetched `val2014.zip` or does not decode as RGB. Stop when 9,000 are kept. The list (COCO id, file name, image sha256) is committed before any decode.
- **Overlap counts (edited at G0-REG).** Registered exactly in PREREG Part I R.3.2, over all 24,057 remaining ids, measured by the G0-REG judge (counts only). At G1 and in the walk they are recomputed; any different count stops (R.3.4).
- **What these images are.** Development images: val2014 images outside val2017 and outside every test list, i.e. images in **COCO train2017**. Exposure label as in G2-B for UIT-ViIC: models may have seen these images in training (LLaVA-1.5's instruction data draws on COCO train2017). This does not touch the null (both seeds come from the same model), but it bounds transfer, and the paper says "COCO development images (train2017)".
- **Not used:** CHAIR-500 (where K2 and the pilot ran; excluded by the pool rule), any Karpathy test image, val2017, XM3600, any Vietnamese set.

### 4.3 Decoding (identical for every model and both seeds)

| Item | Setting | Source |
|---|---|---|
| Prompt | "Please describe this image in detail." in one user turn with the image, through the model's own chat template (`apply_chat_template(add_generation_prompt=True, tokenize=True, return_dict=True, padding=True)`), the `decode_hf_vlm.make_generate` form | CHAIR-500 question of E1, K2, N9; A-CONF §4 |
| Sampler | `do_sample=True`, temperature 1.0, top_p 1.0, top_k 0, repetition_penalty 1.0, num_beams 1, max_new_tokens 512; every other key from the snapshot's `generation_config.json`, recorded with its sha256 | K2 sampler; A-CONF §4 (repetition_penalty fixed at 1.0 because some snapshots set another value) |
| Seeds | seed ∈ {1, 2}; each fixed slice of the list order seeded with `torch.manual_seed(seed * 1000003 + index of the slice's first image)` | K2 rule |
| Batching | fixed slices of the A-N2 batch size of the model (table 4.1), left padding; the same slices for both seeds | A-N2 |
| Text | tokens up to the first EOS, `skip_special_tokens=True`, stripped; `n_tokens` and `hit_max` per caption (descriptive, no exclusion) | decode_hf_vlm |
| Images | each file checked against the committed list sha256 before decoding | decode_hf_vlm `manifest_items` form |
| Environment | venv-lb: Python 3.10, torch 2.5.1+cu121, torchvision 0.20.1+cu121, transformers 4.57.6, accelerate 1.15.0, num2words 0.5.14; pip-freeze sha256 must equal 685ffe2a… (A-E3 `venvs.lb`, as A-FAM) | A-N2 `venv`, A-FAM |
| Host rule | both seeds of one model on one host, one software stack, one GPU type | A-CONF binding 7 |

Every decode record holds: registration sha256, model key, hub id, revision, snapshot SHA256SUMS, seed, slice size, list sha256, generation_config and its sha256, merged `generate` kwargs, rendered template of the first message (template and prompt only) with sha256, package versions and freeze sha256, decoder sha256, GPU name, wall and GPU seconds, n captions, hit_max count. No caption text in any record.

### 4.4 Gold and matcher

CHAIR gold: `e1_chair_count.load_gt` on `annotations_trainval2014.zip` (sha256 031296bb…), i.e. COCO instance labels plus all reference captions of each image, mapped by `chair_synonyms.txt` (b685537b…). Matcher: `e1_chair_count.nodes`, `per_image`; sentence groups by `score_k2_n9.per_image_ext`. Both files are imported unchanged by path and sha (e1_chair_count.py 1e59ff12…, score_k2_n9.py b0f270c4…). Public annotations; no new gold; no project label file.

### 4.5 Arms

| Arm | X (method) | B (comparator) | Role |
|---|---|---|---|
| **P** (placebo, primary) | T1(C1) | C2 | decision family rows P_m, P_pool |
| **CT_L** (controlled truncation) | W_L(C1), L = 20, 40, 60 | C2 | decision family rows CT_L (pooled); per-model values descriptive |
| **Plant** | T1(C1)⁺ | C2 | sensitivity condition (Section 6.3) |
| Reverse | T1(C2) | C1 | descriptive |
| Seed check | C1 | C2 (both full) | descriptive: exchangeability by construction; printed |
| Other controls | T1(C1) | C2 | sentence tie-average, uniform random subset, frontier residual (`stats` keys `mcp_sent`, `mcp_rand`, `trf`): descriptive specification curve; the random subset is expected to leave a residual (it removes count, not order) |
| T2 | first ⌈s/2⌉ pieces of C1 | C2 | descriptive (A-CONF's other truncation) |

**Why T1 is primary.** It emulates stopping one sentence earlier, the mechanism by which the shortening methods of Table S3.2 gained precision. **Why word cuts.** At a fixed word position the stop does not depend on how a sentence ends, so CT_L isolates count matching from sentence-aligned stopping. Within one caption, a cut against its own full text is zero by construction at matched prefix (U of a cut is a prefix of U of the caption); that identity is a self-test (SELFTEST T3), **not evidence**.

### 4.6 Estimators

Per model and arm, `score_k2_n9.pair_arrays(B, X, ids)` and `stats(a, s)` unchanged give `raw`, `mcp_pref`, `mcp_sent`, `mcp_rand`, `trf`, `M_X`, `M_B`. Mratio and the share of images whose count the truncation lowered are computed beside them. Pooled values are means over models within each bootstrap draw.

### 4.7 Statistics

- **Bootstrap.** B = 10,000 draws of n image indices with replacement, `numpy.random.default_rng(20261203)`; **one index matrix for every model, arm and row** (paired across models, since the images are shared). Percentile intervals: 95% for reporting, 90% for TOST.
- **TOST (equivalence) for a row:** pass iff its 90% percentile interval lies inside (−1.0, +1.0) (α = 0.05 for each one-sided test).
- **"Survives Holm + SESOI" for a row** (the definition of Paper A S3 applied to a null): Holm-adjusted p < 0.05 over the rows of F (`holm_adjust` over `two_sided_boot_p`) **and** |point| ≥ 1.0.
- **Intersection-union.** VALIDATED needs every row of F to pass TOST; requiring all to pass controls the error of a false VALIDATED at 0.05 without splitting α (Berger 1982). NOT VALIDATED uses Holm over F.
- **Contrast (manipulation check), per model under T1:** Mratio_m ≤ 0.95 **and** raw_m ≥ +1.0 **and** the 95% lower bound of raw_m > 0. **Per cut depth (pooled):** the same three conditions on pooled values. A model or depth without contrast is uninformative: it cannot show that the control removed anything.
- **Sensitivity, per model:** the 95% lower bound of plant_m ≥ +1.0.
- **Depth read (pre-fixed, descriptive, Supplementary only).** OLS slope of pooled mcp on ln(pooled Mratio) over the four rungs T1, W60, W40, W20, with its 95% percentile interval from the same draws. Sentence: if the interval excludes 0, "The matched-prefix residual {grows | shrinks} as the cut removes more objects ({slope} points per unit of ln M, 95% interval [{lo}, {hi}])"; otherwise "The matched-prefix residual shows no trend with the depth of the cut ({slope} [{lo}, {hi}])".

---

## 5. Power and n

**Planning σ.** The only development value is the per-image σ of mcp under T1 for LLaVA-1.5-7B on CHAIR-500: 21.10 (A-CONF pilot, n = 495; its matched-prefix interval width 3.72 gives SE 0.95). A-CONF's planning σ = max(23.0, 1.25 × 21.10) = 26.37 covers other models. **No development value exists for Qwen2.5-VL, InternVL3 or SmolVLM2**; their σ is assumed ≤ 26.37.

**Sizing rule.** VALIDATED needs all four per-model TOSTs, so n is set for **joint** power ≥ 0.8 at a true difference of 0 under σ = 26.37 and independence across models (a lower bound: shared images correlate the rows positively). That gives n ≥ 8,861; **n = 9,000**. Per-model power ≥ 0.8 alone would need 5,956 (at σ 26.37) or 3,813 (at σ 21.10).

Normal approximation, SE = σ/√n, margin 1.0, α = 0.05; "survives" uses the worst Holm rank, 0.05/8:

| Quantity at n = 9,000 | σ = 21.10 (SE 0.222) | σ = 26.37 (SE 0.278) |
|---|---|---|
| TOST power per model, true 0 | 0.996 | 0.949 |
| all four TOSTs pass, true 0 | 0.98 | 0.81 |
| all four pass, true ±0.3 each | 0.76 | 0.43 |
| TOST per model, true 0.5 | 0.73 | 0.56 |
| pooled TOST, true 0 (cross-model correlation 0.25–0.5) | 1.00 | 1.00 |
| P(point ≥ 1.0) per model, true 1.36 (the pilot's point): power of NOT VALIDATED | 0.95 | 0.90 |
| P(point ≥ 1.0) per model, true 0.8 / 0.9 (inside the margin): NOT VALIDATED although the truth is within ±1.0 | 0.18 / 0.33 | 0.24 / 0.36 |
| P(point ≥ 1.0) per model, true 0.5 | 0.01 | 0.04 |

**The cliff, stated.** NOT VALIDATED follows the paper's own survival rule (Holm, then |point| ≥ 1.0), and at n = 9,000 Holm significance is nearly automatic once the point reaches 1.0. A control whose true residual is 0.8–0.9 on one model is therefore labelled NOT VALIDATED with probability about 0.2–0.35, although the truth lies inside the margin. This is accepted on purpose: such a control would hand a null comparison a "gain" that the paper's own rule counts as real about as often, which is the failure the rule exists to catch. **Why K2's kill rule is not reused.** K2's rule (|dP| > 1.0 or a 95% interval excluding 0) was written for n ≈ 500; at n = 9,000 an interval excludes 0 for any residual above about 0.45, so it would kill the control for biases well inside the SESOI.

Joint power for VALIDATED also multiplies in the CT rows and the contrast and sensitivity conditions; it is lower than the table's 0.81–0.98 when any of these is near its edge. The sizes cannot rescue a control that is biased by about +0.3 or more on every model: then VALIDATED is unlikely at any n this budget allows (0.43–0.76 above), and the honest label is INCONCLUSIVE unless the bias reaches the SESOI.

---

## 6. Decision rule (fixed now) and the sentences each label prints

### 6.1 Gates before scoring (any failure → NOT_RUN for that model; Section 9.2 lists them)

G-snap (snapshot file hashes), G-venv (freeze sha), G-load, G-par (wrapper at `do_sample=False` equals `decode_hf_vlm` greedy, string for string, on 8 list images), G-list (overlap counts equal the registered counts), G-done (both seeds complete for all 9,000 images, record sha checks), G-cap (Section 9.3).

### 6.2 First-match list

1. **NOT_RUN** — no model entered (Section 4.1), or the scoring pass raises an exception. Prints sentence N.
2. **NOT VALIDATED** — any row of F survives Holm + SESOI, in either direction (PREREG R.6); **or** any model with contrast fails sensitivity. Prints sentence F-row when at least one row survives, otherwise F-plant (Section 6.4).
3. **VALIDATED** — all of: (a) four models entered and all four have contrast; (b) they span at least two language-model lines; (c) P_m passes TOST for every m and P_pool passes TOST; (d) at least two of the three cut depths have contrast, and every depth with contrast passes TOST; (e) all four models pass sensitivity. Prints sentence V.
4. **INCONCLUSIVE** — otherwise. Prints sentence I with every failed condition of item 3 named in its fixed clause (Section 6.4).

The list is total and its labels are exclusive: a surviving row has |point| ≥ 1.0, so its 90% interval cannot lie inside (−1, +1). A depth without contrast never enters condition (d) but stays in F for item 2 (a control that creates a residual where nothing was removed still fails).

### 6.3 What each label means for Paper A

| Label | Contribution status | Text changes (Section 6.4) |
|---|---|---|
| VALIDATED | the count control stays among the results (83bf868 sec1 l.31), worded "validated on a known null for sampled captions of four models"; it is **not** promoted to a numbered contribution by this result alone | sec3 §3.3 last sentence replaced; sec1 l.11 one clause; sec1 l.31 parenthesis; sec3 §3.4 l.65 clause; sec10 l.11 parenthesis; sec10 l.15 and l.19 parentheses; sec11 l.30; S3 new paragraph |
| NOT VALIDATED | **removed** from the contribution and results list; Section 3.4 column 2 withdrawn for decoding methods; checklist item 3 of sec10 l.19 reworded | sec3 §3.3 and §3.4; sec1 l.11 and l.31; sec10 l.11, l.15, l.19; sec11 l.30; S3 new paragraph and the S3 heading "most of the raw gain is a count effect" reworded to "how gains change at matched count" |
| INCONCLUSIVE / NOT_RUN | stays "proposed, not validated" | sec3 §3.3 one sentence added; S3 new paragraph; sec11 l.30 one clause |

In every branch: the control is a confound control, not a quality score (Section 8.2 unchanged); Tables S3.1–S3.3 stay post hoc; no registered verdict changes.

### 6.4 Sentences (filled from result keys; braces are keys; nothing else varies)

Common head H (used by V, F, I): "A registered validation on {n} COCO development images (train2017; Supplementary S3) drew two sampling seeds from each of {n_models} models with {n_lines} language-model lines, removed the last sentence of each seed-1 caption and compared it with the full seed-2 caption, so that object choice does not differ in expectation"

- **V (VALIDATED), sec3 §3.3, replacing "No count-control result in this paper is therefore confirmatory, and the control is proposed, not validated.":** "H: raw precision rose by {raw_pool} [{raw_lo}, {raw_hi}] points, and the matched prefix left {mcp_pool} (90% interval [{mcp90_lo}, {mcp90_hi}]) pooled and within ±1.0 point for every model (two one-sided tests); it stayed within ±1.0 point when seed-1 captions were cut at {L_list} words, and it recovered a planted object-choice gain on every model. On captions decoded in this way the control removes a count difference that leaves object choice unchanged; this does not test the released outputs of Table S3.1, and the control is a confound control, not a quality score (Section 8.2). The re-scoring of Table S3.1 remains post hoc."
  - sec1 l.11: "We propose this per-image count match as the control itself; it is not validated." → "We propose this per-image count match as the control itself and validate it on a known null with four models (Section 3.3)." The sentence "No count-control result is confirmatory: …" keeps its list and adds: "the validation uses development images."
  - sec1 l.31: "The count controls (proposed, not validated)" → "The count controls (validated on a known null for sampled captions; Section 3.3)".
  - sec10 l.11: "(whether it removes all of it is not established; Section 3.3)" → "(a registered placebo test on development images found it within ±1.0 point of a known zero effect; Section 3.3)".
  - sec3 §3.4 (l.65): "and no registered test confirms it (Section 3.3)" → "and a registered placebo test on development images found it within ±1.0 point of a known zero effect for sampled captions (Section 3.3)" (added at G0-REG, FIXES J06).
  - sec10 l.15: "a control that is proposed and not validated (Section 3.3)" → "a control validated on a known null for sampled captions (Section 3.3)" (J06).
  - sec10 l.19: "**Pre-declare one count control** (proposed, not validated)," → "**Pre-declare one count control** (validated on a known null for sampled captions; Section 3.3)," (J06).
- **F (NOT VALIDATED), sec3 §3.3, replacing the same sentence; two forms (edited at G0-REG, FIXES J04).**
  - **F-row** (at least one row of F survives, in either direction): "H: the matched prefix left {failed_rows_text}, a real difference under this paper's own rule (Holm correction and the ±1.0-point SESOI){plant_clause}. The control is therefore not validated: the matched-prefix columns of Supplementary Tables S3.1–S3.3 describe how gains change at matched count, not how much of a gain is object choice." `{failed_rows_text}`: with one or two surviving rows, each as "{row name} {point:+.2f} [{lo}, {hi}] points" (95% interval), joined by " and "; with three or more, "differences beyond ±1.0 point on {k} of the {n_F} rows of the decision family (largest: {row name} {point:+.2f} [{lo}, {hi}] points; every row in Supplementary S3)". `{plant_clause}` is "; it also missed a planted object-choice gain for {models}" when sensitivity also failed, otherwise empty. Row names: "{model} under T1", "the pool under T1", "the {L}-word cut" (J04, J10).
  - **F-plant** (no row survives; a model with contrast failed sensitivity): "H: the matched prefix stayed below this paper's rule for a real difference but missed a planted object-choice gain for {models}. The control is therefore not validated: the matched-prefix columns of Supplementary Tables S3.1–S3.3 describe how gains change at matched count, not how much of a gain is object choice."
  - Both forms: sec1 l.11: "We propose this per-image count match as the control itself; it is not validated." → "We tested this per-image count match as a control, and it failed a registered placebo test with a known zero effect (Section 3.3)."
  - sec1 l.31: "The count controls (proposed, not validated), " is deleted from the list.
  - sec3 §3.4, after "no registered test confirms it (Section 3.3).": "Because the per-image control failed its placebo test (Section 3.3), column 2 is not proposed for decoding methods; for them the report keeps column 1 with M."
  - sec10 l.11: "(whether it removes all of it is not established; Section 3.3)" → "(it failed a registered placebo test with a known zero effect; Section 3.3)".
  - sec10 l.15: " and one pre-declared count-matched difference, a control that is proposed and not validated (Section 3.3)" → "; the per-image count control failed a registered placebo test (Section 3.3)" (the design's replacement repeated "M per system"; J04). sec10 l.19 item 3 → "**Report M beside every raw score**; the per-image count control failed a registered placebo test (Section 3.3)."
- **I (INCONCLUSIVE), sec3 §3.3, inserted before the unchanged sentence "No count-control result in this paper is therefore confirmatory, and the control is proposed, not validated.":** "H: the matched prefix left {mcp_pool} (90% interval [{mcp90_lo}, {mcp90_hi}]) pooled; {reason_clauses}. {closing}" (edited at G0-REG, FIXES J05) `{closing}` is "The matched prefix did not stay within ±1.0 point of the known zero effect, and no row reached this paper's rule for a real difference." when any row of F failed its two one-sided tests, and otherwise "The matched prefix stayed within ±1.0 point of the known zero effect, but the conditions for a validation were not all met." `{reason_clauses}`, joined by "; ", one per failed condition of item 3, in this order: (a) "the shortening did not lower the count enough to test the control for {models}"; (b) "the language-model lines were fewer than two"; (c) "the interval crossed ±1.0 point for {rows}"; (d) "fewer than two cut depths lowered the count" or "the interval crossed ±1.0 point at {L} words"; (e) "the planted gain was not detected for {models}" (only for models without contrast; with contrast it is item 2); (f) "only {n_models} of the four models completed both seeds".
- **N (NOT_RUN):** "A registered placebo test of the control (Supplementary S3) did not run to completion ({reason}); the control remains proposed, not validated."
- **sec11 l.30 (edited at G0-REG, FIXES J04).** Appended in branch I: "A registered placebo test with {n_models} models was inconclusive (Section 3.3)." Appended in branch N: "A registered placebo test of the control was not completed (Section 3.3)." (J11) In branch F (both forms), the paragraph's last sentence is replaced by: "The control failed a registered placebo test with a known zero effect on {n_models} models (Section 3.3)." In branch V it is replaced by: "A registered placebo test on development images found the control within ±1.0 point of a known zero effect for four models (Section 3.3); the published comparisons were not re-tested."
- **S3 paragraph (every branch):** the per-model table (raw, Mratio, share lowered, mcp with 95% and 90% intervals, Holm p, sentence tie-average, random subset, frontier residual, plant, reverse orientation, seed check, T2), the CT table (per depth, pooled and per model), the depth-read sentence (4.7), the power statement of Section 5 and the label.

Word budget (edited at G0-REG, FIXES J10): net of the sentence replaced, V ≤ 140 words, F ≤ 140, I ≤ 160 (PREREG Part I R.6); the S3 paragraph is outside the main-text count.

---

## 7. What the evidence in hand predicts (not foregone)

- **LLaVA-1.5-7B.** The A-CONF dev pilot on CHAIR-500 (post hoc, pre-specified, not registered) gave T1: mcp +1.36 [−0.54, +3.18], raw +4.02, Mratio 0.912, share lowered 0.277, plant +10.25; T2: mcp +1.96 [−0.09, +3.93]. If the true LLaVA residual is near +1.36, P(its point ≥ 1.0) is about 0.90–0.95 at n = 9,000, and with Holm it would survive: **NOT VALIDATED is the most likely single branch**. If it is near +0.5, TOST passes with 0.56–0.73: INCONCLUSIVE or VALIDATED. DEC-1119a's re-price (P(LLaVA admitted) about 0.12) said the same in A-CONF's frame.
- **The other three models.** No caption of theirs exists on these images or under this sampler; their direction is unknown. Their sentences are longer or shorter than LLaVA's, which changes how often T1 removes a new class (the contrast condition).
- **This design is therefore a test that can fail**, and its most likely outcome on the evidence in hand is that the matched prefix is withdrawn as a contribution. The team keeps T1 and ±1.0 as A-CONF fixed them; it does not shop for a truncation or margin.

---

## 8. Tiers and prior looks (disclosure)

- **Tier of every number:** registered validation on development images. Not confirmatory for any Paper A claim; not image-out-of-sample; no test set.
- **Prior looks:** K2 (registered seed placebo, LLaVA, CHAIR-500, prediction HELD, failed-fidelity harness); E1 re-scoring of 15 published comparisons (post hoc); A-CONF dev pilot (T1 and T2, post hoc); DEC-1119a re-price. All on CHAIR-500 or released outputs; none on the CCV list.
- **Harness fidelity (A-59).** `decode_hf_vlm.py` has no published-number fidelity check. The null is within the harness (both seeds share it), so the test's validity does not need one; the price is scope: sentence V says "on captions decoded in this way" and does not extend to the released outputs of Table S3.1.

---

## 9. Hosts, runs, gates and cost

### 9.1 Hosts

Two GPU hosts in parallel, each RTX 3090, 3090 Ti, 4090 or 5090 (≥ 24 GB): the investigator's PC (first choice, PI-1127m/PI-1129b) when free, otherwise rented (the host bundle of `scripts/host_bundle/`). **Never the laptop.** Host A: `llava15_7b`, `qwen25vl_7b`. Host B: `internvl3_8b`, `smolvlm2_2b`. Each model's two seeds run on one host. Scoring runs once on host A after host B's caption files are pushed to it sha-checked. The HF read token goes to hosts on stdin only.

### 9.2 Run order (each step writes a record; no step reads a caption except the scorer)

1. Host setup, venv from the pinned freeze (G-venv); code tree `sha256sum -c` (G1 SHA256SUMS).
2. Fetch `val2014.zip` (official COCO URL) and `annotations_trainval2014.zip`; record size and sha256 of each; the annotations zip must equal 031296bb… (stop otherwise).
3. List walk (Section 4.2): step (i) on the laptop before the host starts (ids only; the candidate order is pushed, the exclusion lists are not); steps (ii) and (iii) on host A, CPU; list pulled, hashed and committed on the laptop through the gatekeeper **before any decode**; G-list.
4. Per model: snapshot fetch at the pinned revision, G-snap; G-load; G-par on 8 list images; speed step on the first 64 list images of each seed. These are the start of the real runs, kept in the partial files and resumed from there (per-slice seeding makes a resumed run repeat its draws), so the speed step adds no caption.
5. Decode seed 1 and seed 2 per model, resume from partial files after any crash; G-done.
6. Push host B captions to host A (sha-checked); **one** scoring pass `score_ccv.py score`; result JSON and sidecar pulled; one judge reads it (labels recomputed by hand from keys).
7. Keep the captions (one tar per model, sha256) as item O-6 decides; delete images, snapshots and any caption copy from rented hosts; host clean-up (PI-1115s).

### 9.3 Cost and caps (planning rates; replaced by the measured speed step)

| Model | rate (s per caption) | captions | GPU-h |
|---|---|---|---|
| llava15_7b | 1.2 (K2 on M2, batch 8) | 18,000 | 6.0 |
| qwen25vl_7b | 2.5 (A-CONF planning) | 18,000 | 12.5 |
| internvl3_8b | 3.0 (assumed, batch 2) | 18,000 | 15.0 |
| smolvlm2_2b | 1.0 (assumed) | 18,000 | 5.0 |
| reserve idefics3_8b | 3.5 (assumed) | 18,000 | 17.5 |

Decode 38.5 GPU-h for the four primaries; with setup (2 × 1.5 h), fetch (0.5 h), list walk (0.3 h), G-par and speed (4 × 0.3 h) and scoring (1.0 h): **about 44 host-hours, about 22 h wall on two hosts**, 300,000–450,000 VND at the logged 6,788–10,058 VND/h if both hosts are rented. **Cap per model:** 1.5 × its measured projection; a model over cap stops (NOT_RUN for that model). The absolute ceilings of PREREG Part I R.8 also bind (pre-decode check of the summed projections against 58 GPU-h; backstop 87 GPU-h for the whole study; added at G0-REG, FIXES J07). Disk: val2014.zip 6.6 GB, snapshots about 50 GB per host, captions under 0.5 GB. Money is not a constraint (PI rule of 2026-11-10); the coordinator tells the investigator when the balance falls below his top-up line.

### 9.4 Scoring CPU

Per arm and model, `pair_arrays` once and `stats` on 10,000 draws: implemented as a weight-matrix product (draw × image multinomial counts, float32, 10,000 × 9,000 ≈ 360 MB) over per-image sums, which is exact for these ratio-of-sums statistics; `trf` uses `stats` per draw unchanged (the slow path, about 30 min per model on a 16-thread host). Planned under 1 h on host A.

---

## 10. Custody

- **Never committed or deposited:** images, captions, per-image rows, the snapshot files. **Committed:** the registration, the CCV list (COCO id, file name, image sha256), the code with SHA256SUMS, self-test records, decode records (no text), the result JSON and sidecar (aggregates, intervals, p-values, labels, sentences).
- **No label, key, assignment or practice file** is an input of any step. **Test-id lists** (`exclusion.json` and the lists of PREREG Part I R.3.2; the C-PVR owner register is not read, FIXES J01) are read **by id only, on the laptop**, in walk step (i); no test image, caption, label or score is read, and the lists never travel to a host. Gold = public COCO 2014 annotations. No caption is scored by a model. No new gold (rule of PI, existing labels only).
- **Write-once outputs**; a second write is refused; an exception leaves only a `NOT_RUN` record.
- `python3 -I -B` for every script; the scorer imports `e1_chair_count.py` and `score_k2_n9.py` by path after a sha check (as `a_conf_pilot.load_by_path`), never through `sys.path`.
- Captions travel only host A ↔ host B (sha-checked) and to the store PREREG Part I R.11 names; no laptop step reads a caption (edited at G0-REG, FIXES J08).
- The laptop sees: the list, the records, the result JSON. Before commit: the n-gram caption scan and the host scan of the commit gate.

---

## 11. Code to write at G1 (nothing exists yet)

`scripts/a_ccv/`:
- `build_list.py` — the walk of Section 4.2 (reads ids, file names, image bytes for sha256 and RGB check, the annotation file for instance presence only); writes `CCV_LIST.tsv` and `CCV_LIST.json` (counts per exclusion list, ids_sha256).
- `decode_ccv.py` — the sampler wrapper: `decode_hf_vlm.load()` and the `make_generate` input form unchanged; adds the Section 4.3 kwargs and per-slice seeding; partial files and resume; G-par mode; records of Section 4.3.
- `score_ccv.py` — T1, W_L, T2 and X⁺ (re-implemented; T1 and T2 must equal the A-CONF definitions on the SELFTEST fixtures, because `scripts/a_conf/a_conf_trunc.py` (60f51a91) is **not committed** and is not an input); `pair_arrays`, `stats`, `two_sided_boot_p`, `holm_adjust` imported unchanged; bootstrap, TOST, contrast, sensitivity, depth read, first-match verdict, sentence filler, write-once result.
- `test_ccv.py` — SELFTEST_PLAN.md.
- `SHA256SUMS`.

G1 commits the code, its SHA256SUMS and the self-test records under one ruling; no real-data run before G1.

---

## 12. Outputs and keys

`data/results/a_ccv/CCV_RESULT.json` (+ `.sha256`), schema `vsps.a_ccv_result.v1`:

- `registration`, `registration_sha256`, `code_SHA256SUMS_sha256`, `list_sha256`, `n_img`, `n_boot`, `boot_seed`, `models_entered`, `lm_lines`, `not_run` (per model, reason).
- `per_model.<m>.<arm>` for arm ∈ {P, CT20, CT40, CT60, plant, reverse, seedcheck, T2}: `raw`, `mcp`, `mcp_sent`, `mcp_rand`, `trf` each as {`est`, `ci95`, `ci90`, `p_boot`}; `Mratio`, `share_lowered`, `M_X`, `M_B`, `k_mean`.
- `pooled.<arm>`: the same keys.
- `family`: the 8 rows with `est`, `ci90`, `p_boot`, `p_holm`, `tost_pass`, `survives`.
- `contrast` (per model, per depth), `sensitive` (per model), `depth_read` {`slope`, `ci95`, `sentence`}.
- `verdict` ∈ {VALIDATED, NOT VALIDATED, INCONCLUSIVE, NOT_RUN}, `first_match_item`, `reasons` (list), `sentences` {`sec3`, `sec1_l11`, `sec1_l31`, `sec3_4`, `sec10_l11`, `sec10_l15`, `sec10_l19`, `sec11_l30`, `S3`} filled from keys; `sentence_form` ∈ {V, F-row, F-plant, I, N} (`sec10_l11` and `sentence_form` added at G0-REG, FIXES N2).
- `python_version`, `numpy_version`, host GPU names, wall times.

Decode records: `data/results/a_ccv/decode/<m>_s<seed>.record.json` (+ `.sha256`), no caption text.

---

## 13. Open items (ruled at G0-REG by CC-614; PREREG Part I)

- **O-1:** ruled in R.3 (pool rebuilt from id files; named lists with exact counts; candidate order 19,255, sha256 2e7ef6d5…; the C-PVR owner register is not an input). The second half of O-1 (later studies drawing from this part of the A-T3 order): MT4 T2-2000 (all 2,000 ids) and VSPS-J M0 dev-touched (2,070) lie in it and are dropped; RELATION and XLING drew from train2014 and do not.
- **O-2:** ruled in R.5 (lines read from the pinned snapshot at G1).
- **O-3, O-4:** ruled in R.8 (the investigator's PC first, rentals allowed; absolute GPU ceiling; speed step replaces the assumed rates).
- **O-5:** ruled in R.10 (no promotion by this result).
- **O-6:** ruled in R.11 (PC disk or laptop ext4 home outside the repository; Drive only with the investigator's yes, Q-614b).
- **New at G0-REG:** ownership of restval (R.4, Q-614a).

---

## 14. Ruling CC-614 (G0-REG), written in

- **Decision:** CONDITIONAL GO 87, IRREVERSIBLE tier (bar 85; a registration fixes the analysis and the image list before any decode). One-judge registration read (PI-1203a: no review rounds), no Codex reader. This text, `UML.md`, `SELFTEST_PLAN.md`, `OPEN_ITEMS.md`, `FIXES.tsv` and `SHA256SUMS` are the EXPECTED package of CC-614.
- **Closed in this text (BLOCKING):** J01 (no C-PVR owner register, no Karpathy caption file: pool from id files, hash-checked), J02 (named exclusion lists with exact counts; MT4 T2-2000 dropped; candidate order 19,255, sha256 2e7ef6d5…), J03 (restval ownership ruled, R.4), J04 (sentence F in two sign-neutral forms), J05 (sentence I closing in two forms), J06 (branch V leaves no "not validated" text), J07 (order-free GPU ceiling: summed projections ≤ 58 GPU-h before any decode, backstop 87), J10 (word budgets V ≤ 140, F ≤ 140, I ≤ 160, worst cases counted). NON-BLOCKING: J08, J09, J11, N1–N3.
- **Measured by the judge at G0-REG (`python3 -I -B`, counts and hashes only, no id printed):** pool 26,077 with `pool_ids_sha256` 1bacbc77… and D1/D2/smoke equal to `a_t3_lists.json`; the R.3.2 counts; the candidate count and sha256; the power table of Part II Section 5. Every model pin of Part II Section 4.1 equals the A-N2 registration; `e1_chair_count.py` 1e59ff12…, `score_k2_n9.py` b0f270c4…, `decode_hf_vlm.py` e2de1881…, `chair_synonyms.txt` b685537b…, the venv freeze pin 685ffe2a… (A-FAM) and the annotation zip pin 031296bb… (K2 addendum) are as the design cites them; `scripts/a_conf/a_conf_trunc.py` is indeed not committed (`git ls-files scripts/a_conf`).
- **Exposure recorded, nothing used:** the design author opened `c_pvr_owners.json` (Part II Section 0); the judge's own custody slips are listed in CC-614 ("What I checked"). Neither enters any number or rule of this registration.
- **What it licenses:** this commit only (R.13).
