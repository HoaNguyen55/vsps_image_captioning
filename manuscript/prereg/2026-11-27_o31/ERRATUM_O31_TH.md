# ERRATUM O31-TH to PREREG_DRAFT_O31_v3.md (5b33480b) and ERRATUM_O31_5.md (ababc533): three added theory-testing quantities, T1, T2 and T3, in a family TH outside every registered family, gate and stop rule

Written by ruling CC-556 (2026-11-30) from the draft of the depth-brief agent (draft sha 5a795cf0; depth brief folder SHA256SUMS fd519d7a, DEPTH_BRIEF.md 3cae236e). T1 is committed before P1 writes its k0.json; T2 and T3 before the t0 of G3's launch.json, and in every case before any G3 output exists.
It adds only. It changes no hypothesis, threshold, margin, seed, set, grid, gate, estimand, statistic, family, cap, stop rule, decode, training run or job order. TH is a registered secondary, theory-testing family on development data; it is not a test of the paper's hypotheses.

[COORDINATOR: state at commit, by record: G2 running (shards done 33 of 38 at 2026-11-29T23:49:42Z, operator record); P1 not run (no k0.json of P1 exists); no G3 folder, launch.json or output on the test computer or the laptop (by the operator's records and the laptop's stage folder, read at 2026-11-29T23:51:41Z); the G3-read code is committed at c4807d1 and has run on no G3 output; no TH code exists; this erratum is committed before P1 writes its k0.json and before G3's launch.json t0, so no fallback label applies]

**Commit-point fallback.** If P1's k0.json exists when this text is committed, T1 is labelled "development, defined after P1's k0.json existed" in every place it is reported, and is still computed by the rules below. If any G3 output exists when it is committed, T2 and T3 carry the same label with "G3 output" in place of "P1's k0.json".

**What this erratum adds.**
- Three secondary quantities, T1, T2 and T3, each with its definition, statistic, resampling unit, interval, margin, readings (SUPPORTED, REFUTED, INCONCLUSIVE, NOT ASSESSABLE) and never-write lines.
- One family, TH, with three members, controlled within TH only and reported in its own table.
- Code owed (TH-6): one CPU driver with self-tests and mutants, committed by a later ruling before any TH computation on a registered output.

**What it does not change.** No member of TH enters the primary family, the secondary family, family T or family T3. No TH result can move, license or block any registered verdict, any stop rule (K0-K6), the choice of OP\*, OP_mid, OP_25 or OP_75, or any GPU job. TH adds no decode, no training run and no GPU-hour. Every input is a file that the registered runs already write. ERRATUM_O31_4 to _8, _G2, _KG and _KE keep their precedence; TH reads their definitions and changes none of them.

**What the ruling judge read.** The committed G3-read tree 4b82aae0 (ext4 copy of ruling CC-553's expected tree): src/o31/gate.py, store.py, a8.py, verify.py, train.py, g3read.py, vcoco.py, decode.py, g3.py, eb3.py and g3score.py; scripts/recall_funnel.py (6313f1b2), scripts/person_uncap.py and rescap/chair.py by function; the registration files named below. No k0.json, store, probe output, decode, preds.json or host record was opened. No constant below is taken from any output or from the gate preview of errata 6 and 7.

---

## TH-0. Common definitions (T1-T3)

**Lexicon and extractor.** L is the 113-noun CHAIR-vi lexicon. The mentions of a text u are M(u) = set(`rescap.chair.objects_in`(u)), with no `canonical` mapping and no hypernyms on either side (ERRATUM_O31_KG KG-1; ERRATUM_O31_KE KE-1). The lexicon order used for ties is the key order of `rescap.vi.lexicon.NOUN_CLASSIFIER`.

**Training records.** 𝓡 is the set of raw stage-1 records that P1 passes to `gate.run_k0`: the `--records` folder minus the `--exclude` list, identified by k0.json's `inputs.n_records`, `inputs.n_excluded` and `inputs.exclude_sha256`, with the probe tables identified by `inputs.tables`. Training gold: G_i = ∪_{r ∈ reference_captions(i)} M(r), as in `gate.store_funnel` and `recall_funnel.py`.

**Arms and their records.** For each arm the records that `store.rebuild` receives are 𝓡_a = `store.uncap`(R_a)[0], where:
- S1: R_S1 = 𝓡 with the recorded statuses (no status step), built with `scaled=False` (k0.json key `s1`);
- S2: R\* = [`verify.apply_states`(rec, tables at `decision.op_star.op`)[0] for rec in 𝓡], built with `scaled=True` (k0.json `decision.op_star`);
- A-3: the same R\* built with `scaled=False` (PREREG §8 table row A-3, "B = 9 fixed instead of scaled"; ERRATUM_O31_5 E-B6, "O31 verdicts at OP\*, B = 9"). Its store is the output of `a8.arm_store`(R\*, False, "A3", None). Because `person_uncap` depends only on the records and their statuses, 𝓡_A3 = 𝓡_S2 by construction; it is computed from P1's inputs and never from an A-3 output.

`person_uncap` changes `text_vi` (and the class that `objects_in` returns) of some UNCERTAIN person propositions, so the pool is taken after the uncap, per arm, as the store builder sees it.

**Reproduction check (run time, fail closed).** Before any TH number of an arm is computed, the driver rebuilds the arm's rows and refuses unless `store.store_sha`(rows) equals k0.json's `s1.sft_sha256` (S1) or `decision.op_star.sft_sha256` (S2), and unless the arm's `sft.jsonl` under the store folder (`<store-dir>/<store>/sft.jsonl`, the path convention of g3.py) has the same sha. A refusal makes every TH reading that uses that arm NOT ASSESSABLE, and the matter goes to a ruling.

**Pool, supported set and store mentions of record i in arm a** (the stages of `recall_funnel.stage_texts`):
- P_ai = ∪_{p ∈ propositions(i)} M(p.text_vi) (`all_props`);
- V_ai = ∪_{p : status SUPPORTED} M(p.text_vi) (`supported`);
- S_ai = M(`store.detailed_captions`(rows_a)[image_id(i)]) (`sft_caption`); a record with no detailed row has S_ai = ∅ and is in no T2 store mean (TH-2).

**Strata (training gold only).** For each c ∈ L, n_c = #{i ∈ 𝓡 : c ∈ G_i}. Order the classes with n_c ≥ 1 by n_c descending (ties: lexicon order). Let F_c be the cumulative share of Σ n_c up to and including c. Frequent: F_c ≤ 0.50. Mid: 0.50 < F_c ≤ 0.80. Rare: F_c > 0.80. (A class whose cumulative interval straddles an edge is therefore in the lower-frequency stratum.) Classes with n_c = 0 are in no stratum. The edges are fixed here without reference to any output.

**Test set, gold and decodes.**
- KTVIC test 558, `data/lb/sets/ktvic_test.tsv` (sha256 456243c0…), read with `g3read.items_of`. KTVIC test is spent and in its development role (PREREG §3.3, l.55; PREREG l.18); TH reads it only in that role.
- Gold H_j = ∪ M(r) over image j's references, read with `g3read.references` from the KTVIC test reference file whose sha256 is entered in the decision log under ruling CC-543 W3 (a). The driver refuses a reference file with another sha, or with a minimum or maximum number of references per image other than 5.
- Decodes: the registered seed-42 preds.json of S0, S1 and S2 from G3 and of A-3 from G4, each read with `vcoco.read_decode` (which refuses a file that differs from its .sha256 sidecar or whose ids differ from the items list); each sha must also equal the sha in its decode record. D_Xj = M(caption of image j by system X).

**Barred sets.** No TH quantity reads UIT-ViIC test 231, the Karpathy test (tier 2), any tier-3 set, KV-4,224, AMBER, M-HalDetect or any set other than KTVIC train (in-sample design data) and KTVIC test 558 (development role).

**Resampling.** Every TH interval is a percentile 95 % interval from B = 10,000 replicates of numpy.random.default_rng(20261130) (a new seed, fixed here). Units are stated per quantity. The strata, the eligible class set, θ̂ and the group labels are held fixed in every replicate. A replicate in which a statistic is undefined (a zero denominator or an empty group) counts on the null side of that statistic's one-sided p and is reported (the convention of ERRATUM_O31_1 E9). If undefined replicates exceed 10 % of B, that reading is NOT ASSESSABLE.

**NOT ASSESSABLE for all of TH that needs OP\*.** If k0.json's `decision` is null (an incomplete run) or `decision.op_star` is null (no feasible point), T1, T2 at S2, T3 and its secondary pair are NOT ASSESSABLE. A K0 FAIL does not by itself make T1 NOT ASSESSABLE (T1 needs no trained student); T2 and T3 are NOT ASSESSABLE for every arm that is not trained or decoded.

---

## TH-1. T1: the stratified funnel stage from `all_props` to `supported`

**Theory.** Prop. 1 (1b) of the depth brief: at the trained operating point, the share of present-and-proposed classes that pass the verifier is lower in the rare stratum than in the frequent stratum.

**Definition.** For arm a ∈ {S1, S2} and stratum g:

ψ_a,g = Σ_{i} |V_ai ∩ G_i ∩ L_g| / Σ_{i} |P_ai ∩ G_i ∩ L_g|, over i ∈ 𝓡_a (a ratio of sums).

**Statistic.** Δψ_a = ψ_a,freq − ψ_a,rare. Primary: a = S2 (OP\*). Secondary, descriptive: a = S1.

**Interval.** Bootstrap over training records (unit: the record, drawn with replacement from 𝓡). One-sided p for the null Δψ_S2 ≤ 0.

**Margin.** 0. The prediction is a sign; no scale for a positive margin exists before this read.

**Readings (a = S2).** SUPPORTED iff the lower bound of Δψ_S2 > 0. REFUTED iff its upper bound < 0. INCONCLUSIVE otherwise. NOT ASSESSABLE iff Σ_i |P_ai ∩ G_i ∩ L_rare| < 200 for a = S2, or the reproduction check of TH-0 refuses for S2, or the OP\* rule of TH-0 applies.

**Disclosure.** The S1 inputs (FAIR's recorded statuses, and an S1 arm in the P0r preview) existed before this text; only the S2 arm is defined before any P1 output. The S1 row is therefore descriptive only.

**What it is not.** ψ is a stage ratio on caption-derived gold of KTVIC training records. It is not a retention, not a verifier accuracy and not a measure on Vietnamese propositions (never-write row 18).

**Reads:** 𝓡 and its reference captions; the probe tables of k0.json `inputs.tables` (sha-checked), through `verify.apply_states` at `decision.op_star.op` only; k0.json's `inputs`, `s1.sft_sha256`, `s1.store`, `decision.op_star.op`, `decision.op_star.sft_sha256` and `decision.op_star.store`, and nothing else of k0.json. **GPU-hours:** 0.

---

## TH-2. T2: the plug-in student against a pull toward the base model, by stratum mentions

**Theory.** Prop. 2b and 2c′ of the depth brief. Plug-in: a greedy student names fewer rare classes per caption than its store does, and about as many or more frequent classes. Pull toward S0: the student's mention counts move toward S0's in every stratum.

**Definitions.** For stratum g:
- store side: m_a,g = mean over the records i ∈ 𝓡_a that have a detailed row in store a of |S_ai ∩ L_g|, for a ∈ {S1, S2} (the rows the student is trained on);
- test side: m̃_X,g = (1/558) Σ_j |D_Xj ∩ L_g|, for X ∈ {S0, S1, S2};
- for each student X ∈ {S1, S2}, with its own store a = X: ΔM_X,g = m̃_X,g − m_a,g and π_X,g = m̃_S0,g − m_a,g.

**Gold.** ΔM and π use no gold label; training gold enters only through the strata of TH-0.

**Interval.** Joint bootstrap: store records and test images resampled independently, each with replacement within its own set; ΔM and π recomputed in each replicate.

**Readings (primary X = S2; X = S1 descriptive), applied in this order:**
1. NOT ASSESSABLE iff S0's, X's or the store's file is missing or fails its sha check, K3 (ERRATUM_O31_8 E8-1) stopped X on KTVIC test, or the OP\* rule of TH-0 applies.
2. Let PLUG-IN := the upper bound of ΔM_X,rare < 0 and the lower bound of (ΔM_X,freq − ΔM_X,rare) > 0. Let PULL := in every stratum g, the interval of ΔM_X,g excludes 0 on the side of sign(π_X,g) (point value of π).
3. BOTH iff PLUG-IN and PULL; else PLUG-IN iff PLUG-IN; else "PULL (plug-in prediction refuted)" iff PULL; else REFUTED iff the lower bound of ΔM_X,rare > 0 and the upper bound of ΔM_X,freq < 0; else INCONCLUSIVE.

**Also reported, descriptive only:** β̂_X = (Σ_g ΔM_X,g) / (Σ_g π_X,g), with the sentence that the depth brief's 2b gives it a pull-fraction meaning only under a sampling decode and that the registered decode is greedy (row 47).

**Exchangeability.** The store side is on KTVIC train records and the student side on KTVIC test images; T2 assumes that the two are exchangeable in their mention counts, and the paper states this beside every T2 row.

**Margin:** 0, as in TH-1. **GPU-hours:** 0.

---

## TH-3. T3: the per-class step in the gold-free survival ratio

**Theory.** Prop. 2c′ of the depth brief: under greedy decoding, student recall of a class depends on its survival ratio A_c through a step at a mention threshold θ, not linearly on the change in supervision recall (the default account, which A-1's registered band encodes).

**What a reading can show.** D > 0 rejects "the change in student recall is linear in the change in supervision recall, with one common shift for all classes". It is also produced by any relation that is convex in A_c around θ̂; it does not by itself show a step. A linear account cannot be supported by T3: no detected step is INCONCLUSIVE, never "linear copying holds".

### Survival ratio (no gold label)

A_a,c = Σ_{i ∈ 𝓡_a} 1[c ∈ S_ai ∩ P_ai] / Σ_{i ∈ 𝓡_a} 1[c ∈ P_ai]; undefined when the denominator is 0. Only stage-1 propositions and store captions enter; no reference, gold or label does. A record with no detailed row counts as not surviving.

### Per-class recalls

- Store side, training gold: e_a,c = Σ_i 1[c ∈ S_ai ∩ G_i] / Σ_i 1[c ∈ G_i], over i ∈ 𝓡_a.
- Student side, test gold, on a fold F: r_X,c(F) = Σ_{j ∈ F} 1[c ∈ D_Xj ∩ H_j] / Σ_{j ∈ F} 1[c ∈ H_j].

### Folds (cross-fitting)

The 558 test images are split by the parity of the integer image id (the integer reading of ERRATUM_O31_KE KE-2): fold E holds the even ids, fold O the odd ids. If any id is not a string of decimal digits without a leading zero, T3 is NOT ASSESSABLE and the matter goes to a ruling. θ̂ is fitted on one fold and the outcome is read on the other, in both directions, so a class's test noise never enters both its grouping and its outcome.

### Eligible classes (gold counts and stage-1 counts only; no A-3 output)

A class c is eligible iff:
- #{j ∈ E : c ∈ H_j} ≥ 10 and #{j ∈ O : c ∈ H_j} ≥ 10 (at this cut one image moves a per-fold recall by at most 10 points);
- #{i ∈ 𝓡 : c ∈ G_i} ≥ 20;
- #{i ∈ 𝓡_S1 : c ∈ P_S1,i} ≥ 20 and #{i ∈ 𝓡_S2 : c ∈ P_S2,i} ≥ 20 (the second pool is that of OP\*, shared by S2 and A-3, computed from P1's inputs).

### The mention threshold, from S1 only, sealed before A-3 is read

For a fold F and each eligible class c with e_S1,c > 0, ok_c(F) = 1[r_S1,c(F) ≥ 0.5 × e_S1,c]; classes with e_S1,c = 0 have ok_c(F) = 0.

θ̂(F) = the value g in {0.05, 0.06, …, 0.95} that minimises Σ_c 1[(A_S1,c ≥ g) ≠ ok_c(F)] over eligible classes. Ties go to the smallest g.

θ̂(E) and θ̂(O) are deterministic functions of S1's store, S1's KTVIC test decode, the gold and the rules above; no choice remains after this text. The seal therefore guards against a change of code or rule, and is enforced by record:
1. `th.py theta` writes `th_theta.json` (θ̂(E), θ̂(O), the eligible classes, the S1 group inputs) once, with a .sha256 sidecar, and refuses any A-3 path.
2. The sha256 of `th_theta.json` is entered in the decision log before `th.py read` is run, and before G4's launch.json t0 where the S1 decode exists by then.
3. `th.py read` refuses unless `--theta-sha` equals the sha of the given file and that sha appears in the decision log line named by `--theta-log` (the operator checks this by record).

### Groups, for reading fold F′ with θ̂ from the other fold F

- up-crossers: eligible classes with A_S1,c < θ̂(F) ≤ A_A3,c;
- down-crossers: A_A3,c < θ̂(F) ≤ A_S1,c;
- non-crossers: all other eligible classes.

### Statistic

On fold F′, over the eligible classes that are not down-crossers:
- Δr_c = r_A3,c(F′) − r_S1,c(F′) and Δe_c = e_A3,c − e_S1,c;
- (α̂, b̂)(F′) = the ordinary least-squares line Δr = α + b Δe (with an intercept: linear copying with one common shift);
- res_c = Δr_c − α̂ − b̂ Δe_c;
- D(F′) = mean res over up-crossers − mean res over non-crossers.

D = ½ [D(O, θ̂ from E) + D(E, θ̂ from O)]. Down-crossers are reported with their own mean residual and do not enter D.

### Interval

Two-way bootstrap: in each replicate, one draw of class indices with replacement is made from the eligible classes and used in both directions (in each direction a drawn class keeps that direction's group label, and drawn down-crossers of that direction are dropped; a replicate with an empty group in either direction is undefined); the test images are resampled with replacement within each fold; θ̂, the group labels and the training-side quantities (A, e) are held fixed; r, α̂, b̂, res and D are recomputed. One-sided p for the null D ≤ 0. The interval is conditional on the eligible class set and on θ̂; the paper says so beside every T3 row.

**Leave-one-class-out.** D is recomputed with each up-crosser left out in turn (and α̂, b̂ refitted). If any of these values is ≤ 0, a SUPPORTED reading is reported as "SUPPORTED (fragile: one class carries the sign)".

### Margin: 0

Under the linear account with a common shift, the residuals from the fitted line have expectation 0 in every group fixed in advance, so the null value of D is 0 whatever the slope and shift. The support rule requires the interval to exclude 0 (lower bound > 0). No scale for a positive margin exists before this read.

### Cross-fold step table (S1 only)

For each direction (θ̂ from F, outcome on F′): the mean of r_S1,c(F′) / e_S1,c over eligible classes with e_S1,c > 0 and A_S1,c < θ̂(F), against the same mean over A_S1,c ≥ θ̂(F). "The step holds out of fold" in a direction iff both means are defined and the first is below the second; it "fails out of fold" iff both are defined and the first is not below the second; if either side is empty, that direction is undefined and neither holds nor fails.

### Readings (primary pair S1 → A-3)

- SUPPORTED iff the lower bound of D > 0 and the step holds out of fold in both directions.
- REFUTED (of the step account) iff the upper bound of D < 0, or the step fails out of fold in both directions (both defined).
- INCONCLUSIVE otherwise.
- NOT ASSESSABLE iff:
  - in either fold there are fewer than 6 up-crossers or fewer than 10 non-crossers; or
  - A-3's store or decode does not exist or fails its checks (K1 fired, K0 stopped, G4 stopped, or K3 stopped A-3 on KTVIC test); or
  - the A-3 store check below fails or cannot be made; or
  - the reproduction check of TH-0 refuses for S1 or S2, or the OP\* rule of TH-0 applies; or
  - undefined replicates exceed 10 % of B.

**The A-3 store check (fail closed).** T3's primary pair is read only if the sha256 of the A-3 `sft.jsonl` that the driver reads equals both (i) the store sha in A-3's G4 training record (in the committed convention of eb3.py's training record, the field `store_sha256`; if the G4 code writes another field, the ruling that reads the G4 code names it) and (ii) the sha that `a8.arm_store`(R\*, False, "A3", None) returns on 𝓡. Until a ruling has read the G4 code and named that record, the primary pair is NOT ASSESSABLE by this rule.

### Secondary pair: S1 → S2 (descriptive)

The same statistic with S2 in place of A-3 (θ̂ unchanged), read from G3 alone, always labelled "verifier and budget change together (ERRATUM_O31_5 E-B6), so θ may move with the budget". It is read even when the primary pair is NOT ASSESSABLE and never stands in for the primary reading.

### Also reported

The step table (for each arm in {S1, A-3, S2}: eligible classes in A bins of width 0.1, with n, mean e and mean r per fold); θ̂(E) and θ̂(O); the group sizes; the image-only bootstrap interval of D (descriptive); the leave-one-class-out values. **GPU-hours:** 0.

---

## TH-4. Family TH and multiplicity

**Members.** T1 (a = S2), T2 (X = S2, the PLUG-IN reading) and T3 (the primary pair). Their one-sided bootstrap p-values (T1: Δψ_S2 ≤ 0; T2: the larger of the p for ΔM_S2,rare ≥ 0 and for ΔM_S2,freq − ΔM_S2,rare ≤ 0; T3: D ≤ 0) are Holm-adjusted within TH at α = 0.05 and reported beside the readings. A member that is NOT ASSESSABLE enters with p = 1 and is reported as NOT ASSESSABLE.

**Status.** TH is a registered secondary, theory-testing family on development data (KTVIC train, and KTVIC test 558 in its development role). It is not a test of the paper's hypotheses and confirms nothing. Its error rate is controlled within TH only. Reporting row R-h of ERRATUM_O31_7 E7-5 (b) lists it by R-h's own rule (every registered inferential statement), as "family TH (ERRATUM_O31_TH): controlled within TH; development sets; no claim of confirmation"; R-h's text is not changed.

**All outcomes reported.** Every TH reading is reported in the paper or its supplement whatever it is, including NOT ASSESSABLE and REFUTED, with its label. The secondary readings (T1 at S1, T2 at S1, T3 for S1 → S2, β̂, the step tables, the image-only interval) are descriptive and uncorrected, and are labelled so.

---

## TH-5. Never-write lines that apply, and five added rows

These rows of ERRATUM_O31_6 E6-3 and ERRATUM_O31_7 E7-5 bind every TH sentence: 5 (no "frontier"); 10, 11 and 31 (novelty only "among the works we read in full"); 13 (no "confirmed", "test set" or "held-out" for a development result); 14 (no "law", "predictable from the supervision recall", or "the student copies / inherits the supervision recall" for T-4, TR_R, A-1 or the O2 slope, and no TH sentence about those rows uses these words); 18 (A_c and ψ are never a retention, or a retention on KTVIC or on Vietnamese propositions); 24 (no "new method"); 30 (no caption text); 32 (no title, abstract or conclusion sentence licensed by a descriptive reading alone); 40 (its words "mechanism", "cause" and accounts of what is learned inside the network; row 48 extends them to TH).

**Added rows 44-48 (they bind as rows 1-43 bind):**

| # | Never write | Allowed instead |
|---|---|---|
| 44 | Any TH reading cited as support for H1-H5, T-1 to T-4 or any registered verdict; a TH member called "confirmed", "a test of the paper's hypotheses" or "registered evidence for the method" | "a registered development test of a transfer account (family TH, KTVIC, development role)" |
| 45 | "extinction", "extinguish", "the student cannot name", "is never named", "law", "threshold law", "predicts which names a student will lose", or "a step" as a finding, for any TH reading | if T3 is SUPPORTED: "the change in student recall across classes is convex in the survival ratio around θ̂, consistent with a step, and a linear dependence on the change in supervision recall with a common shift is rejected (family TH, KTVIC test 558 in its development role)", with "(fragile: one class carries the sign)" where TH-3 requires it; otherwise the reading label and the step table only |
| 46 | A_c called a retention, a verifier accuracy, a recall, a precision or a measure against human labels | "the per-class survival ratio from the stage-1 propositions to the training target (no gold label)" |
| 47 | β̂ called "the pull toward the base model" or an amount of under-fitting | "a mention-count ratio that equals a pull fraction only under a sampling decode (not the registered decode)" |
| 48 | For any TH reading: "mechanism", "cause", "explains", "the model learns", or the plug-in account called the account of the student | "an account consistent with the reading", naming the reading label |

---

## TH-6. Code owed (CPU only), and its deadline

**Deadline.** The code is committed by a later ruling (code read with self-tests and mutants), before any TH sub-command runs on any k0.json, store or decode of this study, and before the first score run that would use it. No TH code runs on any registered output before its own commit. The code may be written and self-tested on synthetic data before or after G3's t0; this text is committed first.

**Files.**
- `scripts/o31/src/o31/th.py`: pure functions (strata, pools, survival, stage_ratio, class_recall, eligible, folds, theta_hat, groups, d_stat, delta_m, boot, holm); no file paths and no I/O except through arguments.
- `scripts/o31/th.py`: the driver, three sub-commands run in this order, each writing once (O_EXCL, 0444) with a .sha256 sidecar:
  1. `t1 --k0 K0 --k0-sha S --records DIR --exclude F --table F=P ... --store-dir D --out OUT` writes `th_t1.json`; it reads only the k0.json fields named in TH-1 and applies the reproduction check of TH-0.
  2. `theta --k0 K0 --k0-sha S --records DIR --exclude F --table F=P ... --store-dir D --items TSV --refs REFS.json --refs-sha S --preds S1=P --out OUT` writes `th_theta.json`; it refuses any A-3 path.
  3. `read --theta th_theta.json --theta-sha S --theta-log LINE --a3-train-record R --a3-store F --preds S0=P S1=P S2=P A-3=P ... --out OUT` writes `th_t2.json`, `th_t3.json` and `th_family.json`.
- Outputs hold numbers, lexicon class names, ids and shas only, never caption or proposition text.

**Self-tests** in `scripts/o31/test_o31.py` (synthetic data only):
1. The reproduction check refuses a synthetic arm whose rebuild sha differs from its k0 sha, and passes an equal one.
2. A_c reads no reference field (mutating `reference_captions` leaves A_c unchanged).
3. The strata, including the straddle rule and the lexicon-order tie.
4. `theta_hat` returns the documented minimiser and tie; it uses no A-3 output.
5. `read` refuses without `th_theta.json`, with a wrong sha, or without the log line; `theta` refuses an A-3 input.
6. Folds by integer parity; a non-decimal id or a leading zero refuses.
7. On a synthetic step world, D > 0; on a synthetic linear world with a nonzero common shift and with Δe larger for crossers, D's interval covers 0 (the depth brief's Checks 9 and 10 serve as the step worlds).
8. The undefined-replicate rule and the 10 % rule.
9. Holm within TH, with NOT ASSESSABLE entering as p = 1.
10. The T2 reading order of TH-2.
11. The A-3 store check refuses when either sha differs.
12. No caption text in any output (the n-gram scan over the outputs of the synthetic run).

**Mutants (each must be killed):** θ̂ fitted on A-3 or on the read fold; groups computed from test recalls; gold used in A_c; the line fitted through the origin; b̂ or α̂ held fixed across replicates; classes not resampled; down-crossers included in D; the step table read on θ̂'s own fold; an undefined step-table direction counted as a failure; independent class draws per direction; an eligibility cut changed (10 per fold, 20 training gold, 20 pool); strata edges 0.50/0.80 changed; the T2 PULL rule ignoring sign(π); the T2 store mean including records without a detailed row; the pool taken before `person_uncap`; TH added to family T; a TH member written into k1.json or any registered record.

**Repository hygiene.** PROTECTED_071c8dc.sha256 still passes; SHA256SUMS gains the new files; the host self-test count is updated, with the new expected numbers in the commit message; the n-gram scan passes on the committed files.

---

## TH-7. Why this erratum cannot favour any registered hypothesis

- TH reads only files that the registered runs write anyway, and writes only its own files.
- It is outside every registered family, gate and stop rule, and rows 44-48 forbid using it as support for them.
- Its constants (edges 0.50 and 0.80; eligibility cuts 10 per fold, 20 and 20; the ok factor 0.5; the θ̂ grid; parity folds; minimum group sizes 6 and 10; seed 20261130; B; the 10 % rule; margins 0; the T1 floor 200) are fixed here without reference to any output.
- Its inputs from k0.json are identities, operating points and shas, which the registered code already reads.

## Unchanged (explicit)

H1-H5 with their thresholds, margins, statistics and families; T-1 to T-4, family T and family T3; T-a; K0-K6; the grid, P_floor, OP\*, OP_mid, OP_25, OP_75 and their tie rules; every registered row of ERRATUM_O31_1 to _8, _G2, _KE and _KG; every decode, training run, job, cap and the job order of ERRATUM_O31_8 E8-3; the custody rules of PREREG §3.5.
