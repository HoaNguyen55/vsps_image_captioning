# Registration A-GONOGO: Paper A, the go/no-go test of the main finding (C1 factorial attribution of the XM3600 label step, and the system-jackknife and leverage rule)

- **Registration ID:** `2026-12-03_a_gonogo` (folder `manuscript/prereg/2026-12-03_a_gonogo/`). Every output in `data/results/a_gonogo/` carries `registration: "2026-12-03_a_gonogo"` and the sha256 of this file.
- **Date:** text written 2026-12-02T18:23Z (`date -u`; 2026-12-03 in Vietnam time, which names the folder).
- **Source design.** C1+C2 design v3, frozen at `~/vsps_out/a_c12_design_v3_frozen/` (SHA256SUMS d11e62fb…, DESIGN.md baf1bd23…, UML.md 2e57a3a4…, OPEN_ITEMS.md 02167fb7…, RESPONSE.md a64ec27f…), after expert panel rounds 1–3 (`~/vsps_out/panel/a_c12_r1/` to `a_c12_r3/`). Round 3: R_audit (2cfee8d1…) 0 BLOCKING, 1 MAJOR (AU3-01), 6 MINOR; R_venue (131a6489…) 0 BLOCKING, 1 MAJOR (M3-01), 3 MINOR; the method reviewer's round-3 closure was not completed (OPEN_ITEMS G-4). This registration is the one closing pass asked by LOG OPS-1202fw (no new review round): it fixes AU3-01 and M3-01, and **cuts** v3 to the go/no-go scope: the C1 factorial attribution on the two XM3600 backbones, the system-jackknife and highest-leverage-removal rule for the verbosity slope, and the per-system attribution. Everything else in v3 moves to a later registration (Section 14). `FIXES.tsv` maps each round-3 finding, each cut and each edit of v3 text to its place here.
- **Authority.** PI-1203c (LOG l.3994: an honest value verdict per paper with a go/no-go test; no paper continues on effort alone); OPS-1202fw (LOG l.3995: this package); PI-1202m (LOG l.3971: the fixed reading of the factorial approved before computing; item 19, laptop label runs after both annotators finish, each its own named exception to PI-1111j citing PI-1202m, no rating server running); PI-1202l (UML and panel before any study, registration before runs, no test look, no new gold); OPS-1202dc (registered laptop scorings wait for the investigator's label CORRECTIONS file to be closed).
- **Commit order.** The registration commit (gate G0-REG) holds this file, `UML.md`, `SELFTEST_PLAN.md`, `OPEN_ITEMS.md`, `FIXES.tsv` and `SHA256SUMS`. No code exists before it. Code, self-test records and the opened-files record come at G1. The one laptop invocation comes after G1 and the CON conditions (Section 8), under its own licence line.
- **Fixed before any value, by section:**

  | What | Where |
  |---|---|
  | The question and the paper-level GO / CONDITIONAL / NO-GO rule with the sentences each prints | Sections 1, 7.8 |
  | Cells, players, attribution, statistics | Sections 4.1, 4.3, 4.4, 4.7 |
  | What is already known and what the verdict turns on | Section 5 |
  | The reading of every attribution term (unchanged from v3) | Sections 7.0, 7.1 |
  | The leverage and system-jackknife reading | Section 7.2 |
  | Placement and the length ledger (M3-01) | Section 7.6 |
  | Hosts, custody, the one invocation, caps, the audit hook (AU3-01) | Sections 8, 10.6, 11 |
  | Inputs by path and pin | Section 10.5 |
  | Outputs and keys | Section 15 |
- **Tier.** Every number this registration produces is POST HOC on previously analysed data (XM3600-600, two backbones). **No registered verdict changes.** No outcome enters Paper A's Table 1, the S4.0 ledger or the failure count. No test set is read. No new gold label is made or read.
- **Status: registration text with the G0-REG ruling CC-608 written in (Section 18); nothing has run.** Repo HEAD at writing: bbf49ee (branch paper-v10). The builder re-resolves every pin against the HEAD of the G0-REG day (AU3-07 (c)).

---

## 0. Authority, inputs read, slips

**Read for this package (text, code and registration files only).** The v3 frozen design (DESIGN.md, UML.md, OPEN_ITEMS.md, RESPONSE.md method rows) and the round-3 reports (BRIEF_COMMON, R_audit, R_venue) and `sim/length_budget.py`; the A-FAM registration text (`manuscript/prereg/2026-12-02_a_fam/`: headings, header, Sections 13.6, SELFTEST_PLAN, OPEN_ITEMS, UML head); `scripts/n_f1/bracket.py` l.28–110 and l.144–222; `scripts/g2b/score_g2b.py` by grep (file reads, `PREREG`, `load_runs`, `check_pins`) and l.55–62; `scripts/a_family/score_family.py` l.1–52 by grep; the frozen paper text `~/vsps_out/a_ledger/src/` (abstract, highlights, sec1 l.9 and l.26–31, sec7 l.102–104, Supplementary S7 "System jackknife and Table S7.8"); decisions LOG lines PI-1203c, OPS-1202fw, PI-1202m and five lines found by the word CORRECTIONS (cut to 500 characters); `git ls-files -s`, `git log -1` and `git hash-object` on the paths of Section 10.5 (metadata only); names-only listings of `.session_backup/2026-10-20/g2b_score/outputs/` and `data/results/xm3600/` (a count).

**Not opened.** No label, key, assignment, practice, result or test file; no caption or reference text; no file in `~/vsps_labels/`; no anchor key file. Paper values quoted below are copied from the frozen paper text, which prints them.

**Slips of this package.** (1) The Read tool, which is not a shell command, read the design, panel, A-FAM and paper-text files without `timeout 300`. (2) Shell commands outside `timeout 300`: one `ls` of `~/vsps_out/a_gonogo` (absent then), one `ls -la` of the v3 `sim/` folder, one `grep -n '^#'` and one `wc -l` of the v3 files, one `ls` of the paper-text folder, two `date -u`, one `ls` of `~/vsps_out/panel/` folders, one `ls` of `~/vsps_out` and one of `~/.local/lib` (names), the `cd` prefixes of most commands and one `for` loop whose `git log` calls each ran under `timeout 60` while the loop itself did not; `mkdir` of the output folders. (3) One command tried to print the first five lines of the committed A-FAM record `data/results/a_family/selftest/COMMAND.txt` (home paths masked); it printed nothing. (4) `python3 -I -c 'import numpy'` was run once to check the interpreter (it fails: numpy is only in the user site; Section 10.6). No network, no ssh, no sudo; writes only under `~/vsps_out/a_gonogo/`.

---

## 1. Question and the go/no-go rule in one paragraph

Paper A's main finding is its central registered prediction: object F1's verbosity slope (F1 on ln M across systems) is **ordered from one reference to all references to verified labels** on XM3600-600, PASS with two Qwen backbones (paper Section 1, "The registered ordering prediction and the scope of its support"). The reference steps are expected even under random missingness because the golds are nested (paper Section 4.2); **the label step is the informative one, and it changes the gold and the precision rule at once** (paper Sections 3.1, 6.2). The go/no-go test asks two things, post hoc:

- **(a) What carries the label step?** The five-player precedence-constrained Shapley attribution of v3 (vocabulary V, precision gold P_g, handling of unverifiable mentions P_h, recall gold R_g, recall pooling Ω), read by v3's approved rule (Sections 7.0–7.1, unchanged). **Gold content** = the two gold players P_g and R_g; **precision rule** = P_h; **pooling** = Ω; **vocabulary** = V.
- **(b) Does the ordering, and the label step, survive the system jackknife and the removal of the highest-leverage system?** (Section 7.2.)

Per backbone the state is STANDS (gold content carries the label step, and (b) passes), FALLS ((b) fails, or the step is carried by the rule, the vocabulary or the pooling and not by gold content, or gold content acts against it), OPEN (not identified) or NR (anchors not reproduced). **GO** = STANDS on both backbones; **CONDITIONAL** = STANDS on exactly one, or OPEN without any FALLS; **NO-GO** = STANDS on neither and FALLS on at least one; **NO VERDICT** = both NR, or the run did not complete. The exact rule and every sentence it prints are in Section 7.8.

---

## 2. What is new and what is assembly

- **New here:** the paper-level go/no-go rule (Section 7.8) and the leverage and jackknife rule for the ordering and the label step (Section 7.2), both fixed before any value; the second backbone's all-references leave-one-out fits, which Supplementary Table S7.8 marks "not computed"; the attribution of the label step itself (v3's C1), with its per-system form.
- **Assembly (cited, not claimed):** order-averaged (Shapley) decomposition of a statistic's change (Shorrocks 2013, **to verify**) with one precedence constraint (Faigle and Kern 1992, **to verify**); leave-one-out refits and the image bootstrap; Holm. An item marked **to verify** is not cited in the paper until verified at source; until then the paper names the rule and its derivation without an author.
- **Wording rule.** The paper says "measure" and "test", never "signature" or "mechanism", for this analysis.

---

## 3. Notation (each symbol has one meaning; rows copied from v3 Section 2, C2, LVIS and mechanism rows removed)

| Symbol | Meaning |
|---|---|
| i = 1, …, n | images of an evaluation set |
| s = 1, …, S | systems of a family; a pair is (s, s′), s < s′ |
| k = 1, …, K_i | references of image i |
| d = 1, …, N_d | registered random-k reference draws (one reference per image and draw) |
| M_s = (1/n) Σ_i M_is; x_s = ln M_s | the slope's regressor; the same in every cell (all matched mentions, as registered) |
| h_s = 1/S + (x_s − x̄)²/Σ_t(x_t − x̄)²; s* = argmax_s h_s | leverage of system s; the highest-leverage system (label-free, frozen at S1) |
| w_s = (x_s − x̄)/Σ_t(x_t − x̄)² | OLS weight: β = Σ_s w_s F_s |
| L, L° ⊆ L | the matcher's lexicon; the subset mapped to the federated gold's classes |
| O_is; O°_is = O_is ∩ L° | matched classes of the caption; its mapped part |
| O^{(v)}_is | O_is if v = L, O°_is if v = L° |
| R_i; R^{(v)}_i | reference gold of image i; R_i if v = L, R_i ∩ L° if v = L° |
| σ(i, u) ∈ {+, −, ?} | status of u ∈ L° under the federated gold: verified present, verified absent, unknown |
| G⁺_i = {u ∈ L° : σ = +} | federated present set |
| O^ver_is = {u ∈ O°_is : σ ≠ ?}; O⁺_is = {u : σ = +}; O^unk_is = O°_is \ O^ver_is | verifiable, verified-present, unknown mentions |
| v, p, r, ω | cell coordinates (Section 4.1) |
| β(c) | OLS slope across systems of 100·F_s(c) on x_s |
| Δ = β(c¹) − β(c⁰) | the total label step of a backbone |
| φ_j; φ_j(s) | attribution of player j to Δ; to system s's own change F_s(c¹) − F_s(c⁰) |
| β_{−s}(c), Δ_{−s} | the same quantities refitted without system s (Section 4.4) |
| B | image-bootstrap draws (each backbone's registered draw matrix) |

The federated gold here is Open Images V7 (OIV7) on XM3600, `data/xm3600/oiv7_labels.json`, read by the registered status rule.

---

## 4. Method

### 4.1 Cells (v3 Section 4.1; edits listed in FIXES.tsv: the COCO-5000 bullet, the LVIS cell types and anchor A6 removed, anchor A7 added, the S3a gate re-ordered)

The scoring code has three mention layers: all matched mentions O_is (they define M_s and x_s in every cell), mapped mentions O°_is, verifiable mentions O^ver_is.

**Coordinates.** v ∈ {L, L°} (vocabulary, acting on precision and recall together); p ∈ {ref, fed-err, fed-drop}; r ∈ {ref, fed}; ω ∈ {img, mic}.

| Coordinate | Precision P (micro-pooled over images in every cell, as registered) | Recall |
|---|---|---|
| p = ref | Σ_i \|O^{(v)}_is ∩ R_i\| / Σ_i \|O^{(v)}_is\| | — |
| p = fed-err | Σ_i \|O⁺_is\| / Σ_i \|O^{(v)}_is\| (v = L: unmapped mentions count as errors; v = L°: the printed lower bracket, `bracket.py` mode `lower`) | — |
| p = fed-drop | Σ_i \|O⁺_is\| / Σ_i \|O^ver_is\| (registered verified precision; the same for both v) | — |
| r = ref | — | per image i: \|O^{(v)}_is ∩ R^{(v)}_i\| / \|R^{(v)}_i\| |
| r = fed | — | per image i: \|O⁺_is\| / \|G⁺_i\| (the same for both v, because G⁺_i ⊆ L°) |
| ω = img / mic | — | mean of the per-image ratios over images with a non-empty gold / Σ TP_i ÷ Σ \|gold_i\| |

F_s(c) = 2PR/(P + R). The grid has 2 × 3 × 2 × 2 = **24 cells per backbone**. Coincidences by construction are printed as checks: (L, fed-drop, ·, ·) = (L°, fed-drop, ·, ·); recall at r = fed is the same for both v.

**Start and end.** c⁰ = (L, ref, ref, img) = the registered all-references cell; c¹ = (L°, fed-drop, fed, mic) = the registered label cell (equal to (L, fed-drop, fed, mic)). The lower bracket is (L°, fed-err, fed, mic).

**Registered path per backbone (M-07, AU-05).** Each backbone's cells are computed through its own registered scorer, by wrapping the pinned functions without editing them (as `bracket.py` does with column substitution):
- **First backbone (Qwen2.5-VL-7B; `bracket.s75_context`).** Matcher `objects_in(raw_tone=False)`; counts `image_counts(…, _ancestors)`; `prf_draws_extended` and `oi_draws_extended`; index-resampling draws `idx_boot` from `SEED_MAIN`, with `B_MSTAR` rows used for slopes; `NSUB_RANDK` single-reference draws; all from the untracked `evaluate_xm3600_predictions_v3.py`, pinned (Section 10.5).
- **Second backbone (Qwen3-VL-8B; `bracket.g2b_context`).** `score_g2b` `Dataset`, `rows`, `oiv7_rows`, `scores`, `stat_slope` with the registered weight matrix W (`bootstrap_seed`, `n_boot` of the G2-B registration) on the registered clean subset (`is_clean`).
- Every C1 cell of a backbone uses that backbone's registered draw matrix, so the registered cells keep their registered intervals and every player and statistic of the backbone is paired across cells (m-06). Constants are read from the pinned modules at run time, never copied.
- If a new cell type cannot be expressed through the pinned functions without editing them, that cell is "not computed on this backbone" and every attribution that needs it is not run on that backbone (Section 7.1, text T-NR).

**Pooling checked in the code (read 2026-12-02).** On the first backbone, the label cell's recall is pooled (`oi_draws_extended`: `posr = t[:, 6]/t[:, 5]`) and the reference cells' recall is per image (`prf_draws_extended`: `rec_col`); on the second backbone `score_g2b.scores` pools OIV7 recall (`pm/pos`) and averages reference recall per image (`rec * has`). So c⁰ is per image and c¹ micro on both backbones, as v1 stated. The v3 module also computes `f1_pos_macro` (fed-drop, fed, img); if a stored key for it is found by the builder at G0-REG (from the manifest or registration text), it becomes anchor A7.

(Edit: v3's conditional anchor "A7" for `f1_pos_macro` is renamed **A8** here, because A7 is the leave-one-out anchor below; FIXES.tsv row E-04.)

**Self-tests of new cells.** Every new cell type ((L°, ref), (L, fed-err) and the common-support cells) gets a hand-computed synthetic world in the PC self-test whose value the code must reproduce exactly (SELFTEST_PLAN T1).

**Anchors (STOP rule inside the invocation; AU-06, AU-20, m-05).** Before any non-anchor cell exists, the code computes only these points and compares them with stored keys:

| Anchor | Cell | Stored key | Tolerance |
|---|---|---|---|
| A1 | first backbone c¹ | `data/results/n_f1/bracket_result.json` :: `sets.s75.slopes.registered.point` | 0.005 |
| A2 | first backbone lower bracket | `… :: sets.s75.slopes.lower.point` | 0.005 |
| A3 | first backbone c⁰ (−2.43) | `.session_backup/2026-10-14/r12_verify/xm3600_full_verdict.json` :: `matcher_v2_tone_normalised.n1_f1_vs_logM_slopes.refs_all.slope_F1_per_logM` | 0.005 |
| A4 | second backbone c¹, lower | `bracket_result.json` :: `sets.xm600.slopes.{registered, lower}.point` | 0.005 |
| A5 | second backbone c⁰ (−6.39) | `data/results/g2b/g2b_score.json` :: `datasets.xm600.descriptive.golds.refs_all.slope_F1_per_lnM` | 0.005 |
| A7 (new) | full-family slopes and leave-one-out slopes of the registered gold cells | `data/results/a1_robustness/a1_system_robustness.json` :: `families.XM3600.{1 ref, 5 refs, label gold}.{slope_full, loo}` (first backbone: one reference, all references, label) and `families.G2-B xm600.{1 ref, label gold}.{slope_full, loo_min, loo_max}` (second backbone; its all-references leave-one-out values do not exist) | 0.01 (the file's own reproduction tolerance for XM3600 rows, paper S7.8 source note) |

The exact key paths of A7 are confirmed by the builder at G0-REG from the committed source notes of the paper text and of `scripts/paperA/a1_system_robustness.py` (blob ef020729), by names only; if a named key does not exist, that part of A7 is dropped and the drop is printed, and no other key replaces it. A failed anchor on a backbone makes that backbone **NR** (text T-NR); a failed anchor on one backbone never stops the other.

**Provenance of the first-backbone scorer and A3 (AU2-06).** By `stat` metadata (R_audit r2): `xm3600_full_verdict.json` (0b2b3aa5) was modified 2026-10-15 08:28:47, the pinned scorer `evaluate_xm3600_predictions_v3.py` (24356632) at 09:06:50 and `xm3600_full_verdict_v2.json` (c88d503f) at 09:07:05; the scorer's earliest committed pin is `bracket.py` at c8bd21c (2026-10-21), after its results. So the pinned bytes may be those that wrote verdict_v2, not the verdict file that A3 and the paper cite. **Before G0-REG** a judge reads only the provenance fields (script name or sha, if recorded) of the two verdict files and records in PREREG which script wrote 0b2b3aa5 (OPEN_ITEMS O22). **Registered whatever that read finds:** A3 is compared with the 0b2b3aa5 key only; if A3 fails, the first backbone is T-NR with the provenance fact printed; no other file, key or scorer replaces the anchor after any value is seen (in particular, a match with verdict_v2 does not rescue it).

**Form of the provenance read (AU3-07 (a)).** One command, `timeout 300 python3 -I -B -` with a here-document that loads each of the two verdict files with `json`, walks every key path, and prints only the key paths whose last component matches the regular expression `script|code|sha|source|provenance` (case-insensitive) with their values truncated to 100 characters, or the line `not recorded` if none matches; nothing else is printed. The judge records the printed lines in this file at G0-REG (OPEN_ITEMS G-6).

**What reproduces what (M-07).** `bracket.py gate` reproduces only the label-cell slopes (registered mode). No pinned instrument read here reproduces A3; A3 is reproduced by the new wrapper of the v3 functions, and if it fails, the first backbone is **not reproducible**: its cells are not computed, its attribution is not run, and text T-NR of Section 7.1 is printed. A failed anchor on one backbone never stops the other backbone. Anchor cells are always printed with their registered intervals; no new interval is computed for them.

**Common support (M-04).** Per-image recall averages over images whose gold is non-empty, and that set changes with v and r. Every cell prints its support size n⁺. A sensitivity repeats every per-image cell on the common support (images whose gold is non-empty under (L, ref), (L°, ref) and fed). If a reading of Section 7.1 differs on common support, the text names the support change (text T-SUP).

### 4.2 Derivations

Moved (Section 14): the mixture identity (B1)–(B2), the shared-profile form and the micro-F1 sign condition belong to the mechanism and LVIS parts. Only the F1 consequence of P_h is kept, as accounting, to read cells: recall does not depend on fed-err versus fed-drop, and P^{fed-drop} = P^{fed-err, L°}/Q with Q_s = Σ_i |O^ver_is| / Σ_i |O°_is|, so F^{fed-drop} / F^{fed-err, L°} = (P^{fed-err, L°} + R)/(P^{fed-err, L°} + QR), which grows as Q falls. It is not tested.

### 4.3 Attribution: precedence-constrained Shapley over five players (M-02; v3 Section 4.3 verbatim)

**Players (J = 5).** V (v: L → L°), P_g (p: ref → fed-err), P_h (p: fed-err → fed-drop), R_g (r: ref → fed), Ω (ω: img → mic). **One precedence:** P_g ≺ P_h (unverifiable mentions exist only under the federated gold). Every other order is admissible: in particular the precision gold may switch before or after the vocabulary, and the recall gold before or after the vocabulary (M-02's two counter-examples show that v1's fixed in-union orders were conventions, not constraints; v1's "forced by nesting" sentence asked for by V-15 is therefore not adopted, and the one real constraint is stated instead).

**Value.** For each of the 5!/2 = **60** admissible orders, the path from c⁰ to c¹ switches one player at a time; a player's marginal is β after its switch minus β before. φ_j = mean of its marginal over the 60 orders: the precedence-constrained Shapley value (Faigle and Kern 1992, **to verify**). Properties (derivation): (a) efficiency, Σ_j φ_j = Δ, because every path telescopes; (b) every visited cell is in the 24-cell grid; (c) linearity: φ_j is a fixed linear combination of the 24 cell slopes, so its intervals come from the same draws as the cells; (d) per system: because x_s is the same in every cell, β(c) = Σ_s w_s F_s(c), so φ_j = Σ_s w_s φ_j(s), where φ_j(s) is the same attribution applied to F_s (M-05); w_s and every φ_j(s) are printed.

**Structural zeros.** V's marginal is 0 by construction in the 15 of 60 orders in which V comes after both P_h and R_g (fed-drop precision and fed recall do not depend on v). In the 20 orders in which P_h comes before V, P_h's step (fed-err over L → fed-drop) also drops the unmapped mentions that fed-err over L counted as errors. **Printed split (N-12):** P_h's mean marginal over the 40 orders with V before P_h (φ_Ph^{V first}) and over the 20 with P_h before V (φ_Ph^{Ph first}); their difference u_V = φ_Ph^{Ph first} − φ_Ph^{V first} is the V × P_h interaction, the part of the drop that comes from unmapped mentions, with its interval from the same draws. If |u_V| ≥ 1.0 F1 point per unit of ln M, the abstract and Section 6.2 sentences name it (Section 7.6, clause "<u> of it from unmapped mentions"). The P_h words in the paper are "scoring only the mentions the Open Images labels can judge", defined once in Section 3.1 (venue N-07), not v2's "(unmapped mentions included)".

**Order dependence.** Printed: each player's marginal over the 60 orders (min, max, and the number of structural zeros) and the pairwise interaction contrasts at the start and end levels of the other players. A player is "order-dependent" if, over the orders where its marginal is not zero by construction, marginals of both signs occur with at least one of each sign of size ≥ 1.0 point; the text then reports its cells, not a share. (A range rule would always fire for V because of its structural zeros.)

**Mapping to R1 (WORKPACKAGES; OPEN_ITEMS O8).** R1's "scoring effect" (precision rule: reference-gold precision → verified precision) = φ_{P_g} + φ_{P_h}; R1's "recall-gold effect" = φ_{R_g}; pooling = φ_Ω; φ_V is a fourth term that R1 did not foresee. The terms read by Section 7.1 are these four groups, and inside the scoring group the two players.

**Previously known parts (disclosed; AU-10, V-11).** In the 24 orders (of 60) in which P_h comes last, its marginal is registered minus lower bracket: first backbone 19.32 − 5.83 = 13.49, second 13.71 − 1.97 = 11.74 (DERIVED), against Δ = 19.32 − (−2.43) = 21.75 and 13.71 − (−6.39) = 20.10 (DERIVED). So 40% of the P_h average is known before this analysis. Also known: without the first backbone's zero-shot detailed run the step is 23.21 − 18.07 = 5.14 points (DERIVED by R_venue from Table S7.8; re-derived by the G0-REG judge). A prediction that "unknown handling carries the most" is not registered; it is foreseen.

**Which players are gold content (go/no-go layer, new; OPEN_ITEMS O8′).** For the verdict of Section 7.8, P_g and R_g are the **gold-content players** (each switches which classes count as present, with the counting rule held fixed); P_h is the **precision-rule player** (it changes how mentions the gold cannot verify are counted, with the gold held fixed); V and Ω are neither. The groups, the Holm family and every reading of Sections 7.0–7.1 are unchanged; the go/no-go layer only reads their outcomes.

### 4.4 Systems as a designed set, leverage and the system jackknife (M-05, V-01; v3 Section 4.4 with the within-cluster slopes moved)

The six systems are a 3 × 2 design per backbone (adapters or temperatures × short/detailed prompt); they are not a random sample, and the slope is in effect a short-versus-detailed contrast weighted by leverage.
- **Leverage.** h_s and s* are computed in S1 from x_s alone (label-free) and frozen in `RANKS.json` before any cell exists. **Tie rule (N-05):** s* is the system with the largest h_s compared at full float precision; an exact tie goes to the larger x_s, then to the first system id in the order of Section 10.1; the rule and the h_s values are written into `RANKS.json`. On the first backbone s* is expected to be the zero-shot detailed run (M = 4.29, the largest), which is the system on which the reference-gold signs rest (Section 6.5 of the paper).
- **Leave-s*-out attribution.** The whole attribution is repeated with s* removed: its own start and end slopes, its own Δ_{−s*}, its own φ_j^{(−s*)}. Printed beside the S-system row in the main-text C1 table (V-01(a)).
- **All leave-one-out values.** The S leave-one-out values of Δ and of each φ_j are printed as a sensitivity, never as a t-interval (the jackknife's exchangeability premise fails here).
- **Second backbone.** Its all-references leave-one-out values, "not computed" in S7.8, are computed in S3b.

**Edits for this registration (FIXES.tsv E-05, E-06).** (i) `RANKS.json` holds no rank here (no mention is ranked in this registration); it holds M_s, x_s, h_s, w_s and s* per backbone and keeps v3's name so that v3's rules apply unchanged. M_s is computed in S1 from the matcher on the captions alone (M_is = number of distinct matched classes) and S3 asserts that it equals the registered M of each context to 1e-9; a mismatch stops that backbone (NR). (ii) "Frozen before any cell exists" is an **ordering inside the one invocation**, not a blind and not a separate commit: `RANKS.json` is written once, with its sha256 printed, before the code opens any reference or status file; the M_s values are already printed in the paper (first backbone 1.08–4.29), so s* is known in advance on the first backbone. (iii) **System jackknife of the registered gold cells (new; Section 7.2):** for every s, the three registered gold cells of the backbone (one reference, all references = c⁰, label = c¹) are refitted without s, at the point and in every registered draw row; the system-jackknife t-interval (standard error from the S leave-one-out slopes, t with S − 1 degrees of freedom) is printed beside, for continuity with Table S7.8, and is never read. (iv) The within-prompt-cluster slopes move to the later registration (Section 14).

### 4.5, 4.6 Moved

v3 Section 4.5 (LVIS on COCO-5000) and the hypotheses of v3 Section 4.6 (H-C1a, H-C1b, H-C1c, D-C1-E) move to the later registration (Section 14). **Kept from 4.6:** D-C1-0, the mean per image of |R_i ∩ L°| and |G⁺_i| and their ratio, computed in S3b on each backbone, because T-C1-RG's "completeness" condition reads it.

### 4.7 Statistics

- Draws: each backbone's registered draw matrix (Section 4.1), shared by every cell, player, leave-one-out refit and statistic of that backbone.
- Random-k reference draws as registered per set; scores averaged over draws.
- 95% percentile intervals; the system leave-one-out values printed beside, never as an interval.
- Leave-one-out refits inside each draw row use the same row (the same resampled images) with system s removed, so Δ_{−s*} has an interval from the same draws.

---

## 5. What is already known, and what the verdict turns on (not foregone)

| Quantity | Known value (printed source) | Which branch it excludes or makes likely |
|---|---|---|
| Δ, first backbone | 21.75 = 19.32 − (−2.43) (DERIVED; Table 4) | — |
| Δ, second backbone | 20.10 = 13.71 − (−6.39) (DERIVED; Table 4, G2B-NS) | — |
| P_h's marginal in the 24 orders where it comes last | 13.49 and 11.74 (DERIVED; Section 4.3) | makes "P_h carries" likely on both backbones; it does not decide whether a gold player carries |
| c⁰ → lower bracket (the sum of V, P_g, R_g and Ω marginals in those 24 orders) | 5.83 − (−2.43) = 8.26 and 1.97 − (−6.39) = 8.36 (DERIVED) | about 8 points arrive before the rule in those orders, so a gold player may carry; how they split among V, P_g, R_g and Ω is unknown |
| Second-backbone lower bracket | +1.97 [−0.44, +4.01] (Table S7.2) | — |
| First backbone, ordering in the six leave-one-out fits | 6 of 6 (Table S7.8; `loo_triples.json`) | J1 passes on the first backbone (known) |
| First backbone, Δ without the zero-shot detailed run | 23.21 − 18.07 = 5.14 (DERIVED from Table S7.8) | T-LEV1 fires and T-LEV0 cannot on the first backbone if s* is that run; Δ_{−s*} ≥ 1.0 holds at the point; **its interval is unknown** |
| Leave-one-out ranges | first backbone: one reference −11.16 to +10.52, all references −4.56 to +18.07, label +19.12 to +23.21; second backbone: one reference −12.52 to −11.86, label +13.55 to +13.86; all references **not computed** (Table S7.8) | J1 on the second backbone is likely (the label and one-reference ranges are far apart) but **not known** |

**What the verdict turns on (all not computed anywhere):** φ_Pg and φ_Rg on each backbone, with their intervals and Holm-adjusted p; their leave-s*-out values φ^{(−s*)}, which must keep ≥ 1.0 point (condition (d) of Section 7.0) — on the first backbone that is ≥ 1.0 out of a step of 5.14 points without s*; the interval of Δ_{−s*} on both backbones; the second backbone's all-references leave-one-out fits. GO, CONDITIONAL and NO-GO are all reachable. The most fragile leg is the first backbone's leverage condition for the gold players.

---

## 6. Tiers and prior looks (disclosure)

| Data | Already seen | Tier of every new number |
|---|---|---|
| XM3600-600, 6 + 6 caption sets | Five registered predictions (two FAIL); bracket (Tables S7.2, S7.3, including Q_s and \|G⁺\|); system jackknife (S7.8, from which the 5-system step 5.14 derives); SCAR-null intersection slopes; D3(b) prefix arm; D4(a); the human completion (single annotator; completed slopes +17.37, +11.41); G2-B secondary verdicts | POST HOC |

This registration reads none of the completion, re-labelling or second-annotator labels.

---

## 7. Fixed readings and the text the paper prints (written before any value)

Placeholders in angle brackets are filled from the output keys of Section 15 only. Text ids (T-…) are referenced by the writer and the result-read judge.

### 7.0 The reading rule for attribution terms (M-03, M-05, V-01, V-04; v3 verbatim)

For a backbone with total step Δ, a term j (player or group) **carries** the step if all hold:
- (a) its 95% image-bootstrap interval excludes 0;
- (b) sign(φ_j) = sign(Δ);
- (c) |φ_j| ≥ 1.0 F1 point per unit of ln M (SESOI, WORKPACKAGES l.187; **unit, N-06:** every φ_j is in the slope unit of the registered slopes, F1 points per unit of ln M; on the first backbone the observed span of x is ln 4.29 − ln 1.08 = 1.38 (DERIVED from the printed M_s range), so a term of 1.0 moves F1 by about 1.4 points across the systems; this conversion is printed once in S7);
- (d) **leverage:** in the leave-s*-out attribution (Section 4.4), φ_j^{(−s*)} has the same sign as φ_j and |φ_j^{(−s*)}| ≥ 1.0 point. If sign(Δ_{−s*}) ≠ sign(Δ), no term carries the step on that backbone (text T-LEV0).
- **Multiplicity (N-07).** For the four group totals of a backbone (scoring, recall gold, vocabulary, pooling), condition (a) uses Holm-adjusted image-bootstrap p-values at 0.05 (two-sided percentile p = 2 min(share of draws ≤ 0, share ≥ 0)); the players inside the scoring group are named only if their group carries, and each player's own (a) is then read on its unadjusted interval (descriptive within the group).
- **Monte Carlo flag (N-13).** For each decision of (a), the number of draws on the far side of 0 is printed; on the first backbone (B_MSTAR = 500 slope rows, about 12 draws per 2.5% tail), a count within ± 5 of the cut (the 2.5% or the Holm-adjusted cut) marks the decision "within Monte Carlo error", read as "not distinguishable" for (a).

A term **acts against the step** if (a), (c) and (d) hold with the opposite sign: its φ_j and φ_j^{(−s*)} both have the sign opposite to Δ and size ≥ 1.0 (N-05). A term with (a) but not (c) is "below the smallest effect of interest" and appears in S7 and the deposit only. Only carrying terms and terms acting against may enter the title, abstract, highlights, RQ1b or contribution 1. Every term's φ, interval, φ^{(−s*)} and LOO values are in the deposit files of Section 15; S7 prints the summary table of Section 7.6.

### 7.1 C1: the label step (v3 verbatim)

Groups: scoring = {P_g, P_h}; recall gold = {R_g}; vocabulary = {V}; pooling = {Ω}. A group carries if its total carries; the players named inside it are those that carry.

| Branch (per backbone) | Text (Section 6.2; abstract and highlight per Section 7.6) |
|---|---|
| T-C1-RG: only the recall gold carries | "On XM3600 the change at the label step is carried by the recall gold's content (<φ_Rg> [<ci>])." The word "completeness" is used only if, in addition, R_g carries on both backbones **and** D-C1-0's within-vocabulary ratio mean\|G⁺_i\| ÷ mean\|R_i ∩ L°\| ≥ 2 (the paper's 2× convention, A-02); otherwise the sentence adds "a different gold, not a more complete one (<ratio> times the references within the mapped vocabulary)". |
| T-C1-SC: only the scoring group carries | "On XM3600 the change at the label step is carried by the scoring rule, not by the recall gold: <named players: 'the precision gold' (P_g) / 'scoring only the mentions the Open Images labels can judge' (P_h)> (<φ> [<ci>])." Title, abstract, highlight 1 and RQ1b say "gold and scoring rule", not completeness. If \|u_V\| ≥ 1.0 (Section 4.3), the P_h clause adds "(<u> of it from mentions outside the mapped classes)". |
| T-C1-BOTH: scoring and recall gold carry | "Both the scoring rule (<φ> points; of which <φ_Ph> from scoring only the mentions the Open Images labels can judge) and the recall gold's content (<φ> points) carry the change at the label step." |
| T-C1-V: the vocabulary carries (added in any branch) | "Restricting scoring to classes with an Open Images mapping carries <φ_V> [<ci>] of the step." |
| T-C1-Ω: pooling carries (added in any branch) | "…and the recall pooling (per image versus pooled) carries <φ_Ω>." |
| T-C1-AG: a term acts against (added) | "<term> acts against the step (<φ> [<ci>])." |
| T-C1-VO: only V carries, or only Ω, or only V and Ω (N-08 (1)) | "On XM3600 neither the scoring rule nor the recall gold carries the change at the label step; <restricting scoring to classes with an Open Images mapping / the recall pooling (per image versus pooled)> carries <φ> [<ci>]." |
| T-C1-NONE: neither the scoring group nor R_g carries, and neither V nor Ω carries (N-08 (1)) | "No single factor carries the change at the label step on this backbone (all terms in Supplementary S7)." |
| T-LEV0 | "Without its highest-leverage system (<name>) the label step changes sign (<Δ_{−s*}>); no factor is credited." |
| T-LEV1 (fires if \|Δ_{−s*}\| < 0.5 \|Δ\|; known to fire on the first backbone, 21.75 → 5.14) | Printed with the leverage sentence below (one sentence for both backbones): "…; without the most verbose system the label step shrinks from <Δ> to <Δ_{−s*}> points (<backbones>), so its attribution mainly describes that system's contrast with the others." <backbones> = "first backbone", or "first backbone; second: <Δ> to <Δ_{−s*}>" (≤ 7 words). |
| T-C1-BB: backbones give different branches | Section 6.2 states both backbones in one sentence (v3 compact form): "On the first backbone <carrying terms> carry the label step (<φ> [<ci>]); on the second, <carrying terms> (<φ> [<ci>])." Each backbone's full branch sentence goes to Supplementary S7. The title is not affected (Section 7.6); the abstract and highlight 1 use the outcome-free wording "gold and scoring rule" and RQ1b's answer reads "<branch first backbone>; <branch second backbone>". |
| T-SUP | "On images whose gold is non-empty at every level, the reading is <branch>; the difference comes from which images are averaged." |
| T-NR | "The first backbone's all-references cell could not be reproduced through its registered scorer (anchor <id>: <value> vs <key value>); its attribution was not run." (likewise per anchor and backbone) |
| T-OD | "<player>'s share depends on the order of the switches (range <min> to <max>); its cells are reported instead (S7)." |

**Contribution 1, the sec1 "confirmatory claim" sentence ("… ordered by gold completeness") and the two S10 paragraphs (A-01 acceptance check):** OLD/NEW per branch is written by the writer from the table above; in every branch except T-C1-RG-with-completeness, "ordered by gold completeness" is replaced by "ordered from one reference to all references to verified labels" (the abstract's own wording), so the A-01 grep returns 0 hits.

**Printed whatever happens (Section 6.2; v3 compact form, the φ values and intervals are in Table C1):** "The label step changes five things at once: the scoring vocabulary, the precision gold, the handling of mentions Open Images cannot verify, the recall gold and the recall pooling. An order-averaged attribution over 24 cells gives Table C1. <branch sentence> The unknown-handling step taken last (<62.0>% and <58.4>% of the step) was known before this analysis." (The scoring vocabulary is defined once in Section 3.1, venue N-07.)

**Leverage, defined once (Section 6.2; venue N-08):** "A system has high leverage when its caption length is far from the others', so that it alone sets much of the slope (Table C1, column 'without the highest-leverage system')", followed by T-LEV1's clause when it fires. Table C1's caption names that column.

**Note on the T-NR text.** Its first words name the first backbone and the all-references cell; for another backbone or anchor the writer substitutes the backbone and the cell name of the failed anchor, as v3's "(likewise per anchor and backbone)" says; the rest of the sentence is fixed.

### 7.2 The leverage and system-jackknife reading (new; per backbone b)

Computed in S3b from the backbone's registered draws (Sections 4.4, 4.7):
- **J1 (ordering in every leave-one-out fit).** For every system s of the backbone, at point values: β_{−s}(one reference) < β_{−s}(c⁰, all references) < β_{−s}(c¹, label). J1 passes if all S fits are ordered. Printed: the number of ordered fits of S and the systems whose removal breaks the ordering.
- **J2 (label step without the highest-leverage system).** Δ_{−s*} = β_{−s*}(c¹) − β_{−s*}(c⁰) at the point, and its 95% percentile interval from the backbone's registered draw rows with s* removed. J2 passes if the interval lies above 0, Δ_{−s*} ≥ 1.0 F1 point per unit of ln M (the SESOI of Section 7.0 (c)), and the number of draws at or below 0 is not within ± 5 of the 2.5% cut (the Monte Carlo flag of Section 7.0; within it, J2 fails as "not distinguishable").
- **L_b = PASS** if J1 and J2 pass; otherwise **FAIL**. T-LEV0 (sign(Δ_{−s*}) ≠ sign(Δ)) implies FAIL.

### 7.3, 7.4 Moved

v3 Sections 7.2 (mechanism readings), 7.3 (LVIS block) and 7.4 (C2) move to the later registration (Section 14).

### 7.5 Printed whatever happens

- **Systems held fixed (A-06; venue N-01)**, Section 6.2 (v3 verbatim): "The systems are held fixed: each backbone's six systems are a 3 × 2 design (adapters or temperatures by prompt), not a sample, so the intervals describe image variability and the attribution describes these systems; no systems are added here (system jackknife: Supplementary Table S7.8)." The response to reviewers does not list this analysis under A-06.
- **Tier**, Section 6.2 (v3 sentence without its LVIS clause): "These analyses are post hoc and change no registered verdict."
- **Deposit pointer**, Supplementary S7 (v3 sentence cut to the C1 scope): "The full attribution outputs (24-cell grids, attributions by order and by system, and leave-one-out values) are deposited with the code, with every number keyed."
- **Reporting rule (v3 Section 7.2, kept; V-13; to the paper's Section 8.3 checklist, placement item (8)):** "When a federated gold (Open Images, LVIS) is used with verified precision, report each system's verifiable share and the unknown-as-error score beside it." (LVIS is named here as a kind of gold, not as a set of this study.)
- **Leverage sentence (venue m3-03).** The leverage definition and, when it fires, T-LEV1 never leave the main text (Section 7.6), so the abstract clause "reference-gold signs rest on one verbose system" keeps main-text support.

### 7.6 Text placement and the length budget (V-03, V-08; M3-01)

**Rule (v3, unchanged):** (a) main text: net ≤ 0 words; (b) main text plus supplement: net ≤ 0 words; (c) abstract ≤ 250 words; (d) no registered FAIL leaves the abstract; (e) no cut that CONTRIBUTIONS 9.2 credits to another addition is used; (f) everything not placed goes to the deposit; (g) counting method of the `abstract_A.md` header (comments removed, whitespace split, tables included; a placeholder counts as one word; multi-word fills added explicitly).

**M3-01 (venue MAJOR) resolved by the cut.** T-C2-UP, the C2 headline, D-C2, T-C2-CL and Table 6's C2 rows leave this registration with C2, and so do the two cuts tied to them (Section 6.6's nested-form sentence, −40; Table 6's caption sentence, −43). The ledger is re-run on the go/no-go scope by `~/vsps_out/a_gonogo/tools/length_gonogo.py` (its sha256 and output are recorded in FIXES.tsv row M3-01), which asserts every added text verbatim against this file and measures every cut on the frozen text `~/vsps_out/a_ledger/src` (b04c771). It prints the worst case of each paper verdict and the expected case, each with its net, before any value exists. **Measured (output `length_gonogo.out`):** main-text cuts 457 words, supplement cut 82. **Expected case** (T-C1-BOTH on both backbones in the T-C1-BB compact form, T-LEV1 on the first backbone, both J pass, verdict GO, no add-on): main +423 (net **−34**), supplement +92, overall net **−24**; nothing moves. **Worst case** (the longest branch sentence, the longest T-J that the verdict allows, all three add-ons, T-NR, T-SUP and T-OD, two full branch sentences): before the priority rule main net +17 (GO), +42 (CONDITIONAL-ONE), +39 (CONDITIONAL-OPEN); after it main net −15, −13, −16 and overall net −9, −7, −10. What leaves in the worst case: the add-ons (9) and, in the two CONDITIONAL verdicts, the reporting rule (8), and the two full branch sentences of the supplement (to the deposit; Section 6.2 keeps the compact sentence). **The verdict sentences (item 4), the leverage sentence with T-LEV1 and T-J (item 5) and Table C1 (item 6) never leave the main text** (M3-01: the text most likely to print is no longer the first to go). Abstract: 250 words or fewer in every verdict (heads of 15, 11, 8 and at most 17 words against the 17-word cut). Highlight 1: at most 82 characters. Under NO-GO the paper is cut to a report, so the ledger does not apply; only the abstract head is counted. The writer measures the filled text again (venue m3-02: the filled Table C1 is measured and recorded in FIXES.tsv with the net, and rules (a) and (b) are re-tested on it).

**Main-text cuts (measured).** Section 6.2 "Reading." paragraph (replaced by the C1 paragraph); Table 4: the two bracket columns (the lower bracket moves to Table C1); Table 4 caption: the bracket sentence; Table 4 caption: the fixed-systems and jackknife sentence (the A-06 sentence replaces it); Section 6.5 cut to its one verbose-system sentence.

**Placement priority (main text, highest first; the order `length_gonogo.py` applies).** (1) the tier sentence; (2) the A-06 sentence; (3) the printed C1 paragraph with its branch sentence (T-C1-BB compact form when the backbones differ); (4) the verdict sentences of Section 7.8 (sec1 scope sentence, contribution 1 clause, sec10 clause); (5) the leverage definition with T-LEV1 and the T-J sentence; (6) Table C1; (7) RQ1b; (8) the reporting rule in Section 8.3; (9) the add-on sentences (V, pooling, acts against). If the filled text breaks (a), items leave the main text from the bottom of this list; an item that leaves goes to the supplement, and supplement items leave to the deposit from the bottom until (b) holds. Supplement, highest first: (1) the deposit pointer; (2) T-NR, T-SUP and T-OD; (3) each backbone's full branch sentence under T-C1-BB; then moved main items. Items (1)–(6) of the main list and (1) of the supplement list never leave the paper.

**Main-text exhibit.** Table C1 (Section 6.2): rows "first backbone" and "second backbone"; columns Δ; Δ without the highest-leverage system (with its interval); φ_V, φ_Pg, φ_Ph, φ_Rg, φ_Ω with image intervals and a mark for each term that keeps condition (d); the lower bracket (L°, fed-err, fed, mic) moved from Table 4; ordered leave-one-out fits (of 6). No new figure. D-C1-0's ratio is printed in the T-C1-RG sentence when that branch fires, otherwise in the deposit.

**Abstract (venue N-02, N-03; ≤ 250 words).** The registered clause "Post hoc, the positive label-gold sign depends on excluding unverifiable mentions; settled by a human annotator, they leave it positive on both backbones (single annotator);" **stays verbatim**. One head (Section 7.8, by verdict) is inserted after its "Post hoc," and ends with ";". The paired cut is the 17-word LongCap-Arena sentence "In LongCap-Arena human judgments relevance falls with object count; count-matched precision tracks it worse than raw precision.", removed from the abstract only. Each head is at most 17 words, so the abstract stays at or below 250. The clause "reference-gold signs rest on one verbose system" stays.

**The u_V clause** of Section 4.3 enters Section 6.2 through T-C1-SC only; the abstract heads of Section 7.8 carry no add-on.

**RQ1b (post hoc):** "What carries the slope change at the label step?" RQ1 keeps its registered text, relabelled "(gold ladder; registered)" without "completeness".

**Title (OPEN_ITEMS O-T).** Fixed in this file at G0-REG, before any value: the investigator's answer, or by default "Gold, Scoring Rule and the Verbosity Slope of Object Hallucination Metrics: A Registered Audit". Under NO-GO the report's title is the one of Section 7.8.

### 7.7 Changes to the reading PI-1202m approved (v3 Section 7.7, C1 rows, and this registration's rows)

| Element | This registration | Kind |
|---|---|---|
| v1: "distinguishable" = image interval excludes 0 | "Carries" = interval + same sign + SESOI + leverage survival | Stricter only (v2) |
| v1: φ_R-only keeps "completeness" | "Completeness" only with R_g carrying on both backbones and the within-vocabulary 2× ratio | Stricter only (v2) |
| v1: three unions with fixed inner orders; "Owen" | Five players, one precedence, 60 orders; V acts on both sides | **Method change; flagged** for the G0-REG judge (O8) |
| v1: φ_V absent | φ_V a fourth term with its own sentence | **New text; flagged** (O8) |
| v2: "acts against" without leverage; group decisions unadjusted | Leverage condition (d) for "acts against"; Holm over the four group totals; Monte Carlo flag | Stricter only (v3) |
| — | **Go/no-go layer:** a paper-level verdict (Section 7.8) read from the unchanged Sections 7.0–7.1 and the new leverage reading of Section 7.2; P_g and R_g are the gold-content players | **New; flagged** (O8′). It changes no reading of a term; it adds what the paper does with the readings |
| — | **Scope cut:** C2, LVIS, COCO-5000, the mechanism tests, the completed-status cells and the within-cluster slopes move to a later registration (Section 14) | **Flagged** (O8′); nothing that stays is changed by it |
| v3: separate committed freezes `RANKS.json` and FZ-Q before the cells | One invocation; `RANKS.json` written once before any reference or status file is opened (an ordering, not a blind); FZ-Q moves with the mechanism tests | **Flagged** (O8′) |

### 7.8 The paper-level verdict: GO / CONDITIONAL / NO-GO, and the sentences each prints (new)

**Step 1, attribution state A_b per backbone (first match wins; total by construction).** Using Section 7.0–7.1 unchanged: R_g "carries" when the recall-gold group carries; P_g "carries" when the scoring group carries and P_g is named inside it; P_h "carries" likewise; a gold player "acts against" by Section 7.0's acts-against conditions (R_g on its Holm-adjusted p; P_g on its own unadjusted interval, whatever its group does).

1. **NR**: an anchor of Section 4.1 failed on b (T-NR); nothing else is computed on b.
2. **LEV0**: sign(Δ_{−s*}) ≠ sign(Δ) (T-LEV0; no term is credited).
3. **SPLIT**: one gold player carries and the other acts against.
4. **GOLD**: a gold player carries.
5. **AGAINST**: a gold player acts against.
6. **RULE**: P_h carries.
7. **UNSPLIT**: the scoring group carries and neither of its players is named.
8. **OTHER**: V or Ω carries (T-C1-VO).
9. **NONE**: otherwise (T-C1-NONE).

**Step 2, state per backbone.** **STANDS** if L_b = PASS (Section 7.2) and A_b = GOLD. **FALLS** if A_b ∈ {LEV0, AGAINST, RULE, OTHER}, or A_b ≠ NR and L_b = FAIL. **OPEN** if L_b = PASS and A_b ∈ {SPLIT, UNSPLIT, NONE}. **NR** if A_b = NR.

**Step 3, paper verdict (over the two backbones; total over the 16 pairs of states).**

| States (either order) | Verdict |
|---|---|
| STANDS, STANDS | **GO** — the main finding stands |
| STANDS with FALLS, OPEN or NR | **CONDITIONAL-ONE** — it stands on one backbone only |
| OPEN, OPEN; OPEN, NR | **CONDITIONAL-OPEN** — the ordering survives the leverage rule, but what carries the label step is not identified |
| FALLS with FALLS, OPEN or NR | **NO-GO** — the main finding does not stand |
| NR, NR | **NO VERDICT** |

A run that writes a `NOT_RUN` record (cap, error, refusal; Section 8 (vii)) gives **NO VERDICT** as well. T-SUP and T-OD never change the verdict; when the verdict on common support would differ, the verdict line adds "(on common support: <verdict>)".

**Step 4, what happens to Paper A, and the exact sentences.** Placeholders: <b> ∈ {"first backbone", "second backbone"} (2 words); <other> the other one; <d> = Δ_{−s*} with [<ci>]; <reason> from the reason list below. Every verdict also prints the Section 7.1 branch sentences, the Section 7.5 sentences and the T-J sentence; no sentence says or implies that a registered verdict changed, and Table 1, the S4.0 ledger and the failure count are untouched in every verdict.

**Reason list (one per FALLS, OPEN or NR backbone; used in <reason>):** R-J1 "the ordering fails without <systems>"; R-J2 "without the most verbose system the label step is not above zero (<d> [<ci>])"; R-LEV0 "without the most verbose system the label step changes sign"; R-RULE "scoring only the mentions the Open Images labels can judge carries it"; R-OTHER "<the scoring vocabulary / the recall pooling> carries it"; R-AG "the gold's content acts against it"; R-OPEN "what carries it is not identified"; R-NR "its cells could not be reproduced through the registered scorer". When two reasons apply, both are printed, joined by "and", in this order.

**T-J (Section 6.2, after the leverage sentence; always).** Both L_b = PASS: "Without any one system the ordering holds in every leave-one-out fit on both backbones, and without the most verbose system the label step stays above zero (<d> [<ci>] and <d> [<ci>] points)." Otherwise, one sentence per backbone: L_b = PASS: "On the <b> the ordering holds in every leave-one-out fit, and without the most verbose system the label step stays above zero (<d> [<ci>] points)."; L_b = FAIL: "On the <b>, <R-J1 and/or R-J2 or R-LEV0 text>." NR: the T-NR sentence only.

**GO.**
- *Verdict line (LOG, team-lead, the investigator):* "GO: the main finding stands. On both backbones the gold's content carries the label step, and the ordering and the label step survive removing any one system and the most verbose system. Paper A continues as planned."
- *What happens:* Paper A continues as planned with the Section 7.1 sentences placed by Section 7.6.
- *Abstract head:* "gold content carries the label step on both backbones, also without the most verbose system;" (15 words)
- *Highlight 1:* "On XM3600 gold content carries the label-step slope change on both backbones"
- *Contribution 1, appended before "(Sections 4 and 6)":* "; post hoc, gold content carries its label step on both backbones"
- *Sec1 scope paragraph, after "it changes both the gold and the precision rule (Sections 3.1 and 6.2).":* "Post hoc, the gold's content carries the label step on both backbones, also without the most verbose system (Section 6.2)."
- *Sec10 conclusion, after "(… the label step changes both the gold and the scoring rule)":* "; post hoc, its gold content carries that step on both backbones"

**CONDITIONAL-ONE** (gold content carries on <b> only).
- *Verdict line:* "CONDITIONAL: the main finding stands on the <b> only. On the <other>, <reason>. Paper A continues with the sentences below changed; the second-backbone or first-backbone support is no longer claimed for the gold reading."
- *What happens:* Paper A continues; the five sentences below replace or extend the current ones; the registered verdicts and the sentence "A second backbone reproduced it (537 of them)." stay, because the registered ordering with all systems did reproduce.
- *Abstract head:* "gold content carries the label step on the <b> only;" (11 words)
- *Highlight 1:* "On XM3600 gold content carries the label-step slope change on one backbone only"
- *Contribution 1, appended:* "; post hoc, gold content carries its label step on the <b> only"
- *Sec1 scope paragraph, appended as above:* "Post hoc, the gold's content carries the label step on the <b> only (Section 6.2)."
- *Sec10 conclusion, appended as above:* "; post hoc, its gold content carries that step on the <b> only"

**CONDITIONAL-OPEN.**
- *Verdict line:* "CONDITIONAL: the ordering survives the leverage rule, but what carries the label step is not identified (<reasons per backbone>). Paper A continues as a report of the registered ordering only; no sentence credits the gold's content with the label step."
- *What happens:* Paper A continues; every sentence that reads the label step as a gold effect is replaced by the sentences below; the title keeps the registered default.
- *Abstract head:* "what carries the label step is not identified;" (8 words)
- *Highlight 1:* "XM3600 label step: what carries the slope change is not identified (two backbones)"
- *Contribution 1, appended:* "; post hoc, what carries its label step is not identified"
- *Sec1 scope paragraph, appended:* "Post hoc, what carries the label step is not identified (Section 6.2); the ordering survives removing any one system on <the backbones where J1 passes>."
- *Sec10 conclusion, appended:* "; post hoc, what carries that step is not identified"

**NO-GO.**
- *Verdict line:* "NO-GO: the main finding does not stand. <For each FALLS backbone: 'On the <b>, <reason>.'> Paper A is cut to a short negative-result report."
- *What happens:* Paper A is cut to a short negative-result report (main text about 4,000 words, a target, not a rule). It keeps: the registered gold-ladder predictions with their verdicts exactly as registered (Table 1, the S4.0 ledger and the failure count unchanged), the measurement setup, Table 4, this go/no-go test (Table C1 and the T-J sentence) and the limitations. The count-control proposal, the human-judgment and preference sections, the exchangeability diagnostic and the certificate leave Paper A; their fate is a separate decision of the investigator. The writer builds it from the sentences below; the investigator rewrites all text.
- *Title:* "Gold, Scoring Rule and the Verbosity Slope of Object Hallucination Metrics: A Registered Audit with a Negative Result"
- *Abstract head (in the current abstract until the report replaces it):* "the label step is not carried by gold content (<reasons, at most 8 words>);" (at most 17 words)
- *Report abstract, fixed sentences (each printed; the bracketed alternatives by outcome):* "Object hallucination scores (CHAIR, object F1) depend on an incomplete gold object set." "We registered the prediction that object F1's verbosity slope is ordered from one reference to all references to verified labels, and it passed on 600 Crossmodal-3600 images with two Qwen backbones." "The informative label step changes the gold and the precision rule at once." "A registered post hoc test attributed it over 24 scoring cells and refitted every slope without each system." "<For each FALLS backbone: 'On the <b>, <reason>.'>" "So the ordering does not show that the gold's content sets the verbosity slope; it is not evidence for gold completeness as the factor of score validity." "Twelve registered predictions failed (two of five on Crossmodal-3600)."
- *Highlights (report):* "A registered gold ladder for object F1 passed on XM3600 with two backbones"; "Its label step is not carried by the gold's content under a registered test"; "Reference-gold slope signs on XM3600 rest on one verbose system".

**NO VERDICT.**
- *Verdict line:* "NO VERDICT: <both backbones' anchors failed (<anchor ids>) / the run stopped (<NOT_RUN reason>)>. Nothing in Paper A changes. A new licence (after a failed run) or an amendment ruled before any further computation (after failed anchors) is needed; until then Paper A does not continue past this test."
- *What happens:* the paper waits; team-lead reports to the investigator the same day.

**Who reads the verdict.** The code writes the verdict, the states, the reasons and every filled sentence into `GONOGO_RESULT.json` by this section's rule. The result-read judge checks each against this section, and the verdict line goes to the LOG and to the investigator. No one may choose among the sentences.

---

## 8. Where each computation runs, and run conditions

| Step | Reads | Host | Gate |
|---|---|---|---|
| T0 synthetic self-tests and mutants | synthetic worlds only | the investigator's PC (as A-FAM's tests) or a rented host; never the laptop | none |
| G0-REG judge reads (before the commit) | the A3 provenance fields (Section 4.1 form) | laptop | before G0-REG |
| One invocation `scripts/a_gonogo/gonogo.py run`: S0 G-CENSUS, S1 leverage (writes `RANKS.json`), S3a anchors, S3b cells, attribution, leave-one-out refits, D-C1-0, the readings of Sections 7.0–7.2 and the verdict of 7.8 | captions, matcher, both prereg JSONs, then references, OIV7 statuses, the OIV7 class descriptions, anchor keys (Section 10.6 lists by phase) | laptop | after G1 and CON; licence **LIC-gonogo-run** |

**Conditions for the invocation (CON; AU-07, PI-1202m item 19, OPS-1202dc).** (i) **Evidence, quoted by LOG id and sha256:** the LOG line that closes the investigator's CORRECTIONS file, and the PI2 and R3 freeze lines (both annotators finished; RELABEL_PLAN item 3, files frozen with sha256 on the LOG), unless the investigator's own words grant the exception of OPEN_ITEMS G-1, which the licence then quotes; no file in `~/vsps_labels/` is read to check this. (ii) Either `data/results/a_family/AF_TRUNCQ.json` written, judge-read and committed, or A-FAM's NOT_RUN record for TRUNC-Q committed, unless the G0-REG ruling adopts the reading of OPEN_ITEMS G-2 (this registration ranks no mention and cuts no caption). (iii) The licence line is a **named exception to PI-1111j citing PI-1202m**, with the command, the code commit, the input pins, the measured self-test time and the caps; one invocation. (iv) No rating server is running: the start check prints no listener on ports 8790–8793 **and** `pgrep -f obj_rater/server.py` returns nothing. (v) `OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=MKL_NUM_THREADS=2`, `nice -n 15`. (vi) **Caps:** CPU cap = measured PC self-test time × (real size ÷ synthetic size) × host factor 3 (the 4-vCPU laptop against the PC) × 3, at most 6 CPU-h; wall cap = 2 × CPU cap; the factor and the arithmetic are printed in the licence. (vii) On any cap, error or audit-hook refusal the invocation writes a `NOT_RUN` record and no partial output is kept; no resume, and a rerun needs a new licence. (viii) One pass; outputs write-once with a `.sha256` sidecar.

No real-data step runs on the PC or on any rented host (PI-1127a). No GPU. No network.

---

## 9. Cost

- **GPU:** 0. **Network:** 0. **Human:** none beyond the judges (G0-REG ruling, IRREVERSIBLE tier; G1 ruling; one result-read judge).
- **CPU:** the run builds the two registered contexts once (the registered scorers' own load), then 24 cells per backbone plus the anchors, each over the registered draws (first backbone B_MSTAR = 500 slope rows; second backbone the registered `n_boot`), and S + 1 leave-one-out refits that reuse the per-system cell draws (a refit is an OLS slope over S − 1 numbers per draw row, not a new scoring). The 60-order attribution is a fixed linear combination of the 24 cell slopes. Expected minutes, not hours; the measured PC self-test time sets the caps (Section 8 (vi)).
- **Calendar:** the run waits for CON (Section 8); the code and the PC self-tests do not.

---

## 10. Implementation details (concrete values)

### 10.1 Sets and systems

| Set | Systems (S; pairs) | Images | Golds and matchers |
|---|---|---|---|
| XM3600-600, first backbone | Qwen2.5-VL-7B zero-shot, p1_s43, fuse2_s42 × {short, detailed} (6; 15) | 600 (`data/xm3600_subset.txt`) | one reference (v3 random-k, `NSUB_RANDK` draws), all references; OIV7 via `vi_oiv7_map`, `oiv7_labels`; matcher `objects_in(raw_tone=False)` |
| XM3600-600, second backbone | Qwen3-VL-8B zero-shot, T ∈ {0, 0.5, 0.8} × {short, detailed} (6; 15) | 537 clean of 600 | `score_g2b` `gold_variants` |

System order for the tie rule: the order of `systems_queued_in_58_z` in `manuscript/prereg/2026-10-14_xm3600_predictions.json` (first backbone) and of `families.xm600.LADDER` in the G2-B registration JSON (second backbone), as the registered contexts read them.

### 10.2 Load filter

References and golds are restricted to the 600 xm600 ids at load, as the registered contexts do; the loaders print the counts kept. Left out: COCO-5000, COCO val2017 A-T3, English-output families, UIT-ViIC-231, PASCAL-50S, the A-E3 Aya xm600 runs.

### 10.4 Statistics constants

Each backbone's registered draws (Section 4.1). Holm over the four group totals per backbone. SESOI 1.0 F1 point per unit of ln M. Monte Carlo flag: ± 5 draws of the cut. T-LEV1 at |Δ_{−s*}| < 0.5 |Δ|. J2: interval above 0, Δ_{−s*} ≥ 1.0, Monte Carlo flag. "Completeness" ratio 2. Anchor tolerances: 0.005 (A1–A5), 0.01 (A7). Coincidence checks at 1e-9.

### 10.5 Inputs, by custody class (names and pins; nothing opened)

The builder regenerates the tracked rows from `git ls-files -s` output at G0-REG, never by hand (AU-13). Values below: `git ls-files -s` and `git log -1 --format=%h` at HEAD bbf49ee, 2026-12-02.

**Tracked (blob = git object id; commit = last commit touching the path):**

| Input | Role | Blob | Commit |
|---|---|---|---|
| `data/xm3600/oiv7_labels.json` (sha256 bac3953a…, `bracket.py` PINS) | OIV7 statuses | 101a6ae2 | e564ed6 |
| `data/xm3600/vi_oiv7_map.json` | class map | 4cd86683 | e564ed6 |
| `data/xm3600_subset.txt` | 600 ids | 49616560 | e564ed6 |
| `manuscript/prereg/2026-10-18_g2b_qwen3vl_ladder.json` (sha256 c506bc77…, `bracket.py` PINS) | G2-B registration (`g.PREREG`) | fac82920 | 0932ba1 |
| `manuscript/prereg/2026-10-14_xm3600_predictions.json` (sha256 5d0134bf…, `bracket.py` PINS) | first-backbone registration (`v.PREREG_JSON`) | 204271c9 | 4ccbee3 |
| `data/results/n_f1/bracket_result.json` (sha256 4796ed12…, `a_cert.py` PINS) | anchor keys A1, A2, A4 only | 925969fb | 9f0c088 |
| `data/results/g2b/g2b_score.json` (sha256 68be2b7a…, `bracket.py` PINS) | anchor key A5 only | 103f9f33 | 47de6b6 |
| `data/results/a1_robustness/a1_system_robustness.json` (sha256 af77ffa0f82b…, paper S7.8 source note) | anchor keys A7 only | fbb957dd | 9c02aaa |
| `scripts/paperA/a1_system_robustness.py` | the script that wrote A7's keys (names of keys only) | ef020729 | 9c02aaa |
| `manuscript/journal_draft/number_manifest.tsv` | committed blob for the key names of printed values (`git show HEAD:…`, not the modified working copy) | 641ff3d8 | 24c83d5 |
| `manuscript/prereg/2026-11-12_a_e3_arm/xm600.tsv` | xm600 image ids for the held-out check (Section 12) | a4fc90f9 | 26574ef |
| Code reused: `scripts/g2b/score_g2b.py`, `scripts/n_f1/bracket.py`, `scripts/xm3600_oiv7.py`, `rescap/chair.py` | scoring, bracket contexts, status rule, matcher | d0252497, e8641ea3, bbd8781f, 105607da | f942714, c8bd21c, e564ed6, a0accb5 |
| Matcher closure (sha256 from `bracket.py` PINS): `rescap/vi/lexicon.py` fbc945f2…, `rescap/svp/matching.py` a9253060…, `rescap/vi/color.py` 242fc46f…, `scripts/object_prf.py` 6b711280…, `scripts/score_coco_probe.py` d11db7e1… | first-backbone path | 9cfa729c, ac59b3f7, 26209993, 337f7872, 4e7b1401 | 996c32f, 1f30d09, 1f30d09, 20ea9d4, a0accb5 |
| Known executed closure: `scripts/clean_supervision.py`, `scripts/person_uncap.py`, `rescap/vlm/mock.py`, `rescap/vlm/base.py`, `rescap/__init__.py`, `rescap/vlm/__init__.py`, `rescap/vi/__init__.py`, `rescap/svp/__init__.py` | imported by the route | aa3e7237, 0299eb79, e4d99abd, 40c32127, 3b4c0800, 33f70985, 993b76d0, d9ef969a | 93070e1, 996c32f, 1f30d09 (the six `rescap` files) |

**Untracked, pinned by sha256 in committed text** (pin source: `scripts/n_f1/bracket.py` PINS, commit c8bd21c; never hashed or opened for this package):

| Input | sha256 (first 12) |
|---|---|
| `data/results/xm3600/xm3600_{fuse2_s42-detailed, fuse2_s42-short, p1_s43-detailed, p1_s43-short, zeroshot-detailed, zeroshot-short}.preds.json` | b941181c7b11, 426c2d8140a9, 296a26bfe176, 1150a046e634, 47db3b9d2795, 1f3573324772 |
| `.session_backup/2026-10-20/g2b_score/outputs/g2b_q3_xm600-{detailed-T0, -T05, -T08, short-T0, -T05, -T08}.preds.json` | a66647d12140, 3e6189d627af, 944668eb32fb, 82b6ef5fdb9b, 522819dfe54d, 71b168e79099 |
| `data/datasets/xm3600/test_data.json`, `data/datasets/xm3600/oiv7/oidv7-class-descriptions.csv` | 0a613214f956, 84a4373a0efb |
| **`.session_backup/2026-10-14/r12_verify/evaluate_xm3600_predictions_v3.py`** (first-backbone registered scorer) | 24356632c1c9 |
| `.session_backup/2026-10-14/r12_verify/xm3600_full_verdict.json` (anchor A3 key only) | 0b2b3aa5e1a3 |

**Untracked, no committed pin:** the six sidecars `.session_backup/2026-10-20/g2b_score/outputs/g2b_q3_xm600-{short,detailed}-{T0,T05,T08}.preds.json.sha256` (names seen by a names-only listing on 2026-12-02), which `score_g2b.load_runs` reads (l.427–431). The G1 builder records their sha256 (bytes hashed, nothing parsed) in the G1 commit, and the invocation's G-CENSUS checks them.

**Status of the v3 evaluator (M-07, AU-05; found by name only).** `git ls-files` does not list it; `git log --all -- '*evaluate_xm3600_predictions_v3.py'` returns no commit; no commit message names it; it is excluded by `.git/info/exclude` line 9 (`.session_backup/`). It exists (85,340 bytes, modified 2026-10-15 09:06 local), and its sha256 24356632… equals the pin committed in `scripts/n_f1/bracket.py` PINS (c8bd21c, 2026-10-21), which also loads it in `s75_context`. It is code; no result file was opened. **Reproduction:** the C12 code loads it only after `bracket.check_pins` passes and only through `bracket.load_modules`' route (module level defines constants and functions; `evaluate_suite` is never called); the anchors A1–A3 are reproduced through it or the first backbone is marked not reproducible (T-NR). The registration commit records this status; it does not commit the file (it stays untracked; committing a registered instrument after its results is a separate decision, OPEN_ITEMS O22).

**Executed closure (AU2-02).** Loading through `bracket.load_modules` executes `score_g2b` and the v3 evaluator, which import `score_coco_probe`, `xm3600_oiv7`, `clean_supervision` (which imports `person_uncap`), `object_prf`, `rescap.chair`, `rescap.vlm.mock`, and through the package `__init__` files of `rescap`, `rescap.vlm`, `rescap.vi` and `rescap.svp` further modules (`rescap.metrics`, `rescap.repro`, `rescap.vocab`, `rescap.vlm.base`, `rescap.vlm.registry`, `rescap.vi.classifier`, `rescap.vi.color`, `rescap.vi.lexicon`, `rescap.svp.entailment`, `rescap.svp.matching`, and whatever those import). **Registered rule:** the executed closure is the set of files under the repository root present in `sys.modules` after `bracket.load_modules()`, recorded once by self-test T9 (v3's S10) in a tree built from the allowlist alone (`check_pins` patched to a no-op in that one test only, because the tree holds no data), listed with blob ids in the G1 commit, and checked at run time: any module outside the list is a refusal.

**Hash-only reads (AU2-02).** `bracket.check_pins` opens and hashes the 35 paths of `bracket.PINS` (blob e8641ea3), and `score_g2b.check_pins` hashes the 24 `frozen_files` paths (12 instruments, 12 data) of the G2-B registration JSON (blob fac82920) and runs `git show HEAD:<path>` for each. Among them are `data/coco_probe/instance_gold.json`, `data/uitviic/instance_gold.json`, `data/datasets/uitviic/test_data.json`, `data/coco_probe/probe_val2017_ids.txt`, `PD-28.txt`, `xm3600_full_verdict_v2.json` and `g2b_score_record/precheck.json`. These bytes are hashed, never parsed, except the paths that a phase's parse list names (Section 10.6, precedence).

G-CENSUS (inside the invocation, before S1) re-hashes every untracked pinned input and the sidecars and checks every tracked blob; **a mismatch stops that backbone with a LOG line**; dropping one system changes S and every slope and needs an amendment (AU-15).

### 10.6 The audit hook (AU3-01, AU3-02; replaces v3 Section 11.2's hook paragraph)

The hook (`sys.addaudithook`, installed before any project import) refuses every `open` of a path that is not on a list of the current phase, and every pattern of A-FAM's never-list (`*gold*`, `test_data.json`, `dataset_coco.json`, `captions_*.json`, `*key*`, `*assignment*`, `*practice*`, `*PLANT_KEY*`, `vsps_labels*`) unless that exact path is on a list of the current phase. Lists are exact (path + sha256). The invocation has two phases, switched in-process: **P1** (S0 and S1, label-free) and **P3** (S3a and S3b).

- **Parse list P1:** the 12 caption sets of Section 10.5; `manuscript/prereg/2026-10-18_g2b_qwen3vl_ladder.json` (c506bc77…; read by `load_modules` and `g2b_context` as `g.PREREG`); `manuscript/prereg/2026-10-14_xm3600_predictions.json` (5d0134bf…; read by `s75_context` as `v.PREREG_JSON`); `data/xm3600_subset.txt`; the six sidecars (sha256 from the G1 commit); `RANKS.json` (write).
- **Parse list P3:** P1 plus `data/datasets/xm3600/test_data.json` (0a613214…), `data/xm3600/oiv7_labels.json` (bac3953a…), `data/datasets/xm3600/oiv7/oidv7-class-descriptions.csv` (84a4373a…; read by `resolve_map` in `s75_context`), `data/xm3600/vi_oiv7_map.json` (blob 4cd86683), the four anchor key files of Section 10.5 (read only by the anchor function, which reads only the named keys), and the output files of Section 15 (write).
- **Hash-only list (bound to the call, AU3-02):** the 35 `bracket.PINS` paths and the 24 G2-B `frozen_files` paths, active in every phase that calls `bracket.load_modules`, `bracket.check_pins` or `score_g2b.check_pins`.
- **Precedence (AU3-01 (a)).** A path on the current phase's parse list may be opened from any frame. The frame check binds only paths that are on the hash-only list and **not** on the current phase's parse list: such a path may be opened only from `bracket.sha` called inside `bracket.check_pins`, or from `score_g2b.sha256_file` called inside `score_g2b.check_pins`. The `subprocess.Popen` event is allowed only with argv `["git", "-C", <root>, "show", "HEAD:<p>"]` for a path p of the hash-only list, from `score_g2b.git_blob_sha` inside `check_pins`.
- **Executed closure.** Files of the executed closure (Section 10.5) are opened only by the import system (`io.open_code` from `importlib._bootstrap_external` frames, or `spec.loader.exec_module`); an `open` of a closure file from any other frame is refused. Opens under the Python installation and the one user-site directory below are allowed read-only.
- **Opened-files record (AU3-01 (c)).** Self-test T9 records every `open` event (path, mode, calling function) of one synthetic pass through `s75_context`, `g2b_context`, the anchor function, the cell and attribution functions and the leave-one-out refits, in a tree built from the allowlist alone with synthetic files at the registered paths. The G1 commit lists that set. **Any path outside the registered lists stops G1**, and the fix is an amendment ruled before any real data; the record is authoritative over this text, because `score_g2b.Dataset` was not read for this package.
- **Interpreter.** `python3 -I -B`. Because `-I` hides the user site and numpy is installed only there on the laptop, the script appends exactly one directory, the user site of the running interpreter (`site.getusersitepackages()`, resolved after the hook is installed), to `sys.path`, prints the numpy version and the interpreter version into every output, and imports nothing else from outside the repository and the standard library. On the PC the self-test prints the same fields.

---

## 11. Custody and process

### 11.1 Registration before code

**G0-REG.** `manuscript/prereg/2026-12-03_a_gonogo/` is committed through the gatekeeper under an **IRREVERSIBLE-tier ruling (≥ 85)**: this file, `UML.md`, `SELFTEST_PLAN.md`, `OPEN_ITEMS.md`, `FIXES.tsv`, `SHA256SUMS`, with the title (O-T), the provenance read of A3 (O22) and the judge's rulings on O8, O8′, G-2 and G-4 written in. The G0-REG ruling also re-derives the DERIVED numbers of Section 5. No code exists before this commit. G1 quotes it, and the licence quotes both commits.

### 11.2 Code time

`scripts/a_gonogo/gonogo.py` (modes `selftest`, `run`), `scripts/a_gonogo/test_gonogo.py` (synthetic worlds and mutants) and `scripts/a_gonogo/SHA256SUMS`. The code wraps the pinned functions without editing them. Synthetic worlds only, on the investigator's PC or a rented host (SELFTEST_PLAN). **G1** commits the code, `SHA256SUMS`, the self-test records, the executed-closure list, the opened-files record and the sidecar sha256 values, under a REVERSIBLE-tier ruling with a diff read; the held-out check is repeated (Section 12).

### 11.3 Freezes

`RANKS.json` is written once inside the invocation before any reference or status file is opened (Section 4.4 (ii)). No other freeze exists in this registration.

### 11.4 Order with A-FAM's TRUNC-Q

Two inputs are TRUNC-Q sources (`xm3600_zeroshot-detailed` 47db3b9d, `g2b_q3_xm600-detailed-T0` a66647d1). v3 made every step wait for `AF_TRUNCQ.json` (or its NOT_RUN) because v3's S1, S2 and C2 ranked mentions inside captions. This registration ranks no mention and cuts no caption; it scores the two sources whole, through the registered scorers, as Paper A already did. Whether A-FAM clause A4-5 still binds is ruled at G0-REG (OPEN_ITEMS G-2). **Default: the v3 condition stays (CON (ii)).**

### 11.5 Other custody rules

- Outputs hold counts, rates, slopes, shares, intervals and sha256 values; never caption, reference or label text, never per-image labels.
- No host transfer of references, golds, captions or outputs. The PC (or rented host) receives synthetic test code and worlds only.
- Outputs go to `data/results/a_gonogo/` (AU3-05 (a)); all files of Section 15 are committed through the gatekeeper after the result read.
- Paper text: every row carries its tier; no statement about AI tools; no new gold labels.

---

## 12. Held-out sets

No unspent held-out set is an input. XM3600-600 is previously analysed. **Registered counts:** xm600 against every list of A-FAM §13.6 (Paper C XM3600 dev500/test2500 and near-duplicate pins, by XM3600 id; Paper C OV-test and KTVIC test, by image sha256 from column 3 of `xm600.tsv`) = 0 (A-FAM §13.6, measured 2026-12-02 at 2fa8bf6, CC-602r J02; repeated at A-FAM G1, bbf49ee). The COCO-id lists do not apply (xm600 uses XM3600 ids). The check is repeated at this G1 by the same rule; a changed count stops G1 and goes to team-lead and the judges.

---

## 13. Risks

1. **Anchors fail:** that backbone is NR; two NR give NO VERDICT.
2. **The first backbone's leverage condition:** with s* removed the step is 5.14 points, so a gold player must keep ≥ 1.0 of it; this leg decides most verdicts and is stated before any value (Section 5).
3. **Interactions dominate:** order-dependence rule (Section 4.3); the verdict reads φ, the Shapley mean, and T-OD is printed beside.
4. **Few systems, designed set:** leverage rule, per-system attribution, leave-one-out values; the t-interval is printed, never read.
5. **Support changes:** T-SUP; the verdict line names a different common-support verdict.
6. **The pinned first-backbone scorer may not be the one that wrote A3's file:** provenance read before G0-REG; a failed A3 gives T-NR with no anchor switch.
7. **The annotator and TRUNC-Q gates delay the run:** stated in OPEN_ITEMS G-1 and G-2 with recommendations; the code and the PC self-tests proceed meanwhile.

---

## 14. Moved to a later registration (with v3's text and its panel record)

Each item keeps its v3 text (`~/vsps_out/a_c12_design_v3_frozen/DESIGN.md`) and its open findings, to be registered later:
- **C2 in full** (v3 Sections 5.1–5.6, 7.4; rows C2-1 to C2-6, C2-L, C2-1L, C2-2L; the joint relabelling null, FZ-E, FZ-P, equivalence, class-popularity null, reversal counts, H-C2a to H-C2d, D-C2, the worst-case interval, the LeHaCE-style row; steps S6, S7). Open: venue M3-01's T-C2-UP placement (rank 7 or folded into the Table 6 caption, with the ledger re-run on the expected branch), R_audit AU3-06 (split S6 / S6-L), and the method reviewer's round-3 check of N-01 (re-run of `sim/null_calibration.py`).
- **LVIS on COCO-5000** (v3 Sections 4.5, 7.3; NET, MAP, FZ-L, S4; H-C1b, (B1)–(B2)). Open: R_audit AU3-03 (NET row paths and shas; the instance-gold keys), AU3-04 (fail-closed `coco_url`; "address-space cap"), AU3-05 (b), (c) (converter output custody; map analyst scope), AU3-07 (b) (the LVIS-hold notice quoted in LIC-c12-net). The PI-1202m hold on LVIS stays.
- **COCO-5000 C1 cells**, which need the LVIS federated gold.
- **The mechanism tests** H-C1a, H-C1c and the class-fixed-effects version (v3 Sections 4.2 shared-profile form, 4.6, 7.2; step S2 and FZ-Q; anchor A6; the q(m) and a(m) profiles; ranks by word-boundary prefixes, v3 Section 10.3).
- **D-C1-E and the completed-status cells** (v3 S5; the late re-labelling sentence of v3 Section 7.5).
- **Within-prompt-cluster slopes** (v3 Section 4.4).
- **The Aya question** (v3 OPEN_ITEMS O-V6) and the English-output families (O6, gate R0).
- **Citations to verify** for the moved parts (Section 16 keeps only those this registration uses).

---

## 15. Output files and keys (folder `data/results/a_gonogo/`)

Each printed number gets one row in `number_manifest.tsv` (file::key, sha256, tier) at the writer step.

| File | Keys |
|---|---|
| `RANKS.json` | `backbone.{b1,b2}.system.<s>.{M, x, h, w}`, `.s_star`, `.tie_rule`, `.M_check` |
| `C1_ANCHORS.json` | `anchor.{A1,A2,A3,A4,A5,A7,A8}.{computed,stored,diff,pass}`, `backbone.<b>.reproducible`, `.A7_dropped_keys[]` |
| `C1_CELLS.json` | `backbone.{b1,b2}.cell.<v>_<p>_<r>_<ω>.{slope,ci95,n_plus}`, `.common_support.*`, `.coincidence_checks`, `.loo.<s>.{one_ref,c0,c1}.slope`, `.loo.<s>.cell.<…>.slope` |
| `C1_ATTRIB.json` | `backbone.*.phi.{V,Pg,Ph,Rg,Omega,scoring,recall,vocab,pooling}.{point,ci95,p_holm,far_side_draws,mc_flag,range60,minus_sstar,loo[]}`, `.Ph_split.{V_first,Ph_first,u_V}.{point,ci95}`, `.w`, `.phi_by_system`, `.Delta`, `.Delta_minus_sstar`, `.reading`, `.D_C1_0` |
| `GONOGO_RESULT.json` | `registration`, `prereg_sha256`, `code_sha256`, `inputs_sha256.*`, `python`, `numpy`, `backbone.<b>.{J1.{n_ordered,S,breaking_systems[]},J2.{delta_minus_sstar,ci95,far_side_draws,mc_flag,pass},jackknife_t95.{one_ref,c0,c1},L,A,state,reasons[]}`, `.verdict`, `.verdict_common_support`, `.sentences.<text id>` (every Section 7.1, 7.5 and 7.8 sentence filled) |
| `README_DEPOSIT.md` | every fixed text of Section 7 not placed in the paper, by text id, filled from these keys |

---

## 16. References (verification state)

- **Verified:** this registration's text cites no source beyond those Paper A already cites.
- **To verify (not cited until verified):** Faigle and Kern 1992 (precedence-constrained Shapley value); Shorrocks 2013 (Shapley decomposition of a statistic).

---

## 17. G1 checklist

1. The code commit's `SHA256SUMS` matches the files; the code imports the pinned modules unchanged (sha256 at HEAD and on disk equal the pins of Section 10.5).
2. The PC self-test records (SELFTEST_PLAN T1–T13) all PASS, with the interpreter and numpy versions printed.
3. The executed-closure list (T9) with blob ids.
4. The opened-files record (T9): every path on a registered list; otherwise G1 stops.
5. The sidecar sha256 values of the six G2-B outputs (bytes hashed, nothing parsed).
6. The held-out count of Section 12, repeated; unchanged.
7. The A7 key paths confirmed by names (Section 4.1); dropped keys listed.
8. The measured self-test time and the caps arithmetic of Section 8 (vi) for the licence.
9. No output, record or log of the self-tests holds caption, reference or label text (T12 mutant).
10. The G0-REG commit id and this file's sha256 are quoted.

---

## 18. G0-REG ruling CC-608 (written in by the judge before any value; binding; where it differs from an earlier section, this section wins)

Ruling CC-608 (IRREVERSIBLE tier, bar 85). Sections 1 to 17 are unchanged except where this section says so. The verbatim v3 blocks stay as they are; the rules below add to them.

### 18.1 Fixes of the go/no-go rule (BLOCKING, closed here)

**J01. Monte Carlo flag and Holm (Section 7.0; N-07 with N-13).** As written, a decision is "within Monte Carlo error" when its far-side count lies within ± 5 draws of its cut. On the first backbone (B_MSTAR = 500 slope rows), the Holm cut for the smallest of the four group p-values is two-sided p ≤ 0.05/4, that is a far-side count ≤ 3.125 draws; for the second smallest it is ≤ 4.17 draws. Every count that passes those cuts (0 to 4) lies within ± 5 of them. So the two best-supported groups could never carry, and no gold player could carry on the first backbone. GO would then be unreachable. Rule added before any value: **a far-side count of 0 is never within Monte Carlo error.** The reason: with 0 of B draws beyond 0, the 95% upper Monte Carlo bound of the one-sided tail is about 3/B, so the two-sided p is at most 6/B = 0.012 at B = 500, which is below the strictest Holm cut, 0.0125. For counts of 1 or more, the ± 5 window stays as written. **The cut of each decision, in draws:** for a group at Holm rank i (raw p ascending, i = 1 to 4), c_i = B × 0.05 / (2 × (5 − i)); at B = 500 this gives 3.125, 4.17, 6.25 and 12.5. For a player's unadjusted decision, and for J2, the cut is B × 0.025 (12.5 at B = 500). **Tie rule:** groups with the same far-side count, and therefore the same raw p, all take the strictest cut among their tied ranks (the smallest i). For example, counts 0, 0, 2, 2 put the two groups at count 2 on rank 3's cut, 6.25: both are within the window, so neither carries, whatever the order of the tie. The flag of Section 7.0 applies to the first backbone's decisions, as written. The second backbone (n_boot = 1000, G2-B registration JSON `design_constants.n_boot`) has no Section 7.0 flag. J2's flag (Section 7.2) applies on both backbones, at the 2.5% cut of that backbone's own number of draws, with the same zero rule. With this rule, GO, CONDITIONAL-ONE, CONDITIONAL-OPEN and NO-GO are each reachable; SELFTEST T7 (h) builds one synthetic world per verdict to show it.

**J02. "The most verbose system" versus s\*.** s\* is the highest-leverage system (Section 4.4). On the second backbone, x̄ lies between the short and the detailed runs, so s\* may be a short run. **Fill rule:** in every fixed sentence of Sections 7.1, 7.2, 7.5 and 7.8, and in the alternatives of J03, the words "the most verbose system" are printed only when s\* = argmax_s x_s on every backbone the sentence covers. Otherwise they are replaced by "the highest-leverage system", which has fewer words, so the ledger of Section 7.6 still holds. `GONOGO_RESULT.json` records `backbone.<b>.sstar_is_most_verbose`. The abstract's registered clause "reference-gold signs rest on one verbose system" concerns the first backbone and is not affected.

**J03. Fair wording when gold content is only part of the step (Section 7.8, GO and CONDITIONAL-ONE).** The first-match list puts GOLD before RULE. A backbone can therefore STAND while the precision-rule player P_h carries more of the step than the gold players do. Section 5 makes this case likely: P_h's marginal is 13.49 of 21.75 in the orders where it comes last. **Fill rule:** if φ_Pg + φ_Rg < Δ (point values) on any STANDS backbone, the GO or CONDITIONAL-ONE sentences are printed in the "part of" form below, verbatim. Otherwise the Section 7.8 forms are printed. The words added are at most 2 per sentence. The ledger re-run on these forms is recorded in FIXES.tsv row CC608-J03.
- Abstract head, GO: "gold content carries part of the label step on both backbones, also without the most verbose system;" (17 words)
- Abstract head, CONDITIONAL-ONE: "gold content carries part of the label step on the <b> only;" (13 words with the fill)
- Highlight 1, GO: "On XM3600 gold content carries part of the label-step change on both backbones" (78 characters)
- Highlight 1, CONDITIONAL-ONE: "On XM3600 gold content carries part of the label-step change on one backbone only" (81 characters)
- Contribution 1, GO: "; post hoc, gold content carries part of its label step on both backbones"
- Contribution 1, CONDITIONAL-ONE: "; post hoc, gold content carries part of its label step on the <b> only"
- Sec1, GO: "Post hoc, the gold's content carries part of the label step on both backbones, also without the most verbose system (Section 6.2)."
- Sec1, CONDITIONAL-ONE: "Post hoc, the gold's content carries part of the label step on the <b> only (Section 6.2)."
- Sec10, GO: "; post hoc, its gold content carries part of that step on both backbones"
- Sec10, CONDITIONAL-ONE: "; post hoc, its gold content carries part of that step on the <b> only"
- Verdict line, GO: "On both backbones the gold's content carries part of the label step" replaces "On both backbones the gold's content carries the label step". CONDITIONAL-ONE keeps its line.

**Shares clause (all verdicts except NO VERDICT; verdict line only, not paper text).** After the verdict line, one sentence for each backbone that is not NR: "Shares of the label step on the <b> (Δ = <Δ>): gold content <φ_Pg + φ_Rg>, scoring rule <φ_Ph>, vocabulary <φ_V>, pooling <φ_Ω> points." The investigator therefore always sees how much of the step each part carries.

**J04. The A3 provenance read moves to G1 (named deviation; overrules Section 4.1 "Before G0-REG", Section 11.1 and OPEN_ITEMS G-6 default).** This judge's brief bars opening result files, and `xm3600_full_verdict.json` is one, so the read did not run before G0-REG. The rule does not depend on what the read finds: A3 is compared with the 0b2b3aa5 key only, and no other file, key or scorer replaces it. Moving the read therefore changes no reading. It runs at G1, before any real-data step, as the one registered command of Section 4.1 ("Form of the provenance read"), under the G1 licence line. Its printed lines are committed in the G1 record `data/results/a_gonogo/g1/a3_provenance.txt`, and the G1 judge quotes them.

### 18.2 Items of OPEN_ITEMS ruled here

- **O-T (title):** fixed now: "Gold, Scoring Rule and the Verbosity Slope of Object Hallucination Metrics: A Registered Audit". Under NO-GO, the report title of Section 7.8 applies. The investigator rewrites all text later, and a title change at his rewrite is his.
- **O8 and O8′:** confirmed. The five players with one precedence (P_g before P_h; 60 orders, verified by enumeration: 24 with P_h last, 15 with V after both P_h and R_g, 40 with V before P_h and 20 after), the φ_V term, the go/no-go layer, the scope cut and the RANKS ordering inside one invocation make no reading of a term easier. The go/no-go layer only fixes, before any value, what the paper does with the readings.
- **G-2 (TRUNC-Q order): the default stands, and CON (ii) is kept.** Read alone, A-FAM clause A4-5 concerns truncated systems. But ruling CC-607 (ruling 7 and W2) accepted the TRUNC-Q label "first" partly because the C1+C2 design forbids any step that reads either TRUNC-Q source before `AF_TRUNCQ.json`. It also told the TRUNC-Q licence judge to confirm that "no C1+C2 step has read either TRUNC-Q source". Dropping CON (ii) would undo a premise of that ruling. The cost of keeping it is small: TRUNC-Q needs no GPU and runs on the laptop, and it waits for the same CORRECTIONS file. So this run waits for `AF_TRUNCQ.json` (judge-read and committed) or A-FAM's NOT_RUN record for TRUNC-Q.
- **G-3 (A7 keys):** confirmed by key names in `scripts/paperA/a1_system_robustness.py` (blob ef020729): families `XM3600` and `G2-B xm600`, columns `1 ref`, `5 refs` (first backbone only), `label gold`, and the fields `slope_full`, `loo`, `loo_min`, `loo_max`. For the first backbone, the label column's M is `oiv7_verified.M_total_vi_classes`, which the v3 evaluator sets to the all-references M (l.610). So x_s is the same in all three columns, as Section 4.3 (d) needs.
- **G-4 (round-3 method closure):** M2-N-05, M2-N-06, M2-N-07, M2-N-08 (1), M2-N-12 and M2-N-13 are each CLOSED against R_method r2 (l.110–171) and RESPONSE l.19–27. The joint operation of N-07 and N-13 was defective and is corrected by J01. **AU3-01** (R_audit r3 l.69: precedence, the added parse paths, the opened-files record) and **AU3-02** (l.70: the hash-only list bound to the call) are met by the text of Section 10.6. Whether the route's real opens stay inside the lists is decided by the T9 record at G1, which is authoritative.
- **G-1 (when the run may happen):** goes to the investigator (CC-608 "For the PI"). PI-1202m item 19 grants laptop label runs only "after both annotators finish". A judge cannot narrow it to "no rating server running", so the default of CON (i) stands.
- **O22 (untracked first-backbone scorer):** the handling of Sections 4.1 and 10.5 is accepted. The bytes on disk hash to 24356632…, equal to the pin in `scripts/n_f1/bracket.py` (c8bd21c, l.52). A separate evidence commit of the file is recommended (CC-608 N4). It is not part of this commit.
- **O12:** Faigle and Kern 1992 and Shorrocks 2013 stay "to verify". This ruling had no network.

### 18.3 Section 5 and Section 10.5 re-derived by the judge

- From the frozen paper text b04c771 (Table 4, Tables S7.2 and S7.8, Section 6.5): Δ = 19.32 − (−2.43) = 21.75 and 13.71 − (−6.39) = 20.10; P_h last = 19.32 − 5.83 = 13.49 and 13.71 − 1.97 = 11.74 (62.0% and 58.4%); c⁰ to lower bracket = 8.26 and 8.36; Δ without the zero-shot detailed run = 23.21 − 18.07 = 5.14 (the fit +10.52 < +18.07 < +23.21); span ln 4.29 − ln 1.08 = 1.38. All as printed in Section 5.
- Source hashes in the header (v3 SHA256SUMS d11e62fb, DESIGN baf1bd23, UML 2e57a3a4, OPEN_ITEMS 02167fb7, RESPONSE a64ec27f; R_audit r3 2cfee8d1, R_venue r3 131a6489) match the files, and the v3 SHA256SUMS checks clean.
- Section 10.5 at HEAD bbf49ee: all 28 tracked rows (blob and last commit) match `git ls-files -s` and `git log -1`. The sha256 of `git show HEAD:<path>` matches the pins bac3953a, c506bc77, 5d0134bf, 4796ed12, 68be2b7a, af77ffa0f82b and the matcher closure. The 16 untracked pins of the table match `scripts/n_f1/bracket.py` PINS (l.43–74). `git status` over 22 of the 28 tracked inputs shows no modification. `manuscript/journal_draft/number_manifest.tsv` is modified in the working tree, which is why Section 10.5 uses its committed blob through `git show HEAD:`. `xm600.tsv` is unmodified. Two untracked files sit beside the inputs and are not inputs: `data/results/a1_robustness/loo_triples.json` and `scripts/paperA/a1_loo_triples.py`.

### 18.4 Fill rules (NON-BLOCKING, applied before any value)

- **N2.** CONDITIONAL-OPEN highlight: under OPEN with NR, "(two backbones)" is printed as "(one backbone)". The form "XM3600 label step: what carries the slope change is not identified (one backbone)" has 81 characters.
- **N3.** NO-GO report: in "Twelve registered predictions failed (two of five on Crossmodal-3600).", the two counts are filled from the S4.0 ledger as it stands at writing (A-FAM may add failures).
- **N1.** Placement anchors: the anchors of Section 7.6 (the abstract's "Post hoc," clause, the LongCap-Arena cut, the sec1 and sec10 anchors) refer to text b04c771. If the paper text has changed by the time of writing, the writer places each item by the same priority rule on the current text and re-runs the ledger. No verdict, state, reason or sentence text changes.
