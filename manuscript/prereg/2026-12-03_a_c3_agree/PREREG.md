# Registration A-C3-AGREE: Paper A, agreement between two annotators, uncertainty of the human-verified gold, and the tipping value of every label-based verdict (C3)

- **Registration ID:** `2026-12-03_a_c3_agree` (folder `manuscript/prereg/2026-12-03_a_c3_agree/`). Every output in `data/results/a_c3/` carries `registration: "2026-12-03_a_c3_agree"` and the sha256 of this file.
- **Date:** text built 2026-12-03 from 01:33Z (`date -u`) by the registration judge CC-612 from the frozen design; 2026-12-03 in Vietnam time, which names the folder.
- **Source design.** C3 design v3b, frozen at `~/vsps_out/a_c3_design_v3b_frozen/` (35 files, `sha256sum -c` clean; DESIGN.md ace4986f…, UML.md 7f9d0931…, OPEN_ITEMS.md 4ac7c6d2…, RESPONSE.md bce3ed56…, R3_PROTOCOL.md 6a0789c7…, R3_PROTOCOL_en.md efaa20aa…), after expert panel rounds 1 and 2 (`~/vsps_out/panel/a_c3_r1/`, `a_c3_r2/`; round 2: 0 BLOCKING, 15 MAJOR, 24 MINOR, every finding answered in v3, RESPONSE.md). No round 3 ran (PI-1203a, OPS-1202ft); Section 21 rules on that.
- **Authority.** PI-1202k (LOG 2026-12-02T14:13:42Z: re-labelling by the investigator and one new annotator, to compare the agreement); PI-1202m (16:15:33Z: question-file items 18 (i)–(iii), the uses of the new labels, and 19, laptop label runs after both annotators finish, each a named exception to PI-1111j, no rating server running); INC-1202c (the re-labelling is design-informed from 14:32:40Z); PI-1203f (23:32:14Z: the second annotator is needed for C3 only); PI-1203h-goal (00:52:09Z, issue 1: independent annotators, inter-annotator agreement, uncertainty in human-verified gold); PI-1203i (00:56:41Z: the second annotator is sought after his label corrections); **OPS-1202gt (01:22:13Z, binding: agreement and the tipping values are the primary outputs; LEAN is exploratory)**; PI-1111j and OPS-1202dc (label runs on the laptop only, after the label CORRECTIONS file is closed).
- **Commit order.** This registration commit holds `PREREG.md`, `UML.md`, `SELFTEST_PLAN.md`, `OPEN_ITEMS.md`, `R3_PROTOCOL.md`, `R3_PROTOCOL_en.md` and `SHA256SUMS`, and it is made **before the new annotator's first session**. No code exists before it. Code, self-test records and the coverage level come at C1 and C2 (Part II Section 13). Each laptop invocation (A1, A2) comes after F3 and F4 under its own licence line.
- **Structure and precedence.** Part I (Sections R.1 to R.10) is the registration as ruled. Part II is the text of design v3b, kept with the edits listed in R.9. Section 21 is ruling CC-612. **Where they differ, Section 21 wins over Part I, and Part I wins over Part II.**
- **Tier.** XM3600-600 is development data that Paper A has already analysed; every C3 row carries "new labels on previously analysed images (development role)". **No registered verdict of Paper A changes.** No test set is read. The tier of each output is in R.2.
- **Status: registration text with ruling CC-612 written in (Section 21); nothing has run on any label.**

---

# Part I. The registration

## R.1 What this registration answers, and its primary outputs (OPS-1202gt)

Issue 1 of the investigator's goal (PI-1203h-goal) asks for independent annotators, inter-annotator agreement and the uncertainty of the human-verified gold. The full simulation of design v3b (Part II Section 18; the judge re-ran the chunk that holds the 0.52 SD lean at ρ = 0.3 with both arms drawn, byte-identical, and the two summary tables from all 24 chunks, byte-identical) gives the LEAN rule a power of 0.103 to 0.114 against a true named-class lean of 0.52 SD (both arms drawn; 0.069 to 0.122 given the original annotator's counts). A rule with that power cannot carry a confirmatory claim. The outputs are therefore ranked as follows, fixed before any new label is read.

| Rank | Output | What it is | Part II rows | Tier |
|---|---|---|---|---|
| **P1** | **Inter-annotator agreement** | Cohen's κ and Krippendorff's α (nominal; unit = one (image, class) question), raw agreement and PABAK, with image-bootstrap 95% intervals: the new annotator (R3) against the investigator's original answers (PI), and R3 against the re-labelling (PI2); per session and per question type (grid in R.3) | §7; D-C3d; κ-rule statistic | registered here; descriptive estimates, no verdict |
| **P2** | **Test-retest** | PI against PI2, on the same grid, with the same coefficients and intervals; the t_read split counts | §8; D-C3e | registered here; descriptive; design-informed (INC-1202c) |
| **P3** | **Uncertainty of the human-completed gold, propagated to the registered quantities, and the tipping value of each registered label-based verdict** | (a) H-C3b, the completed slope with R3's answers, and Δb_F; (b) the gold variants D-C3f and D-C3g; (c) the tipping values ε₀*_v of every registered label-based verdict, from the original answers only; (d) H-C3c, with its post hoc step 0, comparing the false-yes rate the hidden checks allow with H1a's tipping value; (e) D-C3i and D-C3j | §§3.1–3.4, 4, 5 items 3–6, 6, 9 | H-C3b and H-C3c latent part: registered (Holm family of §9); tipping values, H-C3c step 0 and D-C3j PI arm: **post hoc; no registered verdict changes**; D-C3f, D-C3g, Δb_F: registered, descriptive; D-C3i: exploratory |
| **E** | **E-C3a, the lean contrast (formerly H-C3a)** | Δ_N, Ψ^probit, Ψ^logit, the foil floor and the five readings of §3.5 and §4, unchanged | §3.3, §3.5, §4 row H-C3a, §11.2 | **exploratory**: its rule is fixed here and is not changed after any value is seen, but no reading of it is a confirmatory result; its power is printed beside every reading |

**Multiplicity.** The Holm family of Part II §9 is {H-C3b, H-C3c} and is unchanged: H-C3a was never in it. P1 and P2 are estimates with unadjusted 95% intervals, labelled "unadjusted"; they carry no p-value and no verdict word. E-C3a keeps its unadjusted one-sided bounds at α₁ = 0.025 and no supportive word.

## R.2 Tier of every result (replaces Part II Section 10 where they differ)

| Result | Tier | Label printed |
|---|---|---|
| P1 agreement (every cell of R.3, the headline pairs, the κ-rule statistic, specific agreement, per-class figures, AC1) | registered here; descriptive | "new labels on previously analysed images (development role); registered before the new annotator's first session" (or the variant of R.10 (d)) |
| P2 test-retest and the t_read split counts | registered here; descriptive | as P1, plus "after the results were known, by the same annotator; design-informed from [t_read]" |
| H-C3b, H-C3c latent part | registered (Holm family) | as P1 |
| Δb_F, D-C3f, D-C3g, D-C3h | registered here; descriptive | as P1 |
| Tipping values, H-C3c step 0, D-C3j PI arm | post hoc | "post hoc; registered verdicts unchanged" |
| Latent fits | registered secondary | as Part II §10 |
| D-C3i | exploratory | — |
| **E-C3a (H-C3a)** | **exploratory** | "exploratory; rule fixed before the new labels were read; power [0.10–0.11] against a lean of 0.52 SD" |
| Every PI2 row | descriptive | as Part II §10 |
| Rows from a session without its attestation or account on time | the row's tier, plus "post hoc" | as Part II §10 |
| Anything not named here | post hoc, if run | — |

## R.3 P1: the agreement grid (fixed before any new label is read)

**Pairs.** (PI, R3) and (PI2, R3) are the two P1 pairs; (PI, PI2) is P2 (R.4). The headline pair is (PI, R3) on the H-C3b question set (Part II §7, A2-05).

**Sessions.** base; top-up; and both pooled (images resampled within each session).

**Question types** (from the session key, read only by the pinned script):

| Type | Base session | Top-up session |
|---|---|---|
| H-C3b set = part-1 targets | 1,790 | its part-1 targets (count from the top-up key at A1) |
| part-2 targets | 2,100 | its part-2 targets, if any (count from the key) |
| controls, named present (np) | 200 | from the key |
| controls, named absent (an) | 143 | from the key |
| controls, unnamed absent (foils, au) | 100 | from the key |
| repeats (part 3) | 150 | from the key |
| all questions of the session | 4,483 | 1,755 |

The base counts are those of Part II §18; A1 checks each against the key and a mismatch is a fault (Part II §19). The top-up counts 43/48/31 and 50/46 printed in the paper are unsourced (AU-12) and are replaced by the key's counts.

**Which copy is the PI arm, per part.** The last line per question in: part 1 (targets and controls) the **scored copy** ba362466 (0 later part-1 lines exist: Part II §14 table P; paper §6.7.1); parts 2 and 3 the **final copy** d338896f; the top-up session the top-up copy c5f655a6. Full sha256 in R.7. R3 and PI2: the last line per question of their 444 copies made at F3 and F4. Practice answers never enter a figure.

**Category sets, per cell.** K3 = {Y, U, N} (A merged into U) is the set of every cell; K2 = {Y, N} on doubly settled questions is printed beside it; K4 = {Y, N, U, A} tables with their κ and α go to S11. Plan item 3 (RELABEL_PLAN 81be8e9e) fixes no category merge (OPS-1202gv), so K3 holds for the (PI2, R3) rows as well.

**What each cell prints.** n answered by both; n answered by one only; raw agreement; Cohen's κ; Krippendorff's α (nominal); PABAK; Gwet's AC1 in S11; 95% percentile intervals for κ and α from the image bootstrap of Part II §7 and §18 (B = 2,000 multinomial image weights, `default_rng(0)`, over the sorted image ids of the session). In a replicate every count is weighted by its image's weight, and n in α is the weighted total of pairable values (a real number). The degenerate-replicate rule of §7 applies. A cell with fewer than 20 questions answered by both prints counts only.

**Which use each cell needs.** Item 18 (ii) names "each person's answers on the hidden check questions, compared with Open Images **and with each other**". So every cell of the control types (`ctrl_np`, `ctrl_an`, `ctrl_au`), for P1 and P2 alike, needs use (ii); the target, repeat and H-C3b cells need use (i) only. The `all` cells include controls and need use (ii); if use (ii) is withdrawn before A1, the control cells print "not computed (use withdrawn)" and the `all` cells are computed without controls and say so. The A1 licence line names uses (i) and (ii).

**Fixed wording.** No C3 text attaches an evaluative word to κ or α ("poor", "fair", "moderate", "substantial", "good", "high", "low", "acceptable", "reliable" or the like), and no published threshold table is applied; the figures are printed with their intervals in the fixed sentences of Part II §11.5. Where one answer holds more than 0.90 of the pooled answers of a cell, that cell's sentence adds: "one answer dominates these questions, so κ and α are low-informative here; raw agreement and PABAK are beside them."

**Order.** Plan item 3's rows (PI2 against R3, per session and label class) are computed first, as the plan fixes; the order of printing is that of Part II §7.

## R.4 P2: test-retest, PI against PI2

- The grid, coefficients, intervals and rules of R.3, with (PI, PI2) as the pair. PI2's copy is the last line per question of its 444 copy at F3.
- Beside it: the counts of answers that moved, by K3 cell (from Y to N, from N to Y, to and from U), per question type; the control types need use (ii), as in R.3.
- The t_read split: n_before and n_after as Part II §8 defines; no figure for the "before" part alone.
- Every P2 row carries "after the results were known, by the same annotator; design-informed from [t_read]". It is never read as a measure of the original labels' reliability.
- Main text: one sentence, item (g) of Part II §20 (fixed form in §11.5). S11: the long form and the full grid.

## R.5 P3: what is propagated, and how

Unchanged from Part II: the completed slope under R3's answers (H-C3b) and its paired move Δb_F on the registered streams (§4, §5 item 3); the gold variants (D-C3g: R3 only, intersection, union, the latent posterior at ν_Z = 0 and at ν_floor); R3's answers on the reference-named pairs the original answers completed absent (D-C3f); the tipping values of every registered label-based verdict of §6.1, from the original answers only, with the (0, 0) reproduction check of §6.4 as a fault condition; H-C3c with its post hoc step 0 and its latent comparison at the dependence floor (§3.4, §4, §6.2); D-C3i and D-C3j. The Holm family and branches of §9 are unchanged.

## R.6 E-C3a (formerly H-C3a): exploratory

- The rule of Part II §3.5 and the readings of §4 are kept word for word: NEW ANNOTATOR HIGHER, LEAN, NOT SEPARATED (floor), NOT SEPARATED, NO DIFFERENCE DETECTED, read in that order on unadjusted one-sided bounds at α₁ = 0.025.
- **Operating characteristics, printed beside every reading** (Part II §18, both arms drawn over ρ ∈ {0, 0.3, 0.5}): power 0.103 to 0.114 against a 0.52 SD lean on both named cells; 0.255 to 0.318 against a lean on named-absent items only; 0.029 to 0.051 against a 0.30 SD lean; false LEAN at most 0.014 under lower discrimination and at most 0.031 under strictness, leniency or a change in unsure.
- An adverse reading is not hidden by the demotion: LEAN keeps its places of Part II §20 (abstract, highlights, §1 contribution 3, §9.1), each clause marked "(exploratory)". NO DIFFERENCE DETECTED is never read as absence of a lean.
- The code name in the result file stays `H-C3a` for traceability; paper text uses neither code.

## R.7 Table P with full sha256 (closes the blanks of Part II §14)

| Row(s) | File role | sha256 | Source |
|---|---|---|---|
| part-1 rows (P1, P2, H-C3b/H-C3c author arm, tipping of H1, H2b, H2d, H3, κ-rule statistic, E-C3a) | original base answers, scored copy | ba362466ebd9c50918076dcf5865fbac9c5cd6482288f4251fa1f76e0f2718b4 | PIN-1112-a-cert-RESULT; LIC-1202a; LIC-1202c |
| part-2 and part-3 rows; part-2 tipping | original base answers, final copy | d338896f4c0c4bf6edd038b927ca4e0bab4149fd311f420508c1903f90c6a473 | LIC-1202a; LIC-1202c |
| every base row | base key | a2cef89475675b66867577d399d7050ccf2925abc7a0b04f9572718a85a1c73a | OPS-1111al; LIC-1202c |
| top-up rows | original top-up answers (1,759 lines) | c5f655a6d1c4651946560c34c301ddc1804b8ac572da9b5f8695de234b7adbe1 | OPS-1128gr (LC7 session end) |
| top-up rows | top-up key | 4ef0d880458112a78bc0c380c6195a91f5e581eb3781046d2dab655f2cf7389a | PIN-1112-a-e3-topup1 |
| κ-rule statistic | 150 overlap images, committed `manuscript/prereg/2026-11-11_xm600_gold_completion/overlap_images.txt` | 4f9719667c8a9294dc8cadc9565a048b9b7008ee0c1ecb924317550ba5278273 | OPS-1111al (prefix); sha256 of the committed file, CC-612 |
| (0, 0) check | `data/results/a_cert/score/A_CERT_RESULT.json` | 7492a16c692d3fd5ed28c4b8eaeab91766544ec5bd4ebe307a48537469d80957 | PIN-1112-a-cert-RESULT; commit 03ba1a2 |
| (0, 0) check | `data/results/a_cert/freeze/FREEZE.json` | c51ea7dc85d13b2f9827732f38218d41f26d877b06427bae02417e50482c3ae2 | PIN-1112-a-cert-RESULT; commit 8377e96 |
| (0, 0) check | `data/results/a_cert_part2/A_CERT_PART2_RESULT.json` | f8f236f21ed99af5f2aae491d5251911152b25c0737b6a0daa02fb9672fe2e2d | LIC-1202c; commit 2fa8bf6 |
| (0, 0) check; part-2 tipping | `data/results/a_cert_part2/FREEZE_PART2.json` | e7185fca72852fda59fc5491c14913db0a6c4404aa69db562b52ba1cd95269ad | OPS-1202ba; commit a81a8e7 |
| registered functions | `scripts/a_cert/a_cert.py` | 2e872588baf6109fad20111aecd25e2504fd0096f9033a95649027a2eed46cf4 | PIN-1112-a-cert-RESULT |
| re-labelling plan | `RELABEL_PLAN_2026-12-02.md` | 81be8e9e2bb424dcb204ff4967c5cb03b2c0ef8dc2baab8c64b43066f481f078 | OPS-1202eu |
| PI2 snapshot (not an input) | base re-labelling file at 16:09:55Z, 1,073 lines | 3ac46bda224050e1210862c7bbaca77be5fd4c09d7259d4bcb4774ebcd652dc8 | OPS-1202fh |
| new labels | PI2 and R3 files of both relabel folders | at F3 and F4 | LOG |
| R3 session protocol | `R3_PROTOCOL.md`, `R3_PROTOCOL_en.md` of this folder | see this folder's `SHA256SUMS` (byte-identical to the design v3b files) | the P0 OPS line cites these values |
| rating code | `tools/obj_rater/server.py`, `rater.html` | e3beb9363eba8b992efc7a2e00b3e0f721e6de8ddec4b50e18cda44c1e46c00c, 84a9078782dc170376c31e45bf7c277e6c58c4090afd3d347109bdd0677e1da2 | OPS-1111al |
| authority (recorded, **not pinned**) | the question file `CHO_THAY_QUYET_HIEN_TAI.md` | 17cd80ed… (16:10:11Z, recorded by panel round 2; bytes not held); 416f059c… (17:08:00Z; bytes not held); 585db762ac51cfa5c4f02ed67adaabfe2cca1cab3da062d374cbf52681560bb3 (mtime 2026-12-02T20:24:39Z, on disk at CC-612) | Section 21 ruling 3 |

F1 checks every pinned row by sha only and stops on any mismatch. The A-FAM never-list and refuse list are copied by sha from the committed A-FAM registration JSON `manuscript/prereg/2026-12-02_a_fam/A_FAM_REG.json`, 6ec2d026959f54c572d5bc21973d3675a401a778173e2009110a1b73ce9dba51 (commit bbf49ee, OPS-1202fq), with the C3 additions of Part II §14.

## R.8 Output files and keys (schema `vsps.a_c3.v1`; closes Part II §19)

Every key below exists in the output whatever the outcome; a value not computed holds `null` with a `reason`. Each paper number maps to `file::key` in `paper_map` (A-FAM form).

**Both files:** `schema`, `registration`, `registration_sha256`, `code_sha256`, `inputs` (role → sha256, table P), `licence_line`, `load`, `file_open_log`, `started_utc`, `ended_utc`.

**`C3_ITEM3.json` (A1, P1 and P2):**
- `agreement.<pair>.<session>.<qtype>.<cat>` (control types and `all`: use (ii), R.3) with `n_both`, `n_one_only`, `raw`, `kappa`, `kappa_ci`, `alpha`, `alpha_ci`, `pabak`, `ac1`, `degenerate_share_kappa`, `degenerate_share_alpha`, `dominant_share`, `dominant_clause` (bool); pair ∈ {`PI_R3`, `PI2_R3`, `PI_PI2`}; session ∈ {`base`, `topup`, `both`}; qtype ∈ {`hc3b_set`, `p2_target`, `ctrl_np`, `ctrl_an`, `ctrl_au`, `repeat`, `all`}; cat ∈ {`K3`, `K2`, `K4`}.
- `headline.PI_R3`, `headline.PI2_R3`: pointers to `agreement.<pair>.base.hc3b_set.K3`.
- `plan_item3.<session>.<label_class>`: κ, α, raw (PI2 against R3), with the category set used.
- `kappa_rule`: `kappa`, `kappa_ci`, `alpha`, `alpha_ci`, `raw`, `pabak`, `n`, `would_have` ∈ {`kept`, `sensitivity_only`}.
- `specific_agreement.<pair>.<session>`: `positive`, `negative`.
- `per_class.<pair>.<class>`: κ and α (K3), only for classes with ≥ 20 doubly settled questions.
- `shares.<annotator>.<session>`: Y, N, U, A shares.
- `retest_moves.<session>.<qtype>`: counts Y→N, N→Y, to U, from U.
- `t_read`: `t_read`, `n_before`, `n_after`, `J_PI2`.
- `r3_repeat_consistency`, `counts_vs_key` (each count with the key's value), `completion` (J, k lines, per file).

**`C3_RESULT.json` (A2, P3 and E):**
- `repro_00`: `json_match`, `table_match`, `mismatches`.
- `tipping.<verdict>.<eps1_point>`: `baseline`, `registered`, `eps0_pt`, `eps0_ci`, `bracket`, `later_changes`, `exit_direction`, `clipping_share`, `beyond_feasible`; `ceiling.<family>`; `eps0_star_H1a`; `frontier` (S11).
- `hc3c`: `step0` (`rbar`, `eps0_star`, `eps_bar`, `reading`), `latent` (`eps0_hat_floor`, `ub_holm_floor`, `eps0_hat_0`, `ub_0`, `nu_star`, `gof_p_floor`, `gof_p_0`, `nonconv_share`, `coverage_level`, `coverage_by_truth`), `i2_rows`, `collapse_2x2`, `route_diff`, `common_rate_only` (bool), `reading`.
- `hc3b.<backbone>`: `b_F`, `ends`, `holm_lb`, `reading`; `holm`: `branch`, `k`, `p`.
- `delta_bF.<backbone>`: `point`, `ci`.
- `variants` (D-C3g), `r3_on_ref_named_absent` (D-C3f), `construct` (D-C3h), `naming_source` (§5 item 6), `differential_surface` (D-C3i), `pba` (D-C3j).
- `e_c3a` (code name `H-C3a`): `delta_N`, `delta_N_ci`, `psi_probit_lb`, `psi_logit_lb`, `lambda_probit`, `lambda_logit`, `foil_floor`, `mcnemar`, `no_rate_np`, `reading`, `power_note`.

**Placeholders of Part II §11 → keys.** [κ] [α] [x] [y] [CI] of the agreement sentences → `agreement.<pair>.base.hc3b_set.K3.{kappa, alpha, raw, pabak, *_ci}`; the test-retest [x] [κ] [α] [y] [a] [b] → `agreement.PI_PI2.*` and `retest_moves`; [t_read] [n_after] [J_PI2] → `t_read`; [k] [J] → `completion`; [m] [S] → the session record of the LOG (attestations); [b_F] [bound] [Δb_F] → `hc3b`, `delta_bF`; [ε₀*] [r̄] [ε̄] [ε̂₀] [ν*_Z] [p] [c] → `hc3c`; [ε̄₀] → `tipping.ceiling`; [Δ_N] [Ψ] [n] → `e_c3a`; [commit date] [id] → the git record of this registration. The G1 code judge checks that every placeholder has its key.

## R.9 Edits to the design text (Part II), listed

1. Header, §4 (H-C3a row, family line), §10 (H-C3a row), §11.2 (each LEAN, NOT SEPARATED and NO DIFFERENCE form marked exploratory where it has room), §20 (LEAN row): H-C3a is exploratory (OPS-1202gt).
2. §4: D-C3d is P1, D-C3e is P2, T-tip and Δb_F are P3.
3. §11.1: a variant for the expected case, registration before the new annotator's first session (Section 21, J06).
4. §7: the agreement figures on control questions are use (ii) (item 18 (ii), "và với nhau"), not use (i).
5. §11.5: the test-retest sentence gains α and intervals and a short main-text form; §20 gains item (g), and the margin falls from 60 to 40 so that caps + margin stay ≤ 550.
6. §13 G1 row and §14 table P: point to R.7; the A-FAM JSON is committed (bbf49ee).
7. §0a: the reading of item 18 is ruled in Section 21 (ruling 2).
8. §20 word-gate command: the gate is re-run on this file with item (g) (Section 21, N4).

No rule, threshold, grid, seed, reading or fixed sentence of Part II changes except as listed here and in Section 21.

## R.10 Custody and run conditions (summary; Part II §§12–14 and `R3_PROTOCOL.md` govern)

- (a) **Labels stay on the laptop.** Every label, key, assignment, role file, reference, Open Images status and stored caption set stays on the laptop. Only synthetic tests run on the investigator's PC or a rented host, from the named allowlist, with the never-list refused.
- (b) **One rating server at a time.** Before every R3 session the coordinator runs the one-server check of `R3_PROTOCOL.md` §11 (nothing listening on 8790–8793; then exactly one `tools/obj_rater/server.py` with `--annotator R3 --port 8792` and the relabel folder; `~/.bashrc` without a rating-server autostart; the re-labelling file's `wc -l` and sha256 before and after, unchanged). The same check runs in reverse before every PI2 session. The PI2 page is never open while R3 works. The coordinator also records the full `ss -ltnp` listing at each start; other local pages (the dashboard, the label console) carry no label value but must not be open in the browser R3 uses (protocol §5 step 5).
- (c) **R3 is blind to the study and to the PI's labels.** R3 receives only the invitation, the written guideline and the messages L1–L7 of the protocol. The rating server serves only the file of the annotator it was started for (`server.py`: `files` keyed by `--annotator`; `/state/*` returns that file only), so R3's page cannot show PI or PI2 answers. The served question fields are `qid` (a hash of seed, part, image and class), the class name and the Open Images hint; `role`, `bucket` and `named_by` exist only in the key, and the questions of a screen are shuffled (`build_assignment.py`, `build_topup.py`; T2, Section 21). Part 3 is visible as its own part; this is disclosed.
- (d) **The PI does not read R3's answers until both F3 and F4.** Anyone else reads only line counts and sha256 until then. If R3's answer file exists with any line at F0, the disclosure and tier take the variant of Part II §12; if it is absent or empty (the expected case), the disclosure says "registered before the new annotator's first session".
- (e) **Old label files are never written.** `labels_PI*` and `labels_R2*` keep their sha256, checked at F1 and F4; `labels_R2*` is never read.
- (f) **Label computations** (A1, A2) run on the laptop only, each as a named exception to PI-1111j citing "PI-1202m, CHO_THAY item 19", one invocation each, after F3 and F4 and the CORRECTIONS closure, with no rating server open and nothing listening on 8790–8793.
- (g) **Nothing from the study reaches an annotator.** No C3 output exists before F4; no output, design, panel file or this registration is sent to the investigator before F3 and F4, except OPEN_ITEMS Part A and `R3_PROTOCOL.md`, which name no control quantity (INC-1202c).

---

# Part II. Design v3b text, as registered (edits of R.9 applied; Part I and Section 21 govern)

**Design title (v3b):** C3 design v3: annotator error on XM3600-600 with two annotators, and the tipping value of every label-based verdict (Paper A)

- **Written:** design v3 on 2026-12-02 from 17:48Z; this closing pass, **v3b**, on 2026-12-03 from 00:53Z to the time of `SHA256SUMS` (`date -u`), in `~/vsps_out/a_c3_design_v3b/`. It was not a registration; under ruling CC-612 it is Part II of registration `2026-12-03_a_c3_agree` (Part I and Section 21 govern).
- **Status of review, stated plainly.** Panel rounds 1 and 2 ran (round 2 on v2: 0 BLOCKING, 15 MAJOR, 24 MINOR). v3 answers every round-2 finding (`RESPONSE.md`). **No round 3 ran:** the coordinator made v3b the closing pass before a registration judge (Section 13, G0). G0's condition, "no BLOCKING or MAJOR objection", has therefore not been shown by a panel on v3 or v3b; the registration judge sees this sentence.
- **What v3b adds to v3** (the v3 writer was stopped while its power simulation was still running, DEVIATION-1202h):
  - the H-C3a simulation rerun in full: 1,000 data sets × B = 400 in every one of the six grids (ρ ∈ {0, 0.3, 0.5}, both arms drawn and given the author's counts), with the reviewer's candidate rule computed on the same data sets (Section 18). Every H-C3a simulation figure of v3 rules is from these files; figures of v1 and v2 rules, H-C3b and H-C3c come from the frozen v2 JSONs or the round-2 reviews, as each says;
  - Krippendorff's α (nominal; unit = one question, an (image, class) pair) beside every Cohen's κ, with image-bootstrap intervals, and the category set of every agreement figure fixed (Section 7);
  - a map from issue 1 of the investigator's goal to the parts of this design that answer it (below).
- **Nothing has run on any label.** The only computations are synthetic simulations (`sim/power_sim_v3.py`, `sim/lean_*.json`, `sim/table_v3.md`), which read no input file.
- **Issue 1 of the investigator's goal, and where this design answers it.**
  - *Independent annotators:* one new annotator, told nothing about the study, labels the same questions under a protocol fixed on the LOG before the first session (`R3_PROTOCOL.md`; Sections 3.3, 14). The investigator's re-labelling is never treated as independent (Section 8).
  - *Inter-annotator agreement suited to the labelling unit:* the unit is the question, an (image, lexicon class) pair with a nominal answer; Cohen's κ and Krippendorff's α (nominal) are printed side by side on the same questions and categories, with intervals that resample images, because the questions of one image are not independent (Section 7).
  - *Uncertainty in the human-verified gold:* the completed slope under the new annotator's completion (H-C3b, Δb_F), the gold variants (D-C3g), the error rates estimated from the hidden checks with their bounds (H-C3c, Section 3.4), and the error rate at which each registered verdict would change (Section 6).
- **What changed from v2:** every finding of panel round 2 (`~/vsps_out/panel/a_c3_r2/`: R_method 0/6/11, its header saying 10; R_audit 0/5/7; R_venue 0/4/6) and every round-1 finding a round-2 reviewer marked "partly closed" has one row in `RESPONSE.md`, with the action and where in v3 it is.
- **The main changes:**
  - **H-C3a (N1, N2).** LEAN now needs the location–scale-invariant contrast Ψ on both links and a foil floor, in place of Λ (Section 3.5). Under a new annotator who discriminates less (latent SD 1.3 or 1.5 times the original annotator's, with or without strictness), the rule reads LEAN in at most 0.014 of simulated data sets (both arms drawn; 0.012 given the author's counts), against 0.103 to 0.114 under a true naming lean of 0.52 SD (0.069 to 0.122 given the author's counts). Under every location–scale scenario tried (strictness up to 1.0 SD on both links, leniency, a uniform change in unsure, discrimination, 15% truly present items), it reads LEAN in at most 0.031 (both arms drawn; 0.033 given the author's counts; Section 18). v2's rule read LEAN in up to 0.262 under lower discrimination and 0.172 under a strictness of 1.0 SD (both arms drawn).
  - **H-C3c (N3–N6).** PASS is read at a registered dependence floor; a rejected fit, non-converged replicates and coverage below a registered target each have a fixed consequence; the tipping value, its ε₁ and the off-grid case are fixed; SETTLED and PASS name the common-rate assumption (Sections 3.4, 4, 6.2, 11).
  - **Authority and exposure (A2-01, A2-02).** PI-1202m grants uses (i)–(iii) and the laptop runs; INC-1202c makes the re-labelling design-informed from 2026-12-02T14:32:40Z (Sections 0a, 8).
  - **The new annotator's session protocol (A2-03, A2-04, A2-11)** is a separate file, `R3_PROTOCOL.md` (Vietnamese, for the investigator) with `R3_PROTOCOL_en.md` (English). It takes force from its own LOG line, before the new annotator's page first opens, independent of G1 (Section 14).
  - **Paper text (N-01 to N-04).** Every main-text sentence has a short form with its word count, and the counts close under the 550-word gate (Sections 11, 20).
- **Critical path:** `R3_PROTOCOL.md` must be on the LOG before the new annotator's first session; the registration made from this design must be judged before the new annotator's file is complete (Section 12).

## 0a. Authority, and what each use of the new labels needs

**Three records, cited separately.**
- **PI-1202k** (LOG, 2026-12-02T14:13:42Z), the investigator's words, verbatim: "Gửi lại tôi web gán nhãn, tôi cần gán nhãn lại thật kỹ và tôi cũng sẽ nhờ thêm 1 người gán nhãn để so sánh kết quả độ đồng thuận." In English: "send me the labelling page again; I need to re-label very carefully, and I will also ask one more person to label, to compare the agreement." His stated purpose is **to compare the agreement**.
- **OPS-1202eu** (the same minute), the coordinator's re-labelling plan `~/vsps_labels/RELABEL_PLAN_2026-12-02.md`, sha256 `81be8e9e2bb424dcb204ff4967c5cb03b2c0ef8dc2baab8c64b43066f481f078`. Its items are the **coordinator's rules**, not the investigator's words. In this design, "plan item k (coordinator's rule)" always means that file.
- **PI-1202m** (LOG, 2026-12-02T16:15:33Z), the investigator's words, verbatim: "thực hiện theo khuyến nghị." ("follow the recommendations"). The LOG reads it under the PI-1202i boundary (it answers every open decision that carried a recommendation, not fact questions nor items whose text asks for his separate word) and records as APPLIED "CHO_THAY items 18 (i)-(iii) … and 19".

**The two items he answered**, in the question file `/mnt/d/vsps_papers/CHO_THAY_QUYET_HIEN_TAI.md`, quoted verbatim:
- Item 18: "**Dùng nhãn mới vào việc gì.** Lời thầy hiện chỉ nói "so sánh độ đồng thuận". Thầy chọn theo số: (i) chỉ tính độ đồng thuận: đã được phép; (ii) so câu trả lời của mỗi người ở các câu hỏi kiểm tra ẩn với Open Images và với nhau; (iii) dùng câu trả lời mới để hoàn thiện nhãn chuẩn, chỉ in như một phân tích độ nhạy cạnh các kết quả đã đăng ký. Khuyến nghị: (i), (ii) và (iii). Mặc định: chỉ (i)." In English: "What the new labels are used for. Your words so far say only 'compare the agreement'. Choose by number: (i) agreement only: already allowed; (ii) compare each person's answers on the hidden check questions with Open Images and with each other; (iii) use the new answers to complete the reference labels, printed only as a sensitivity analysis beside the registered results. Recommendation: (i), (ii) and (iii). Default: (i) only."
- Item 19: "**Chạy trên laptop các phép tính có đọc nhãn** sau khi cả hai người gán xong: mỗi lần chạy là một ngoại lệ có tên của quy tắc PI-1111j, và lúc chạy không có trang gán nhãn nào mở. Khuyến nghị: có. Mặc định: không chạy." In English: "Runs on the laptop of computations that read labels, after both annotators have finished: each run is a named exception to rule PI-1111j, and no labelling page is open during the run. Recommendation: yes. Default: no run."

**Which bytes he saw.** The file is edited in place.
- Panel round 2 recorded the file at sha256 `17cd80ed82152b7dbb2c7f88afd0e3dcd7d12b3f7fa548c09eaa6e3c80f1f1c7`, mtime 2026-12-02 16:10:11Z, which is 5 min 22 s before his answer. That is the version in front of him at 16:15:33Z.
- This writer read the file at 17:25Z: sha256 `416f059cb37879a83608471b45e060d435667cacbc52c942a9bdd084de9d07b2`, mtime 17:08:00Z. Items 20–22 were added below item 19 after his answer. The quotes above are from this later version.
- Neither hash is pinned on the LOG, and no copy of the 17cd80ed bytes is known. So "items 18 and 19 read at 16:15:33Z as quoted" rests on the later bytes and on trust. OPEN_ITEMS T12 asks the coordinator to pin both hashes now and to keep a hashed copy of every later revision of that file.
- The heading of items 17–19 reads "Bổ sung lúc 23:30" (16:30Z), after his answer; the mtime 16:10:11Z and OPS-1202fh (16:09:55Z, "Fact question to the PI added") show the items existed before it. The heading is a mislabel for 23:10 (T12).

**The form of the grant, and its one weak point.**
- The form is the one PI-1202i → LIC-1202g already used (CHO_THAY item 10): a numbered item with a printed recommendation and default, answered by "follow the recommendations".
- Item 18's text asks him to "choose by number". The PI-1202i boundary excludes "items whose text asks for his separate word", and uses (ii) and (iii) lift the no-new-gold rule, which admits only an explicit yes (PI-1201a). The reading is defensible but not beyond doubt.
- **So the next neutral message asks one numbered confirmation: "18: (i), (ii), (iii): có?"** (OPEN_ITEMS Q3). The registration cites PI-1202m with that answer. If no answer arrives before G1, the (ii) and (iii) rows of the registration carry "authority: PI-1202m reading; the item asked for a choice by number", and the G1 judge rules on that in so many words. **Ruled in Section 21, ruling 2.**

**What counts as his word for a use (replaces v2's rule).**
- A general answer from him to **numbered items that were put to him with a printed recommendation** counts for those items (PI-1202i, PI-1202m).
- A judge ruling, a coordinator default, or a general answer to an item **not shown to him** never widens a use (PI-1201a: a recommendation never lifts a PI rule without his explicit words).

**Uses of the new labels**, with the words of item 18:
- **(i) Agreement** ("chỉ tính độ đồng thuận", agreement only). Agreement figures between any two of the label sets: the original answers, the re-labelling and the new annotator. The κ-rule statistic and the original-against-new agreement are agreement figures and come under (i). No label is used as gold. Covered by PI-1202k and item 18 (i).
- **(ii) Hidden-check answers.** Each annotator's answers on the hidden check questions, compared with Open Images and with each other's. Granted by PI-1202m, item 18 (ii); confirmation asked.
- **(iii) Gold completion** ("câu trả lời mới", the new answers). The new annotator's answers used in place of the original answers to complete the gold, printed only as a sensitivity analysis beside the registered results. "The new answers" covers the re-labelling as well, which enters S11 only. Granted by PI-1202m, item 18 (iii); confirmation asked.

**Every computation that reads a label file runs on the laptop**, as a named exception to PI-1111j under **PI-1202m, CHO_THAY item 19**: one invocation each, after both annotators have finished, with no rating server running and nothing listening on 8790–8793. Each licence line cites "PI-1202m, CHO_THAY item 19". The precedents are LIC-1202a, LIC-1202b and LIC-1202c. "Finished" is never stretched to "the deadline has passed" (Section 12; OPEN_ITEMS Q1).

## 0. Inputs, and what was not opened

**Read.**
- Panel round 2, in full: `R_method.md`, `R_audit.md`, `R_venue.md` and `BRIEF_COMMON.md` (`~/vsps_out/panel/a_c3_r2/`).
- The v2 folder `~/vsps_out/a_c3_design_v2_frozen/`, in full, after `sha256sum -c` gave OK on all 11 files: DESIGN.md, UML.md, OPEN_ITEMS.md, RESPONSE.md and `sim/power_sim_v2.py`; the rows of the v2 lean JSONs that the round-2 tables cite.
- LOG (`.session_backup/2026-10-13/decisions/LOG.md`), by greps of that one file and its tail from line 3930: PI-1202i, PI-1202k, PI-1202m with INC-1202c (one line), OPS-1202eu, OPS-1202ev, OPS-1202fd to OPS-1202fp, LIC-1202g, DEVIATION-1202f, CC-353, CC-607, and the lines that pin 7492a16c, c51ea7dc and e7185fca. No R3 session appears on the LOG up to OPS-1202fp (17:21:27Z).
- `git log` of the two A-CERT result paths, to name their commits (table P).
- `tools/obj_rater/server.py`, its `add_argument` and bind lines only (code), to write the exact server command of `R3_PROTOCOL.md`.
- **Outside the named inputs, disclosed:** `/mnt/d/vsps_papers/CHO_THAY_QUYET_HIEN_TAI.md`, lines 1–85 (items 1–22), with its sha256 and mtime. A2-01 asks for items 18 and 19 verbatim, and those cannot be quoted without the file. It is a question file to the investigator, not a label file. The round-2 auditor's narrower read of the same file is DEVIATION-1202f; this read is wider (it also covers items 1–10 and 20–22).

**Not opened.** No label, key, assignment, practice, result, freeze or test file was opened, no file in `~/vsps_labels/` was opened or listed, and no caption or reference text was read. No network was used and no ssh was run. Python ran as `python3 -I -B`. Nothing was written outside `~/vsps_out/a_c3_design_v3/`. No rating server was started, stopped or queried.

**Commands and slips, disclosed.**
- Every simulation ran under `timeout 295`, up to four processes at once, at load averages of 5.1 to 7.8 recorded on the 4-core laptop while other agents and possibly the re-labelling page were in use.
- These ran outside `timeout`: `mkdir -p` and `ls` of this folder; `cp` of the three v2 documents as the base of v3; `chmod 644` of those copies; `date -u` (three times); `nproc`; `cat /proc/loadavg` (twice); `cat SHA256SUMS` of the v2 folder; the `python3 -I -B power_sim_v3.py list` calls that fed scenario names to the timed runs; one `python3 -I -B -c` that printed a trial row; `rm -f` of this writer's own trial outputs (`_t.json` and a first set of six unconditional JSONs, rerun after two comparison rules were added).
- Also outside `timeout`: the heredoc that wrote `sim/word_gate.py`; `cmp` of a rerun check (one chunk rerun into this folder, byte-identical, then removed with `rm -f`); `ls`, `grep`, `sed`, `tail` and `sha256sum` of this folder's own files.
- Read-tool reads of the saved outputs of earlier commands and of v2 `DESIGN.md` cannot carry a `timeout`.
- None of these read a forbidden file.

**The closing pass v3b (2026-12-03), disclosed separately.**
- **Read in full:** this folder as the v3 writer left it (DESIGN.md, RESPONSE.md, UML.md, `sim/power_sim_v3.py`, `sim/word_gate.py`), the round-2 reviews `R_method.md`, `R_audit.md`, `R_venue.md` and `BRIEF_COMMON.md`, `R3_PROTOCOL_en.md` and OPEN_ITEMS.md. Read in part: greps of `R3_PROTOCOL.md`, which `cmp` shows unchanged from v3. The v2 folder `~/vsps_out/a_c3_design_v2_frozen/` was checked with `sha256sum -c` (all OK) and **not opened otherwise**, although the brief asked for it to be read: v3 had been written from it in full, and this pass changes no rule taken from it. Its figures quoted here are carried from v3 unchecked.
- **Not opened:** no label, key, assignment, practice, result, freeze or test file; nothing in `~/vsps_labels/`; no LOG line beyond what v3 already quotes; no network, no ssh, no rating server. Nothing was written outside `~/vsps_out/a_c3_design_v3b/`, and nothing under /tmp or /dev/shm.
- **Copy.** `cp -a` of the v3 folder (under `timeout 60`). In the copy, the v3 writer's set-aside first runs (`old_runs_tmp/`) and its three partial chunks of the stopped rerun (`sim/lean_rho0.3_cond0_p{1,2,3}.json`) were removed; the v3 folder keeps them unchanged. `R3_PROTOCOL.md`, `R3_PROTOCOL_en.md` and OPEN_ITEMS.md Part A are byte-identical to v3 (they are investigator-facing).
- **Runs** (synthetic only, `python3 -I -B`, each under `timeout 300`): `power_sim_v3.py demo` (ok); two timing trials (50 and 200 data sets, outputs removed); then 24 chunks, `lean RHO COND 1000 400 lean_rho{RHO}_cond{COND}_p{1..4}.json` with seven scenarios each, four processes at once, all exit 0, from 00:54:37Z to 01:09:31Z at load averages of 1.0 to 4.3; then `table` into `sim/table_v3.md` and `sim/maxima_v3b.py` into `sim/maxima_v3b.md`, each reproduced byte for byte by a second run (`cmp`); then summary scripts that read only these JSON files. Every row holds 1,000 data sets.
- **Reproduction.** The 54 rows at ρ = 0.3 (both arms) are identical, on the five rules the v3 writer's first runs held and on every reading, to those runs in `~/vsps_out/a_c3_design_v3/old_runs_tmp/`: the seeds are per scenario, so chunking and the added candidate rule change no row.
- **Outside `timeout`:** `rm`, `chmod`, `ls`, `find`, `wc`, `head`, `cat`, `date -u`, `cat /proc/loadavg`, `nproc`, `grep`, `sed`, `cmp` and `sha256sum` of this folder's, the v3 folder's and the round-2 panel folder's files; two `python3 -I -B -c` reads of the simulation JSON files; Read-tool reads.

---

## 1. Notation (defined before use; concrete values only in Section 18)

**Renamed to avoid clashes with the paper (m1).** The paper uses φ₁ and φ₂ in H2b and H3, D for H2d's AUC difference, and D for H3's X − f̂₀. In this design:
- the error rates are ε₀ (false yes) and ε₁ (miss);
- the difference in naming gaps is Δ_N;
- the latent-scale location contrast is Λ, and the location–scale contrast is Ψ (new in v3);
- the dependence parameter is ν_Z.

**Units.**
- Images i = 1, …, n.
- Systems s = 1, …, S.
- Sessions e ∈ {base, top-up}.
- Questions j. Each is an (image, lexicon class) pair with a role ρ_j ∈ {target, control, repeat}.

**Strata of a control question.**
- Open Images status O_j ∈ {present, absent}, fixed by design.
- Naming status N_j ∈ {named, unnamed}. A class is named if at least one stored caption set or a reference names it (paper Section 6.7.1).
- Cells c = (O, N). Three are filled: (absent, named), (absent, unnamed) and (present, named).

**Presence (m3).** Z_j ∈ {0, 1} is the presence of the **lexicon class shown on the page**, because that is what completed precision needs. It is not the presence of the mapped Open Images class.
- For 228 of the 243 absent controls, the Open Images rule covers only part of the hinted class.
- So π(absent, named) = P(Z = 1 | absent, named) may well be above 0.

**Label sets and answers.**
- a ∈ {PI, PI2, R3}: the original answers, the investigator's re-labelling, and the new annotator.
- PI and PI2 are the same person.
- Y_aj ∈ {Y, N, U, A, ∅}, where ∅ means unanswered. The last line of a question is its answer.
- U and A are merged as "unsure" (U) wherever an ordering is needed.
- The ordinal scale is N < U < Y.

**Error rates: one definition (M2).**
- ε₀,a(N) = P(Y_aj = Y | Z_j = 0, N, Y_aj ∈ {Y, N}): the false-yes rate among annotator a's **own settled answers**.
- ε₁,a(N) = P(Y_aj = N | Z_j = 1, N, Y_aj ∈ {Y, N}): the miss rate on the same scale.
- In the three-category model (Section 3.4), ε₀ = P(Y | Z = 0) / (1 − P(U | Z = 0)), and ε₁ likewise.
- The tipping ε₀ of Section 6 acts on the author's settled target mentions, so it is the same quantity, with targets in place of controls (transport, (I5)).

**Rates in a cell.**
- r_a(c) = #Y / (#Y + #N), the own-settled scale.
- r°_a(c) = #Y / #answered.
- The cumulative shares on the ordinal scale, among answered questions, are p^Y_a(c) = #Y / #answered and p^{YU}_a(c) = (#Y + #U) / #answered.

**Naming contrasts (absent controls only).**
- γ_a = r_a(absent, named) − r_a(absent, unnamed).
- **Δ_N = γ_PI − γ_R3**, the difference in naming gaps on the probability scale.
- **Λ^g**, the latent-scale location contrast on link g ∈ {probit, logit} (printed; not in the LEAN rule since v3):
  - Λ^g = ½ Σ_{k ∈ {Y, YU}} ( [g(p̃^k_PI(an)) − g(p̃^k_PI(au))] − [g(p̃^k_R3(an)) − g(p̃^k_R3(au))] );
  - p̃ = (count + 0.5) / (answered + 1), added to **every** cell in every replicate (m4);
  - an = (absent, named), au = (absent, unnamed) and np = (present, named).
- **Ψ^g**, the location–scale lean contrast on link g (new in v3, N1):
  - z^k_a(c) = g(p̃^k_a(c)) for k ∈ {Y, YU};
  - R^k_a = [z^k_a(an) − z^k_a(au)] / [z^k_a(np) − z^k_a(au)], the named-absent gap as a share of the named-present gap;
  - **Ψ^g = ½ Σ_{k ∈ {Y, YU}} (R^k_PI − R^k_R3)**;
  - a denominator below 0.1 (in a data set or a replicate) sets that Ψ to −∞, which never helps LEAN.
- **The foil floor (N2):** each annotator has at least one Y on base-session foils, so no foil term rests on the +0.5 rule alone.

**Per-system counts on a family's image set** (paper Section 6.7.1).
- p_s and a_s: mentions Open Images verifies present and absent.
- h^a_{Y,s} and h^a_{N,s}: mentions annotator a settled yes and no.
- ℓ^a_s: the remainder.
- C_s = p_s + a_s + h_{Y,s} + h_{N,s}; H_s = h_{Y,s} + h_{N,s}; u_s = H_s / C_s; ŷ_s = h_{Y,s} / H_s.
- M_s is the mention count.
- P^c_s and F^c_s are the completed precision and F1.
- b_P and b_F are the OLS slopes of 100·P^c_s and 100·F^c_s on ln M_s. β(x) is the OLS slope of x_s on ln M_s.
- **Δb_F = b_F^{R3} − b_F^{PI}**, per backbone, paired on the registered bootstrap streams.

**Verdicts and tipping.**
- Registered label-based verdicts v.
- T_v(ε₀, ε₁) is the verdict after the expected correction of Section 6.2.
- The tipping value ε₀*_v is defined in Section 6.2.
- "Tipping point" is the word used: (ε₀, ε₁) are sensitivity parameters with known values, not partially identified quantities (m2).

**Dependence.**
- ν_Z ∈ [0, 1) is the **polychoric correlation** of the two annotators' latent answers given Z: a Gaussian copula with correlation ν_Z, cut by each annotator's two thresholds (N4, Section 3.4). Every ν_Z < 1 gives valid cell probabilities.
- ν_floor = 0.5 is the registered dependence floor at which H-C3c PASS is read (N3, Section 3.4).
- ν*_Z is the dependence breakdown value of Section 3.4. This is the only object named after Masten and Poirier (2020).
- ε₀*_{H1a} always means the **interval tipping value ε₀*_ci of H1a in the threat direction**, at the ε₁ fixed in Section 6.2 item 5 (N5).

**Agreement (v3b).** For two label sets a and b, on a fixed set of questions u = 1, …, N_ab that both answered, with answers in a fixed category set K:
- the unit is **one question**, an (image, lexicon class) pair, and the answer is **nominal**;
- Cohen's κ = (P_o − P_e^κ)/(1 − P_e^κ), with P_o the share of equal answers and P_e^κ = Σ_k q_a(k) q_b(k) from each set's own shares q;
- **Krippendorff's α (nominal)** = 1 − (n − 1) Σ_{k≠l} o_kl / Σ_{k≠l} n_k n_l, with the coincidence matrix o_kl = Σ_u (1[a_u = k, b_u = l] + 1[a_u = l, b_u = k]), n_k = Σ_l o_kl and n = Σ_k n_k = 2N_ab. With two complete sets it equals 1 − (1 − π)(n − 1)/n, where π is Scott's π (pooled shares), so, apart from the factor (n − 1)/n, α and κ differ only in how chance agreement is formed (pooled shares against each set's own): a gap between them shows that the two sets use the categories at different rates;
- in an image-bootstrap replicate, every count is weighted by the replicate's image weight.

**Tiers** (Paper A Section 3.6): registered, exploratory, post hoc.
- Every C3 row also carries "new labels on previously analysed images (development role)".

---

## 2. Research questions

- **RQ-C3.1 (two annotators on the hidden checks).** On verified-absent controls, is the original annotator's named-minus-unnamed yes-rate gap larger than the new annotator's? If so, can these data tell a lean that depends on naming from a general difference between the two annotators in strictness or in discrimination?
- **RQ-C3.2 (completion by the new annotator).** Does the completed label-gold F1 slope keep its positive sign, with its interval above 0, when the new annotator's answers complete the gold in place of the original ones? By how much does the slope move?
- **RQ-C3.3 (tipping).** For every registered label-based verdict, at what annotator error rate would it change? Does the rate estimated from the hidden checks reach that point?

The word "author-specific" is gone from RQ-C3.1 (B1). The comparison is between **two particular people** on these items (m6). The intervals cover item sampling only.

---

## 3. Mechanism and derivations

### 3.1 Bias of completed precision (prior algebra; cited)

**Assumptions.**
- Open Images verified statuses are correct.
- (ε₀, ε₁) on the settled mentions of system s do not depend on s.

From E[h_{Y,s}] = H_s[θ_s(1 − ε₁) + (1 − θ_s)ε₀]:

> **(C3-1)** E[P^c_s] − P^true_s = u_s[(1 − θ_s)ε₀ − θ_s ε₁].

This is the relation Rogan and Gladen (1978) invert.

### 3.2 The slope bias in closed form (a derivation used here)

The corrected plug-in is θ̂_s = (ŷ_s − ε₀)/(1 − ε₀ − ε₁), for ε₀ + ε₁ < 1. The OLS slope is linear in its response, so:

> **(C3-2)** b_P(ε₀, ε₁) = b_P^obs − [100 / (1 − ε₀ − ε₁)] · [ ε₀ · β(u(1 − ŷ)) − ε₁ · β(u ŷ) ].
>
> *Proof.* P^c_s(ε₀, ε₁) = P^c_{s,obs} − u_s(ŷ_s − θ̂_s), and ŷ_s − θ̂_s = [ε₀(1 − ŷ_s) − ε₁ŷ_s]/(1 − ε₀ − ε₁). Then β is linear. ∎

**Reading.**
- u_s(1 − ŷ_s) = h_{N,s}/C_s.
- At ε₁ = 0, a false-yes error inflates the observed precision slope exactly when β(h_N/C) > 0.
- **Status (V-04, m2).** This is linearity of OLS applied to the Rogan–Gladen inversion. Regression with a misclassified response is old, and its closest prior work is to verify (OPEN_ITEMS T8). C3 uses (C3-2) as a printed direction check and claims nothing new for it.

**Printing (V-10).** β(h_N/C) is printed per family with its image-bootstrap interval and its system-jackknife range, under the words "conditional on the six systems".

**F1** is computed on the grid. The correction acts on F^c through P^c alone, because the registered recall uses Open Images only.

**Error that rises with verbosity (M9).** With error rates that differ by system, b_P = b_P^obs − 100·β( u_s[ε₀,s(1 − ŷ_s) − ε₁,s ŷ_s]/(1 − ε₀,s − ε₁,s) ). This is the strongest objection.
- Section 6.2 prints the surface over (ε₀,short, ε₀,detailed).
- Section 5 item 6 adds a **measured point**: the named-absent controls split by which source named them.

### 3.3 What a comparison of two annotators can and cannot separate (revised for N1)

- Both annotators see the same page: image, class word and Open Images hint. Roles are hidden. The new annotator is told nothing about the study (`R3_PROTOCOL.md`).
- On absent controls, the named-minus-unnamed gap γ_a has five sources:
  - (i) item properties shared by everyone: named absent classes are plausible, and some are truly present (π > 0);
  - (ii) a proposal lean shared by every annotator who is shown a class (Penquitt et al., 2026);
  - (iii) a lean that depends on naming, which only an annotator who knows which classes models name can have;
  - (iv) **a difference in strictness between the two annotators** (location). On the probability scale it is larger where the yes-rate is far from the floor. Foils sit at about 0.02 and named absent classes at about 0.30, so a stricter new annotator produces Δ_N > 0 with no naming lean at all;
  - (v) **a difference in discrimination** (scale, new in v3, N1): an annotator whose latent noise is larger separates named-absent items from foils less well. On a link scale every gap shrinks by the same factor, so Λ > 0 with no naming lean. In item-response terms Λ tests uniform differential functioning, and (v) is its classic non-uniform confound (Swaminathan and Rogers, 1990; Holland and Wainer, 1993; to verify).
- **Δ_N mixes (iii), (iv) and (v).** It is printed as "the difference between the two annotators' naming gaps on the probability scale", never as a lean. Under v1's rule a stricter new annotator read LEAN in 0.858 to 0.976 of simulated data sets (v2 JSONs).
- **Λ separates (iii) from (iv) only.** Under (v), v2's rule read LEAN in up to 0.254 of data sets (σ = 1.5, δ = 0.7; unconditional, ρ = 0.3), more than under a true lean of 0.52 SD (0.243). That is panel round 2's N1, reproduced in Section 18.
- **Ψ separates (iii) from both (iv) and (v)** (Section 3.5). It uses the named-present cell as the scale anchor: a location–scale change leaves the ratio of the named-absent gap to the named-present gap unchanged, while a naming lean shrinks it, because the named-absent gap is the smaller of the two.
- **v2's reading of the named-present cell is corrected.** v2 said that cell cannot separate (iii) from (iv), because the new annotator's no-rate there rises under both. That holds for the no-rate as a stand-alone indicator, which is still printed as descriptive (Section 5 item 2). As the denominator of R it does separate them, through the gap structure.
- **Descriptive signs of (v)** (Section 5 item 2): the new annotator's no-rate on named-present controls, and each annotator's consistency on repeated questions. Lower discrimination raises the first (simulated 0.06 to 0.21 across the discrimination scenarios, against 0.021 for an annotator like the original one) and lowers the second.
- The foil cell is at the floor (2 yes in 100 for the original answers), so Ψ has little power, and the floor itself biases the estimator (Section 3.5). Section 18 gives the figures.
- **What remains inseparable:** (i) from (ii), and Open Images error from ambiguity both annotators share. This needs a no-proposal screen, which the frozen plan does not have. A change between the two annotators that is neither location nor scale and differs by cell (for example a stricter new annotator on foils only) is a naming-dependent difference by definition and reads as a lean. The text says so.

### 3.4 Identification of the error model (revised for N3, N4, m-A, m-E)

**Primary model: three categories, two Open Images cells of the named stratum.**
- Answers Y, U (U ∪ A) and N, for annotator pairs (PI, R3) primary and (PI2, R3) secondary.
- Each cell gives a 3 × 3 table, so 8 free cells per cell and 16 in all.
- Parameters: π(present, named), π(absent, named), and for each annotator P(Y | Z) and P(U | Z) at Z = 0 and 1. That is 2 + 2 × 4 = 10.
- **6 degrees of freedom**, under:
  - (I1) the dependence given Z is fixed at a known ν_Z (ν_Z = 0 is conditional independence);
  - (I2) error rates equal across the two Open Images cells;
  - (I3) π(present, named) ≠ π(absent, named);
  - (I4) ε₀ + ε₁ < 1 for each annotator.
- A **goodness-of-fit check of (I1) and (I2) jointly** is printed: a parametric bootstrap of the deviance (B_fit replicates, Section 18), because cells are sparse. It is printed at ν_Z = 0 and at ν_floor.

**Dependence: the registered completion (N4).**
- Given Z, each annotator's answer is a cut of a standard normal latent variable at two thresholds, τ^U_a(Z) < τ^Y_a(Z), fixed by P(Y | Z) and P(U | Z). The two latent variables are bivariate normal with correlation ν_Z (a Gaussian copula; ν_Z is the polychoric correlation). Each 3 × 3 cell probability is a bivariate-normal rectangle probability.
- This matches the threshold model of the simulations. At ν_Z = 0 it is (I1).
- Under this completion **every ν_Z ∈ [0, 1) gives valid cell probabilities**, so v2's Fréchet infeasibility rule has nothing to act on and is withdrawn. Its place in the C1 self-test is taken by three checks: the nine cell probabilities sum to 1; at ν_Z = 0 they equal the product of the margins; at three fixed points they match a reference bivariate-normal value to 1e-8.
- The 2 × 2 collapse uses the same copula (the tetrachoric case).
- For scale: at error rates 0.25 and 0.12, ν_Z = 0.3, 0.5 and 0.7 imply binary correlations of 0.15, 0.27 and 0.42 between the two "answer = Y" indicators.
- Two grids are printed, ν_Z on Z = 0 only and the same ν_Z on both classes, each over {0, 0.1, …, 0.9}.
- The **dependence breakdown value ν*_Z** is the smallest grid ν_Z (on Z = 0) at which the H-C3c comparison fails. If it never fails, it is printed "> 0.9".

**The dependence floor (N3).** Positive dependence on Z = 0 biases ε̂₀ downward, so a bound read at ν_Z = 0 is the least conservative point. Panel round 2 showed it: with the bound fitted at independence, the share of data sets whose upper bound fell below the true ε₀ was 0.067 when the model held, 0.143 at a binary dependence of 0.2 and 0.320 at 0.4 (nominal 0.025; R_method N3, 300 data sets, 2 × 2 collapse).
- **H-C3c PASS is read at ν_Z(Z = 0) = ν_floor = 0.5** (binary about 0.27 at the illustration rates).
- If the comparison holds at ν_Z = 0 but not at ν_floor, the reading is **PASS UNDER INDEPENDENCE ONLY**. It carries no supportive wording anywhere, and in Holm it counts as not rejected.
- The fit at ν_Z = 0 is printed beside, with ν*_Z.

**Fit rejection (N3).** If the goodness-of-fit p-value of the fit at ν_floor is below 0.05, every latent row is descriptive and H-C3c reads **NOT ESTIMABLE (fit rejected)**. Only the model-free comparison is printed.

**Coverage, a C1 gate (N3, M5, m-I).**
- The registration's own simulation runs at C1, with the **registered estimator**: the three-category fit with the registered completion, 20 starts and the registered tolerance, and the registered bootstrap.
- **Target:** at every truth of the calibration grid (Section 18) with ν_Z(Z = 0) ≤ ν_floor, the share of data sets whose Holm-level upper bound of ε̂₀,PI falls below the true ε₀,PI is at most the Holm level plus two Monte Carlo standard errors.
- If the percentile bound misses the target, the bound is taken at the first level of the ladder α₁/k, α₁/(2k), α₁/(4k) that meets it, the same level at every truth, and that level is registered in the C1 record before any label is read.
- If no level meets it, the latent part of H-C3c reads **NOT ESTIMABLE (coverage)**, with only the model-free comparison printed.
- The coverage at each truth, including those above ν_floor, is printed in S11.

**Estimator (M3).** Direct maximisation of the likelihood under the constraints, from the fixed starts of Section 18, keeping the highest-likelihood solution with (I4). At ν_Z = 0, EM is used and gives the same maximum.

**Beside the primary fit:**
- the 2 × 2 collapse on doubly settled questions (just identified, Hui and Walter, 1980);
- **the (I2) sensitivity row (m-A, replaces v2's relaxed-(I2) fit).** Freeing ε₀ in the named-present cell rests on about 4 items and changes almost nothing. The doubtful part of (I2) is the miss rate of the truly present items behind named-absent hints, which is not identified. So ε₁(absent-named, present) is fixed in turn at {ε̂₁(np), 0.2, 0.4, 0.6} and ε̂₀,PI is printed at each. Panel round 2's runs (R_method m-A) show that this violation biases ε̂₀ upward (0.268 against 0.25), which is conservative for PASS.

**Model-free bound (m-E).** The unnamed stratum has a single cell (absent, unnamed), so ε₀(unnamed) is not identified; ε₀,a(unnamed) ≤ r_a(absent, unnamed) when ε₀ + ε₁ ≤ 1. Likewise **ε₀,a(named) ≤ r_a(absent, named) whatever π is, provided ε₀ ≤ 1 − ε₁′**, where ε₁′ is the miss rate of the truly present items **in the absent-named cell** (not ε₁ of the named-present cell), because r is a weighted mean of (1 − ε₁′) and ε₀. This bound needs no (I1) and no (I2).

**Targets: transport (I5).**
- Using control-estimated rates on targets needs (I5): equal error rates on named targets and on named controls. This is untestable.
- The second route is the two-population fit on targets: reference-named against system-only pairs, under (I2′).
- **m10:** the **difference of the two routes' ε̂₀,PI**, with its interval, is printed. "Transport not supported" is printed when that interval excludes 0. (I2′) is stated to be as doubtful as (I2).

**Failure rules (N3.4).**
- Bootstrap replicates at a boundary are kept and counted.
- A replicate that does not converge is kept and **counted as +∞** for every upper bound, so it never helps PASS.
- If more than 10% of replicates do not converge, or the Holm-level upper bound is +∞, H-C3c reads **NOT ESTIMABLE (convergence)** and only the model-free comparison is printed.

### 3.5 The lean contrast Ψ (new in v3, for N1 and N2; Λ kept as a printed row)

**Model.** Annotator a answers by thresholds on a latent scale: Y if L_aj > t^Y_a(c), U if t^U_a(c) < L_aj ≤ t^Y_a(c), and N otherwise. L_aj shares an item effect between annotators.
- A **difference in strictness** adds the same δ to both of R3's thresholds in every cell (location).
- A **difference in discrimination** multiplies R3's latent noise SD by σ in every cell (scale). On the link scale, z_R3(c) = (z_PI(c) − δ)/σ in every cell.
- A **uniform difference in the use of unsure** moves R3's two thresholds apart by the same amount in every cell.
- A **naming lean** moves R3's thresholds, relative to the original annotator's, on named cells only (an and np), or on named-absent items only.

**Why Ψ separates them.**
- Under any location–scale change, numerator and denominator of R^k_R3 are both divided by σ and δ cancels, so R^k_R3 = R^k_PI and Ψ = 0. A uniform change in the use of unsure moves each cumulative split by a location shift, so Ψ = 0 for it as well.
- A naming lean λ on an and np gives R_R3 = (g_an − λ)/(g_np − λ) < g_an/g_np, because g_an < g_np. So Ψ > 0. A lean on named-absent items only lowers the numerator alone, so Ψ > 0.
- Λ, a difference in differences, is unchanged by location only; under a scale change it moves by (1 − 1/σ) times the gap. That is why Λ failed N1.

**Where the invariance is exact, and where it is not (N2).**
- It is exact **for population rates, on the link where the change is location–scale, and for homogeneous cells**. With truly present items mixed into the named-absent cell the cell is not homogeneous, and the invariance is approximate (simulated in Section 18).
- On the other link it is approximate; hence the rule uses **both links**. The probit-only version read LEAN in up to 0.126 of data sets under a logit strictness of 1.0 SD (both arms drawn, ρ = 0.5; 0.140 given the author's counts), against 0.031 and 0.033 for the two-link rule.
- **At the foil floor the estimator is biased towards LEAN.** When an annotator's foil count is 0, the +0.5 rule fixes that foil term near Φ⁻¹(0.5/101) ≈ −2.58 whatever the true rate, and R_R3 falls with it. The **floor rule** answers it: LEAN needs at least one Y on foils from each annotator; otherwise the reading is NOT SEPARATED (floor). Without the floor rule, the two-link Ψ read LEAN in up to 0.113 of data sets under a logit strictness of 1.0 SD (both arms drawn, ρ = 0.5; 0.044 given the author's counts); with it, 0.031 and 0.033 (Section 18).
- The named-present cell is near its ceiling (4 N and 9 U of 200 for the original answers). A ceiling count lowers the denominator, which raises R and moves Ψ away from LEAN for the annotator concerned; the lenient scenarios read LEAN in 0.000 of data sets. No ceiling rule is added.

**The rule.** LEAN needs all of: the lower bound of Δ_N > 0; the lower bounds of Ψ^probit and Ψ^logit > 0; the foil floor. Λ^probit and Λ^logit are printed beside it, with each split of Λ and Ψ separately. Requiring Λ as well (rule "v3L" of Section 18) gains no size that matters (largest null rate 0.024 against 0.031 and 0.033, over all six grids) and halves the power against a lean on named-absent items only (0.123 against 0.267, both arms drawn, ρ = 0.3), so Λ leaves the rule.

**The reviewer's candidate, computed on the same data sets (v3b).** R_method round 2 proposed v2's rule (Λ on both links) with Ψ^probit and the foil floor added. Over the six grids it reads LEAN in up to 0.036 under strictness and 0.034 under lower discrimination (both arms drawn; 0.029 and 0.020 given the author's counts), against 0.031 and 0.014 for v3. It has more power against a lean on both named cells (0.127 to 0.160 against 0.103 to 0.114) and against a lean together with lower discrimination (0.122 to 0.170 against 0.056 to 0.096), and less against a lean on named-absent items only (0.126 to 0.175 against 0.255 to 0.318). v3 is kept, because RQ-C3.1 asks whether these data can tell a lean from a general difference in strictness or discrimination, and v3's false-LEAN rate under lower discrimination is at most 0.014, against 0.034 for the candidate. **The cost, stated:** v3 has lower power than the candidate against a lean on both named cells. The reviewer's own figures for the candidate with the floor (R_method N2 fix 1; ρ = 0.3, 500 × 400) are reproduced within Monte Carlo error: a lean of 0.52 SD, 0.128 both arms drawn and 0.128 given the author's counts (here 0.128 and 0.132); strictness 0.8 SD, 0.006 and 0.004 (0.013 and 0.003); strictness 1.0 SD, 0.012 and 0.000 (0.009 and 0.006); σ = 1.5, δ = 0.5, 0.012 and 0.012 (0.013 and 0.006). Its figure of 0.226 in the N1 table is the candidate without the floor, which is not computed here.

**Power, stated** (both arms drawn, ρ ∈ {0, 0.3, 0.5}; given the author's counts in brackets). Against a naming lean of 0.52 SD on both named cells the rule reads LEAN in 0.103 to 0.114 of data sets (0.069 to 0.122); against a lean on named-absent items only, 0.255 to 0.318 (0.267 to 0.377); against the 0.52 SD lean together with lower discrimination, 0.056 to 0.096 (0.047 to 0.093); against a lean of 0.30 SD, 0.029 to 0.051 (0.012 to 0.032).

**Separation, stated.** Over the 21 lower-discrimination cells (seven scenarios, three ρ; 18 cells given the author's counts, without the mixture scenario), LEAN is read in at most 0.014 (0.012). The smallest power against the 0.52 SD named lean, 0.103 (0.069), is at least 7 times (5 times) that largest false rate. A LEAN reading is therefore far more likely under a naming lean than under a discrimination difference of the sizes tried. Two limits, stated: against the largest false rate under strictness, 0.031 (0.033), the 0.52 SD power is only about 3 times (2 times) larger; and a lean of 0.30 SD (power 0.029 to 0.051; 0.012 to 0.032) is **not** separated from strictness or discrimination, because its power lies inside their false-rate range. The absence of LEAN says little, because the power is low: NOT SEPARATED remains the likely reading of any difference.

**Unsure (M1), pre-specified.** LEAN means that the original annotator's answers on named absent classes sit higher on the no–unsure–yes scale, relative to unnamed classes and scaled by the named-present gap, than the new annotator's. A move from yes to unsure on named classes counts in one of the two splits. The simulated case where the new annotator moves 0.10 of the named yes answers to unsure reads LEAN in 0.054 to 0.083 of data sets (both arms drawn; 0.040 to 0.083 given the author's counts). The design accepts this, because a yes where the new annotator was unsure is the kind of excess that matters for completed precision. Printed beside Ψ:
- Δ_N on the own-settled scale and on doubly settled questions;
- the U-share gap;
- **the paired McNemar split on named-absent controls**: the counts PI yes / R3 no and PI no / R3 yes, with an exact interval for the discordant share. It uses the pairing directly and needs no foils.

## 4. Hypotheses, predictions and kill conditions

- **Registered hypothesis family:** {H-C3b, H-C3c} (Holm, §9). **H-C3a is exploratory** (OPS-1202gt; Part I R.6): its rule and readings below are fixed, but no reading of it is a confirmatory result. The primary outputs are P1 (D-C3d), P2 (D-C3e) and P3 (H-C3b, Δb_F, D-C3f, D-C3g, H-C3c, T-tip; Part I R.1).
- **One-sided level** α₁ = 0.025 for every bound. This is the lower or upper end of the paper's 95% two-sided interval.
- Multiplicity by branch is in Section 9.
- **"Needs"** names the use of Section 0a and the laptop invocation each row requires. PI-1202m grants all of them (item 18 (i)–(iii), item 19), with the confirmation of Section 0a asked for (ii) and (iii). A row whose need is withdrawn before A2 prints "not computed (use withdrawn)" and nothing else.

| Id | Statement | Prediction (registered) | Readings | Outcome known? | Needs | Tier |
|---|---|---|---|---|---|---|
| **H-C3a** (RQ-C3.1) | On base-session absent controls, the original annotator's naming gap does not exceed the new annotator's beyond a general difference in strictness or discrimination. | None registered (m-C); the power is printed (Section 3.5). | Read in this order: **NEW ANNOTATOR HIGHER** (the upper bound of Δ_N < 0; direction only); **LEAN** (the lower bound of Δ_N > 0, the lower bounds of Ψ^probit and Ψ^logit both > 0, and the foil floor met); **NOT SEPARATED (floor)** (as LEAN, but the foil floor not met); **NOT SEPARATED** (the lower bound of Δ_N > 0 otherwise); **NO DIFFERENCE DETECTED** (otherwise). All bounds are one-sided at α₁, unadjusted. No reading carries a supportive word. | Author arm known (Table 7 counts) before registration; new-annotator arm unknown. | use (ii); A2 | **exploratory** (OPS-1202gt; power in §3.5 and Part I R.6); "the original annotator's counts were known before registration" (N-08) |
| **H-C3b** (RQ-C3.2) | The positive completed slope holds when the new annotator completes the gold. | On **each** backbone, with R3's last part-1 answers as the human status: point b_F > 0 at the registered value and at both remainder ends, and the Holm-level lower bound > 0. On the first backbone this is a **new rule**: the registered rule there was the H1b bracket (m7). | **FAIL** (point ≤ 0 at the registered value on a backbone); **INCONCLUSIVE**; **INCONCLUSIVE (remainder)**, as in H1. | First backbone: the point sign holds over every completion (pinned range [+2.31, +23.65]), so only the bound can fail. Second backbone: the point is informative (pinned range [−4.68, +21.42]). | use (iii); A2 | registered |
| **H-C3c** (RQ-C3.3) | The original annotator's false-yes rate on named classes is below the tipping value of H1a, ε₀*_{H1a} (Section 1; Section 6.2 items 4–5). | **Step 0, settle rule (V-07, M4, N5):** if ε₀*_{H1a} exceeds the one-sided upper bound r̄_PI of the model-free r_PI(absent, named), H-C3c is printed **SETTLED BY THE MODEL-FREE BOUND (post hoc)**, its latent rows are descriptive, and it leaves the Holm family. If H1a has no threat-direction change below ε̄ = min(ε̄₀, 0.60), the value compared is ε̄: SETTLED needs r̄_PI < ε̄, and otherwise step 0 prints "not decidable within the feasible range" and the latent comparison uses ε̄. **Otherwise**, conditional on (I1) at ν_floor, (I2), (I4), (I5) and one error rate common to all systems: ε₀*_{H1a} exceeds the Holm-level upper bound of ε̂₀,PI(named) from the three-category fit with ν_Z(Z = 0) = ν_floor (Section 3.4). The fit at ν_Z = 0 and ν*_Z are printed beside it. | **PASS** (as stated); **PASS UNDER INDEPENDENCE ONLY** (holds at ν_Z = 0, not at ν_floor; no supportive word; not rejected in Holm); **FAIL** (fails at ν_Z = 0 as well); **NOT ESTIMABLE (fit rejected / convergence / coverage)** (Section 3.4; only the model-free comparison is printed). SETTLED and PASS each become "… FOR A COMMON RATE ONLY" when the measured naming-source point of D-C3i lies past the differential tipping contour (N6). | Step 0 uses only the original answers (published counts) and the tipping value: post hoc. The latent ε̂₀,PI is unknown. | Step 0: A2 only. Latent part: use (ii); A2 | registered (step 0 post hoc) |
| Δb_F | Paired move of the completed slope (B2 fix 3) | none | b_F^{R3} − b_F^{PI} per backbone, registered streams, paired 95% interval, at the registered value and both ends | unknown | use (iii); A2 | P3; registered, descriptive |
| D-C3d | Agreement: Cohen's κ and Krippendorff's α side by side, with image-bootstrap intervals (headline; plan item 3, coordinator's rule; extensions; the κ-rule statistic; Section 7) | none | printed whatever it shows | unknown | use (i); A1 | **primary output P1** (registered here; descriptive; grid in Part I R.3) |
| D-C3e | Test-retest, PI against PI2; the counts before and after the reading time printed (Section 8) | none | printed with the fixed sentence of Section 11 | unknown | use (i); A1 | **primary output P2** (registered here; descriptive; Part I R.4) |
| D-C3f | R3's answers on the reference-named pairs that the original answers completed absent | none | shares of Y, N and U | unknown | use (iii); A2 | descriptive |
| D-C3g | Gold variants (V-06) | none | b_F and b_P per backbone under: R3 only; **intersection** (present iff both the original answer and R3 say Y); **union** (present iff either says Y); the latent posterior at ν_Z = 0 and at ν_floor. The re-labelling variant (PI2 only, design-informed) goes to S11 only. | unknown | use (iii); A2 | descriptive (sensitivity) |
| D-C3h | Construct mismatch: γ_a, Δ_N and the McNemar split by hint coverage | none | printed; "< 5" rule | unknown | use (ii); A2 | descriptive |
| D-C3i | Differential error surface over (ε₀,short, ε₀,detailed), with the measured point of item 6 of Section 5 | none | printed | — | point: use (ii); A2 | exploratory |
| D-C3j | Probabilistic bias analysis (Lash et al., 2009; to verify) | none | share of draws in which each verdict changes; the PI arm is labelled "upper version: every named-absent control treated as truly absent" (m-F) | — | PI arm: A2; R3-informed arm: uses (ii) and (iii) | post hoc (PI arm); registered (R3 arm) |
| T-tip | Tipping values (Section 6) | none | printed; no verdict changes | — | A2 (original answers only) | **primary output P3**; post hoc |

**Expected outcome, stated:**
- **NOT SEPARATED is the likely reading of H-C3a if any difference exists.** The power of LEAN for a naming lean of the v1 size (0.52 SD) is 0.103 to 0.114 (both arms drawn, ρ ∈ {0, 0.3, 0.5}) and 0.069 to 0.122 given the author's published counts; under lower discrimination LEAN is read in at most 0.014 (0.012), and under any strictness, leniency or change in unsure tried, at most 0.031 (0.033) (Sections 3.5, 18).
- **H-C3a is not where C3's weight lies.** That weight lies on H-C3b, Δb_F and the agreement rows (V-01). Under OPS-1202gt the primary outputs are the agreement figures (P1), the test-retest (P2) and the propagation and tipping rows (P3); H-C3a is exploratory.

---

## 5. Estimands

1. **γ_a, Δ_N, Ψ^g and Λ^g** on base-session absent controls (Ψ also uses the named-present controls). The author arm is the original part-1 answers of the scored copy (Section 14, table P). Each is printed:
   - on the own-settled scale, with the doubly settled version beside it;
   - with r°, the U-share gap and the McNemar split (Section 3.5);
   - with each split of Ψ and Λ separately, and each annotator's foil Y count (the floor);
   - with the pooled base + top-up version (secondary).
2. **Signs of a discrimination difference (N1 fix (a)), descriptive:**
   - R3's and the original annotator's no-rate on named-present controls, with the paired interval of the difference (reading in Section 3.3);
   - each annotator's consistency on repeated questions: R3 on the part-3 and old repeats, beside the original annotator's published repeat agreement (86.0%, as cited by R_method round 2 from GAP_MAP:304). A lower discrimination shows in both rows.
3. **b_F^{R3}, b_P^{R3} and Δb_F** (registered functions, registered streams, remainder ends).
4. **The three-category latent fit**: ε̂₀,a, ε̂₁,a, P̂(U | Z) and π̂(c) at ν_floor and at ν_Z = 0. Beside it:
   - the goodness-of-fit p-value at both;
   - the (I2) sensitivity row (ε₁ of the truly present named-absent items fixed in turn);
   - the C1 coverage record;
   - the 2 × 2 collapse;
   - the two ν_Z grids and ν*_Z;
   - the second route and the route difference.
5. **Tipping values ε₀*_v** (Section 6), from the original answers only.
6. **Naming source (M9).** Named-absent controls are split into: named only by detailed-prompt systems; named only by short-prompt systems; named by a reference. Printed per annotator, as counts, r_a and its upper bound; cells below 5 print "< 5". The resulting (ε₀,short, ε₀,detailed) upper-bound point is overlaid on the D-C3i surface. If either source cell has fewer than 20 settled answers, no point is overlaid, and the text says so.
7. **Agreement** (Section 7: Cohen's κ and Krippendorff's α on the same questions and categories, image-bootstrap intervals) and **test-retest** (Section 8).

---

## 6. Tipping values of the registered label-based verdicts (post hoc; no verdict changes)

They are computed from the **original answers only**, with the registered functions. A different label set is never substituted. Plan item 4 (coordinator's rule) and the registered verdicts stand. Tipping needs no new-label use, only the A2 invocation.

### 6.1 Which rows, and where they are printed (V-09)

| Row | Tipping printed | Threat direction | Where printed |
|---|---|---|---|
| H1a (second backbone) | ε₀*_pt, ε₀*_ci, ε₁*, frontier | downward: PASS → INCONCLUSIVE (bound reaches 0) or FAIL (point ≤ 0) | main text (two columns of Table 8/9) |
| H1b (first backbone, bracket) | ε₀*_pt per exit; ε₁* | **lower edge only**; upper-edge exits printed, marked "not the threat direction" (M7.4) | main text (as above) |
| H1c (second backbone, bracket) | as H1b | as H1b | main text (as above) |
| H2b | ε₁*, ε₀* | PASS → FAIL | S11 only |
| H2d | the (ε₀, ε₁) set at which the rule would give PASS | FAIL → PASS. Sentence: "printed for symmetry; the registered FAIL stands" | S11 only |
| H3 | ε₀* at which the 2.5th percentile of the H3 statistic reaches 0 | RESPECTED → INCONCLUSIVE | S11 only |
| Part-2 rule rows | as the corresponding rows; "secondary; no registered verdict" | as above | S11 only |
| H2a; X-23–X-25; every non-label verdict | none (label-free or no human label) | — | — |
| E1–E6, repeats, Table 7 | none (no verdict) | — | — |

**m11 and m-H: how the correction enters H2d and H3.**
- **H2d.** Its outcome is binary per pair ("confirmed as in H2a"), ranked by AUC. At each tipping grid point, each pair's confirmation is recomputed from the corrected counts through H2a's rule, unchanged. A corrected count is a real number; a threshold of the form "count ≥ t" compares that number with t, with no rounding, and equality meets the threshold. The AUC difference is then computed from those confirmations by the registered function.
- **H3.** X counts completed-absent pairs, so the correction acts on the absent side: x̂_N = (h_N − ε₁(h_Y + h_N))/(1 − ε₀ − ε₁), the mirror of x̂ in Section 6.2 item 1. It equals (h_Y + h_N) − x̂, so the two corrected parts always sum to the settled count. x̂_N replaces h_N's contribution to X; f̂₀ and the rest of the H3 statistic are unchanged.
- The code self-test checks both mappings on hand-computed fractional cases. G1 checklist item 7 checks this text against the S11.4 rule text.

### 6.2 Definition (revised for M7, m8)

1. **Correction.**
   - It acts only on the human-settled part of a count, inside each bootstrap replicate: x̂ = (h_Y − ε₀(h_Y + h_N))/(1 − ε₀ − ε₁).
   - Open Images statuses and the remainder are untouched.
   - The registered functions and streams are unchanged.
   - Fractional counts enter where a registered function takes integers. The code self-test checks two things: integer inputs reproduce the registered values exactly, and **fractional inputs at hand-computed values give the hand-computed results** (M7.6).
2. **Baseline.** For each verdict v, at each ε₁ = ε₁,0, the baseline is T_v(0, ε₁,0).
   - T_v(0, ε₁,0) is printed against the registered verdict.
   - **ε₀*_v(ε₁,0)** is the first grid ε₀ at which T_v(ε₀, ε₁,0) ≠ T_v(0, ε₁,0).
   - Every later change along ε₀ is printed as well, which covers non-monotone paths.
   - The value is reported as the bracketing interval [ε₀,k−1, ε₀,k] (M7.7).
3. **Feasible ceiling.**
   - For a uniform ε₀, ŷ_s ≥ ε₀ must hold for every system, so the ceiling is ε̄₀ = min_s ŷ_s per family.
   - Above ε̄₀, the clipping of x̂ to [0, h_Y + h_N] is active and (C3-2) no longer holds.
   - Any ε₀* above ε̄₀ is printed "beyond the feasible range", and cells where clipping is active are marked.
   - **Clipping in replicates (m-J).** Replicates with a smaller ŷ_s clip below ε̄₀. At each grid point the share of replicates in which clipping is active is printed, and ε₀*_ci is marked "clipping in [x]% of replicates" wherever that share exceeds 1%.
4. **Exit direction, and the value H-C3c uses (N5 a, c).** Each change is labelled by direction. Only exits in the threat direction of Section 6.1 enter H-C3c. **ε₀*_{H1a} is ε₀*_ci of H1a in the threat direction**: the first grid ε₀ at which the Holm-level lower bound of b_F on the second backbone reaches 0, which is the first change away from PASS. If H1a has no threat-direction change below ε̄ = min(ε̄₀, 0.60), the value H-C3c uses is ε̄, with the rule of Section 4.
5. **ε₁ points (m8, N5 b).** Headline values are printed at:
   - ε₁ = ε̂₁,PI = 4/191 from named-present controls (the easiest items);
   - its one-sided upper bound;
   - the latent ε̂₁,PI(named).

   **For step 0 and for H-C3c, ε₀*_{H1a} is the minimum of its values at ε₁ = ε̂₁,PI and at its one-sided upper bound.** By (C3-2) the ε₁ term enters with the sign of β(u ŷ), which is unknown before A2, so the minimum is the conservative choice. The latent-ε₁ value is printed beside it, not used. The frontier over the whole ε₁ grid is printed in S11.
6. **Differential surface (D-C3i)** over (ε₀,short, ε₀,detailed), at ε₁ = ε̂₁,PI.
7. **Probabilistic version (D-C3j).** (ε₀, ε₁) are drawn from Beta(1 + yes, 1 + no) and Beta(1 + no, 1 + yes) of the named-absent and named-present controls. Settled mentions are flipped at those rates. The share of draws in which each verdict changes is printed. Drawing ε₀ from Beta(1 + 32, 1 + 75) treats every named-absent control as truly absent (π = 0), so this arm is printed as **the upper version** (m-F).

### 6.3 Where the counts come from, and why there is no separate tipping freeze (AU-15, M8)

- The per-image counts exist only in memory inside `a_cert.py` `counts()`. So tipping needs a read of the original label copies.
- In v1 this was a separate sealed freeze (F2). In v2 it is the first stage of the one A2 invocation, before the new answers are parsed. The reasons:
  - The code and inputs are pinned and deterministic, so the values are the same.
  - A separate F2 would need its own named laptop exception. It would also need a run window without a rating server while the annotators are still labelling (AU-02), and a sealed object to guard (AU-15).
  - The H-C3c settle rule (step 0) is applied by code, by the rule fixed here, so nobody chooses its branch after seeing the tipping values.
- What is lost: the statement "tipping was computed before the new answers existed". It is replaced by "computed by the registered code in the same pass, from the original answers only". The code self-test shows that the tipping stage reads no new-label file. Its file-open log is part of the result.

### 6.4 Reproduction check at (0, 0) (AU-06)

The tipping stage first recomputes every registered statistic at (ε₀, ε₁) = (0, 0) and compares it, by key, with the committed files (table P, Section 14):
- the A-CERT part-1 result 7492a16c and its FREEZE c51ea7dc;
- the part-2 result f8f236f2 and FREEZE_PART2 e7185fca (A2-07: the part-2 tipping rows recompute the part-2 statistics, and LIC-1202c lists that freeze as an input).

Two comparisons, both by key (A2-08):
- against the committed JSON files: counts exactly, slopes and ends within 1e-9;
- against the paper's Table 8 and 9 values: at their printed precision.

**Any mismatch of either kind is a fault:**
- no tipping value is written, the registered verdict stands, and the fault goes to the LOG;
- printed (0, 0) values always come from the committed files, never from the recomputation.

### 6.5 δ_c is removed (B2, V-05, M6.1, M7.5)

v1 compared the upper bound of Δ_N, a difference of naming gaps on controls, with δ_c, a total false-yes rate on targets. The two are on different scales:
- Δ_N understates the lean by 1/(1 − π);
- the comparison ignores shared error;
- it uses (I5) silently.

**v2 drops the BOUNDED / NOT BOUNDED reading and δ_c.** The question "could the labels' error change an H1 verdict?" is answered only by comparisons of a false-yes rate with ε₀*:
- the model-free upper bound of r_PI(absent, named), which is step 0 of H-C3c;
- the latent ε̂₀,PI, which is H-C3c proper;
- the paired Δb_F, which needs neither (I5) nor any scale conversion.

(I5) and the assumption of **one error rate common to all systems** (Section 3.1; N6) are printed beside every comparison that uses ε₀*. Because δ_c is gone, the following disappear as well:
- the UML/DESIGN inconsistency (M7.5);
- the unconditional dependence on interval tipping values (M8 note 3);
- the supportive claim that sat outside Holm (M6.1).

### 6.6 What the paper prints

- **Main text:** two columns (ε₀*_pt, ε₀*_ci) for H1a–H1c, added to the merged Table 8/9, with the feasible ceiling in the footer.
- **S11:** everything else in Section 6, including the frontier figure of b_F against ε₀ with the measured interval overlaid.

---

## 7. Agreement statistics

Every row in this section needs only use (i) and the A1 invocation, except the agreement with Open Images and the agreement figures on control questions, which are use (ii) (item 18 (ii): "với Open Images và với nhau"; CC-612, Part I R.3).

**Unit, categories and coefficients (v3b; issue 1 of the investigator's goal).**
- **Unit:** one question, an (image, lexicon class) pair; its answer is the last line for that question. A question enters a pair's figure only if both label sets answered it; the number answered by one set only is printed beside each figure.
- **Category set, fixed per figure:**
  - **K3 = {Y, U, N}**, with A merged into U as in Section 1: the headline figure, plan item 3 and every per-session and per-lexicon-class figure;
  - **K4 = {Y, N, U, A}**: the 4 × 4 tables and their κ and α (extension);
  - **K2 = {Y, N}** on questions both sets settled: the κ-rule statistic, as the original registration fixed it, and the doubly settled extension.
- **Every κ has Krippendorff's α (nominal) beside it**, on the same questions and the same category set (formulas in Section 1), with raw agreement and PABAK. α is the reliability coefficient suited to this unit: nominal answers, two coders, the same units, and a chance term from the pooled category shares. κ stays because plan item 3 and the original registration name it. The answers are treated as nominal for agreement; the order N < U < Y is used only in the lean contrast (Section 3.5), and ordinal α is not computed.
- **Intervals:** percentile 95% intervals from the image bootstrap of Section 18 (B = 2,000 multinomial image weights, `default_rng(0)`, over the sorted image ids of the session), with each count weighted by its image's weight. All questions of an image move together, because they share the image; this departs, as stated, from the bootstrap of Hayes and Krippendorff (2007; to verify), which resamples units independently. A figure over both sessions resamples images within each session.
- **Degenerate cases:** where a coefficient is undefined (Σ_{k≠l} n_k n_l = 0 for α, P_e^κ = 1 for κ), the point prints "not defined (one category)". A replicate where it is undefined is counted and left out of that coefficient's interval; if more than 1% of replicates are left out, the interval prints "not computed ([x]% degenerate replicates)".

**The headline agreement (A2-05, N-06).** The main text leads with the pair that is independent of the results and that H-C3b uses:
- **original answers (scored copy) against R3, on the question set of H-C3b** (base-session part-1 target questions), on K3: Cohen's κ, Krippendorff's α, raw agreement and PABAK, with image-bootstrap intervals;
- printed beside it: PI2 against R3 (plan item 3), with the clause "the re-labelling was made after the results were known and after the investigator was told the control contrast".

**As plan item 3 (coordinator's rule) fixes, computed first** (the order of computation is unchanged; only the order of printing changes):
- Cohen's κ, Krippendorff's α and raw agreement, PI2 against R3, per session and per label class (K3; if plan item 3 fixes a category set, its wording governs these rows, OPEN_ITEMS T17);
- PI against PI2 (test-retest, Section 8);
- image-bootstrap intervals.

"Per label class" is printed both ways: by answer category, as positive and negative specific agreement (Cicchetti and Feinstein, 1990; to verify), and by lexicon class for classes with at least 20 doubly settled questions.

**The κ-rule statistic (AU-10, V-03).** It is computed exactly as the original registration fixed:
- original answers (scored copy) against R3;
- part-1 target questions of the 150 registered overlap images;
- yes against no;
- Krippendorff's α on K2, raw agreement and PABAK beside it.

It is printed whatever it shows, with the fixed sentence of Section 11. The rule is not applied in either direction: it named the earlier colleague's session, and plan item 4 (coordinator's rule) keeps every verdict as printed. The paper text that promises a channel of change is edited at W1: sec7 l.154 and l.171, S11.9 l.682 and l.689, and S11 l.359.

**Extensions (descriptive):**
- PABAK and Gwet's AC1 (to verify) beside every κ;
- the 4 × 4 answer tables per session and role, with κ and α on K4;
- U and A shares per annotator;
- original answers against R3 in the Table 7 layout;
- R3's consistency on the part-3 and old repeats.

**Agreement with Open Images, per annotator and cell** (the two-annotator Table 7) is a use (ii), granted by PI-1202m.

**Practice (V-13).** Both annotators had the same practice round, with Open Images answers and feedback, which may raise agreement. This clause goes into the agreement sentence.

---

## 8. The late re-labelling: what it is, the reading time, and how it is disclosed (AU-03, A2-02, m-G)

**Facts on the LOG, in time order.**
- Before the re-labelling began, the paper had printed every registered verdict and the Table 7 control figures, including the 70.1% figure (INC-1202c).
- 14:13:42Z: PI-1202k and the plan (OPS-1202eu). 14:13:52Z: the re-labelling page opened (OPS-1202ev); PI2 started at about 14:14Z.
- **14:32:40Z (INC-1202c):** the annotator-lean contrast (70% against 98%, named against unnamed controls) and the statement that the re-labelling addresses it reached the investigator **in chat**. The coordinator treats PI2 as design-informed from that time, and binds: "control quantities stay out of PI-facing messages until both annotators finish".
- 15:36:47Z (OPS-1202fd): a proposal file was sent to him, `D:/vsps_papers/_bai_A_nang_cap_2026-12-02/DE_XUAT_DONG_GOP_BAI_A.md`, which describes the comparison of named and unnamed control classes, the counts of those controls and the hypothesis on the gap.
- 16:09:55Z (OPS-1202fh): the base re-labelling file held **1,073 lines**, sha256 `3ac46bda224050e1210862c7bbaca77be5fd4c09d7259d4bcb4774ebcd652dc8` (count and hash only; content not read). No count was logged at 14:32:40Z or 15:36:47Z.

**What PI2 is.**
- PI2 is the same person as PI. It is **never outcome-blind**: every verdict and the 70.1% figure were in print before its first line.
- It is **design-informed from t_read** (below): from then he also knew the contrast C3 studies and that the re-labelling was meant to address it.
- It is never an independent annotator, and it is never a primary arm.

**The reading time t_read = min(14:32:40Z, the time he gives for first opening the C3 part of the proposal).**
- Q4 still asks when he first opened that part, because the disclosure prints it. Its answer can move t_read earlier, never later than 14:32:40Z.
- With no answer, t_read = 14:32:40Z.

**Split (m-G).**
- The part before t_read is at most about 19 minutes of answers (14:13:52Z to 14:32:40Z), too few for an agreement or latent figure.
- So it is printed **as counts only**: n_before and n_after, the numbers of re-labelled questions whose last line (by `t_server`) is before t_read, and at or after it. A question with any line at or after t_read counts as "after". The counts are computed by the scorer, not read by eye.
- Every PI2 row (D-C3e, the PI2 gold variant in S11, the (PI2, R3) latent fit) is computed on the whole PI2 file and labelled design-informed. No row is printed for the "before" part alone.

**Primary arms never rest on PI2.**
- H-C3a uses the original part-1 answers of the scored copy.
- H-C3b uses R3.
- H-C3c uses the original answers and R3.
- PI2 enters only descriptive rows and S11. This holds whatever t_read is.

**Until F3 and F4** (both annotators finished; A2-10), the design, the panel files, the registration and this folder stay off the investigator's reading list. He is sent only the neutral question file (OPEN_ITEMS Part A) and `R3_PROTOCOL.md`, which name no control quantity (INC-1202c).

**Disclosure.** One paragraph in time order (V-06, A2-02, N-04); the text is in Section 11.

---

## 9. Multiplicity, by branch (M6)

- **α₁ = 0.025, one-sided, for every bound.** The paper's 95% two-sided intervals are the pair of such bounds.
- **H-C3a** is read on unadjusted one-sided bounds, because its informative outcome (LEAN) counts against the paper. It never carries a supportive verdict word. NOT SEPARATED and NO DIFFERENCE DETECTED are not support.
- **Supportive claims** are the PASS of H-C3b and the PASS of H-C3c. They use Holm, step-down, on one-sided bootstrap p-values:
  - H-C3b: p = the maximum over the two backbones of the share of replicates with b_F ≤ 0 (intersection–union);
  - H-C3c: p = the share of replicates with ε̂₀,PI ≥ ε₀*_{H1a}.
- The **Holm-level bound** is the one-sided percentile at α₁/k at the first step and α₁ at the second. A lower bound is used for H-C3b and an upper bound for H-C3c. This gives the same decision as the p rule.
- **H-C3c readings in Holm (m-B, N3).** PASS UNDER INDEPENDENCE ONLY, FAIL and every NOT ESTIMABLE count as **not rejected**, and k stays 2. These states depend on the new annotator's data, so they never shrink the family. Only a step-0 SETTLED, which rests on the original answers alone, takes H-C3c out of the family.
- **Branches**, fixed now:

| Branch | Holm family |
|---|---|
| **Expected (PI-1202m: uses (ii) and (iii) granted)**, H-C3c not settled at step 0 | {H-C3b, H-C3c}, k = 2 |
| H-C3c settled at step 0 | {H-C3b}, k = 1 |
| use (ii) withdrawn before A2 | {H-C3b}, k = 1 |
| use (iii) withdrawn before A2 | {H-C3c} if not settled at step 0, else empty |
| (i) only | **not taken (PI-1202m)**; kept for the record: no hypothesis would run |

- Descriptive rows and tipping values carry no verdict word and no p-value.

---

## 10. Tier of every result

| Result | Tier | Label printed |
|---|---|---|
| H-C3a (E-C3a) | **exploratory** (OPS-1202gt; Part I R.2; the word is printed by R.2 for this row only, not inherited by the rows below) | "new labels on previously analysed images (development role); registered before anyone but the new annotator had read the new annotator's answers; the original annotator's counts were known before registration" (N-08) (+ the Section 12 clause where it applies) |
| H-C3b, H-C3c (latent part) | registered | as H-C3a without its last clause |
| H-C3c step 0, tipping values, D-C3j (PI arm) | post hoc | "post hoc; registered verdicts unchanged" |
| Plan item 3 agreement | registered by the coordinator's plan; descriptive | as H-C3b |
| Headline agreement, agreement extensions, κ-rule statistic, D-C3d to D-C3h, Δb_F | registered here; descriptive | as H-C3b |
| Latent fits | registered secondary | "+ (I1) at ν_floor, (I2), (I4), (I5), one rate for all systems; goodness of fit [p]; coverage [c]" |
| Every PI2 row | descriptive | "after the results were known, by the same annotator; design-informed from [t_read]" |
| D-C3i | exploratory | — |
| Rows from a session without its attestation or account on time | as the row's tier, plus "post hoc" (Section 14; R3_PROTOCOL.md) | "+ the session's departure, disclosed" |
| Anything not named here | post hoc, if run | — |

---

## 11. Fixed sentences

**Plain names in all paper text (V-08, AU-20):** "the investigator's original answers", "the investigator's re-labelling", "the new annotator" and "the earlier rater". Never PI2, R3 or a hypothesis code. Round 2 (N-03, N-07) proposed "a second annotator" for the abstract; the round-1 ruling AU-20 (never "second annotator", which the earlier rater's session already used) is kept, so the abstract says "a new annotator".

**The word "blind" (N-03, A2-12 c).** It is never used in the abstract, highlights or §1. It may appear in §6.7 only, defined once as "told nothing about the study, its hypotheses or results", and only if Q2 is answered and every session of the new annotator has its attestation and written account on time.

**Forms.** Every sentence has a long form, printed in S11, and the main-text sentences also have a short form marked **[M ≤ n]**, whose word count is checked against Section 20 by script. A placeholder counts as one word; "[Q2 facts, ≤ 15 words]" counts as 15; a bracket with alternatives counts as its longest alternative.

### 11.1 Disclosure (V-06, V-14, AU-03, AU-04, A2-02, A2-12, N-02, N-04, N-05)

Long form (S11), one paragraph in time order:

> "The registered procedure asked a colleague to label 150 of the images; that session departed from the procedure (the first author watched the rater's screen, and the rater's written account was not received within the period fixed before any answer was opened), and its answers are not used. On 2 December 2026, after all registered results and the control figures of Table 7 were in print, a re-labelling plan was written and its SHA-256 recorded (81be8e9e…) before the first new label: at the investigator's request, he re-labelled the images himself and one new annotator labelled them, to compare the agreement. The investigator's re-labelling is not independent of his original answers. At 14:32 UTC on that day, after it had begun, he was told in a message that his original answers had said "no" less often on named than on unnamed absent controls and that the re-labelling would address this[; from [time] he had also read a proposal describing that analysis]; [n_after] of his [J_PI2] re-labelled questions were last answered after [t_read]. The re-labelling enters no primary analysis. The new annotator [Q2 facts] labelled the same questions on the same pages, on the investigator's computer[attestation clause]. The analyses below were registered on [commit date] (commit [id]); the new annotator's answer file then held [k] lines (each answer or change of answer is one line) for [J] questions, and its SHA-256 is recorded in that commit; that nobody but the new annotator had read it is a custody statement, kept on trust. No registered verdict changes; the analyses that apply the registered rules to the new labels are printed beside the registered values as sensitivity results."

Short form, item (a) of Section 20:

[M ≤ 150]: "An earlier rater's session departed from the procedure and is unused. On 2 December 2026, with all results in print, a plan (SHA-256 81be8e9e…) was fixed before any new label: the investigator re-labelled the images and one new annotator labelled them, to compare agreement. The re-labelling is not independent: from 14:32 UTC, after it began, he knew his original answers said "no" less often on named absent classes; [n_after] of [J_PI2] answers came later. It enters no primary analysis. The new annotator, [Q2 facts, ≤ 15 words], labelled on the investigator's computer[attestation clause, short]. The analyses were registered (commit [id]) at [k] lines of that file; its hash is recorded, and that nobody else had read it rests on trust. No registered verdict changes."

**Fixed variants:**
- **Registered before the new annotator's first session** (the expected case; Part I R.10 (d); CC-612 J06). Long form: "the new annotator's answer file then held [k] lines (each answer or change of answer is one line) for [J] questions, and its SHA-256 is recorded in that commit; that nobody but the new annotator had read it is a custody statement, kept on trust" is replaced by "before the new annotator's first session; that nobody but the new annotator read the new answers before both annotators had finished is a custody statement, kept on trust". Short form: "at [k] lines of that file; its hash is recorded, and that nobody else had read it rests on trust" is replaced by "before the new annotator's first session; that nobody else read the answers before both finished rests on trust" (24 words for that sentence against 26).
- **Attestation clause** (A2-12 b). Long form, all sessions attested on time: ", and was told nothing about the study, its hypotheses or results (the investigator's written statement after each session)"; otherwise: "; for [m] of [S] sessions the investigator's statement or the annotator's account [was missing / reported a departure], and those sessions' answers are reported as post hoc". Short form: ", told nothing about the study (statements after each session)" or "; [m] of [S] sessions lack a timely statement and are reported post hoc".
- **Q2 not answered:** "[Q2 facts]" becomes "whose relation to the authors is not reported".
- **Proposal clause:** printed only if Q4 gives a time; otherwise left out.
- **PI2 unfinished at its deadline:** "the investigator re-labelled [k] of [J] questions" replaces the count clause.
- **Fallback** (Section 12): the paragraph is still printed in S11, without the registration sentence, and with "the new annotator did not finish by the registered deadline" (N-10).

### 11.2 H-C3a (N1, N-07)

- **LEAN.** Long: "On verified-absent controls, the original answers lean towards yes on named absent classes relative to the new annotator: their named-minus-unnamed gap is larger by [Δ_N] [CI], and the same holds for the gap scaled by each annotator's named-present gap, on both the probit and the logit scale ([Ψ^probit] [bound]; [Ψ^logit] [bound]), which a general difference between the two in strictness or in discrimination would not produce. These are two particular annotators, the new annotator is a reference and not the truth, and the comparison has low power. This analysis is exploratory; its rule had a power of about 0.10 against a lean of 0.52 SD."
  [M ≤ 40]: "Exploratory: relative to the new annotator, the original answers lean towards yes on named absent classes ([Δ_N] [CI]); the scaled contrast, which a general difference in strictness or discrimination would leave at zero, is above zero ([Ψ] [bound])."
- **NOT SEPARATED.** Long: "The original answers' named-minus-unnamed gap exceeded the new annotator's by [Δ_N] [CI]. This can come from a lean towards yes on named classes, or from a general difference between the two annotators in strictness or in discrimination, which the near-zero yes-rate on unnamed classes turns into a larger gap; with [n] unnamed controls these data cannot tell them apart (scaled contrast [Ψ] [bound])."
  [M ≤ 40]: "Exploratory: the original answers' naming gap exceeded the new annotator's by [Δ_N] [CI]; a lean or a general difference in strictness or discrimination can produce this, and these data cannot tell them apart."
- **NOT SEPARATED (floor).** Long: "The original answers' named-minus-unnamed gap exceeded the new annotator's by [Δ_N] [CI]; [the new annotator / the original answers / neither] said yes to any unnamed control, so the scaled contrast rests on a correction for zero counts and is not read, and the difference is not attributed."
  [M ≤ 40]: "Exploratory: the original answers' naming gap exceeded the new annotator's by [Δ_N] [CI]; with no yes on unnamed controls from [one annotator / both], the difference cannot be attributed."
- **NO DIFFERENCE DETECTED.** Long and [M ≤ 25]: "Exploratory: the two annotators' naming gaps did not differ detectably ([Δ_N] [CI]); the study was not powered to show equivalence."
- **NEW ANNOTATOR HIGHER** (m5, V-08). Long and [M ≤ 35]: "Exploratory: the new annotator's naming gap exceeded the original answers' ([Δ_N] [CI]). This gives no sign of a lean in the original answers; a more lenient new annotator can produce it."
- **Always follows.** Long: "On every question, named or unnamed, both annotators were shown a class and its hint, so this comparison cannot separate errors of the Open Images labels from ambiguity both share, nor measure a bias from being shown a class (Penquitt et al., 2026)."
  [M ≤ 20]: "Both annotators saw each class with its hint; shared ambiguity and a bias from seeing a class are not measured."

### 11.3 H-C3b (first in the main text, V-11)

- **PASS.** Long: "With the new annotator's answers completing the gold, the label-gold F1 slope stays positive on both backbones ([b_F] [bound]; [b_F] [bound]); the slope moved by [Δb_F] [CI] and [Δb_F] [CI]. On the first backbone the sign holds over every completion, so only the bound is informative there."
  [M ≤ 45]: "With the new annotator's answers completing the gold, the F1 slope stays positive on both backbones ([b_F] [bound]; [b_F] [bound]), moving by [Δb_F] [CI] and [Δb_F] [CI]."
- **FAIL.** Long: "With the new annotator's answers, the completed slope on the [backbone] is [b_F] [CI]: its positive sign under the original answers does not hold under the new annotator's completion. The registered verdict H1[a/b/c] is unchanged."
  [M ≤ 45]: "With the new annotator's answers, the completed slope on the [backbone] is [b_F] [CI]: its positive sign does not hold under that completion. The registered verdict is unchanged."
- **INCONCLUSIVE.** Long and [M ≤ 45]: "With the new annotator's answers, the completed slope on the [backbone] is positive ([b_F]) but its lower bound ([bound]) does not exceed 0, so the sign is not confirmed under that completion. The registered verdict is unchanged."
- **INCONCLUSIVE (remainder).** Long and [M ≤ 45]: "With the new annotator's answers, the completed slope on the [backbone] is positive at the registered value but not at [one / both] end[s] of the unsettled mentions ([b_F]), so the sign is not confirmed. The registered verdict is unchanged."
- **Pinned range**, item (b). [M ≤ 30]: "On the first backbone the slope's sign holds over every completion of the unsettled mentions ([+2.31, +23.65]), so only its bound can change there."

### 11.4 H-C3c (N3, N5, N6, N-07)

- **SETTLED.** Long: "The tipping value of H1a, [ε₀*], exceeds the upper bound of the original answers' yes-rate on named absent controls, [r̄], which bounds their false-yes rate whatever share of those controls is truly present; assuming that error rates on targets equal those on controls and that one error rate holds for all systems, the label error the controls allow cannot reverse H1a (post hoc). [Pointer:] Error rates that differ between systems are treated in S11 (the rates measured by naming source [lie inside / were not measured against] the tipping contour)."
  [M ≤ 40]: "The control questions bound the original answers' false-yes rate below H1a's tipping value ([r̄] < [ε₀*]), for one error rate common to all systems and equal on targets and controls (post hoc)."
- **SETTLED FOR A COMMON RATE ONLY.** Long: "… as SETTLED, but the rates measured by the source that named the class reach the tipping contour of a rate that differs between short and detailed captions, so the bound settles H1a only for a rate common to all systems."
  [M ≤ 40]: "The control questions bound a common false-yes rate below H1a's tipping value ([r̄] < [ε₀*]), but the rates measured by naming source reach the tipping contour for rates that differ by system (post hoc)."
- **Not decidable within the feasible range.** Long and [M ≤ 40]: "H1a does not change for any common false-yes rate below [ε̄], the largest the data allow, and the control questions' bound [r̄] does not fall below it, so this comparison is not decidable."
- **PASS.** Long: "Assuming a dependence between the two annotators given presence of [ν_floor] (polychoric), equal error rates on the two kinds of named controls, equal error rates on targets and controls, and one error rate for all systems, the original answers' false-yes rate is estimated at [ε̂₀] (upper bound [bound]), below the tipping value of H1a, [ε₀*]; the comparison holds up to a dependence of [ν*_Z] (goodness of fit p = [p]; simulated coverage [c])."
  [M ≤ 45]: "Under a two-annotator error model with stated assumptions (S11), the original answers' false-yes rate is at most [bound], below H1a's tipping value [ε₀*], up to an annotator dependence of [ν*_Z]."
- **PASS UNDER INDEPENDENCE ONLY.** Long: "Only if the two annotators err independently given presence is the estimated upper bound [bound] below the tipping value [ε₀*]; at the registered dependence of [ν_floor] it is not, so this is not read as support."
  [M ≤ 35]: "Only if the two annotators err independently is the bound [bound] below H1a's tipping value [ε₀*]; this is not read as support."
- **FAIL.** Long: "Under an error model with stated assumptions (S11), the upper bound of the original answers' false-yes rate, [bound], reaches the tipping value of H1a, [ε₀*]: the sign may not be robust to the error estimated with two annotators. The registered verdict is unchanged."
  [M ≤ 40]: "Under a two-annotator error model with stated assumptions, the bound [bound] reaches H1a's tipping value [ε₀*]: the sign may not be robust to the error so estimated. The registered verdict is unchanged."
- **NOT ESTIMABLE.** Long and [M ≤ 40]: "The two-annotator error model could not be used ([its fit was rejected / its replicates did not converge / its interval missed its coverage target in simulation]); the control questions' bound [r̄] is printed against H1a's tipping value [ε₀*]."

### 11.5 Agreement and the κ rule (V-03, A2-05, N-06)

- **Headline agreement**, item (d). Long: "Between the investigator's original answers and the new annotator, Cohen's κ on the questions of the completed-slope check was [κ] [CI] and Krippendorff's α (nominal; one question as the unit) was [α] [CI] (raw agreement [x], PABAK [y]; intervals resample images); between his re-labelling, made after the results were known and after he was told the control contrast, and the new annotator, κ was [κ] [CI] and α [α] [CI]. Both annotators had the same practice round with Open Images answers and feedback, which may raise agreement."
  [M ≤ 45]: "Against the new annotator, the original answers give κ [κ] [CI], Krippendorff's α [α] [CI], PABAK [y]; re-labelling (made after results and control contrast were known) gives κ [κ] [CI], α [α] [CI]. Shared practice with feedback may raise both."
- **κ-rule statistic.** Long (S11): "Applied to the new annotator's answers, the registered κ rule (original answers, part-1 targets of the 150 overlap images) gives κ = [κ] [CI] (Krippendorff's α [α] [CI]) and would have [kept the verdicts / made every verdict a sensitivity analysis]; it is not applied, because the rule named a different annotator and the re-labelling plan, fixed before any new label, keeps every registered verdict as printed."
  Table 7 footer, [M ≤ 15]: "κ-rule statistic [κ] [CI] (α [α]); the rule is not applied (S11)."
- **Test-retest** (V-06; primary output P2, Part I R.4), item (g). Long form (S11), printed whatever it shows: "The investigator's re-labelling agreed with his original answers on [x] of questions (Cohen's κ [κ] [CI], Krippendorff's α [α] [CI], PABAK [y]; intervals resample images); on named absent controls [a] answers moved from yes to no and [b] from no to yes. The re-labelling was made after the results were known and, from [t_read], after he was told the control contrast, so this is not a measure of the original labels' reliability."
  [M ≤ 30]: "The investigator's re-labelling, made once results and control contrast were known, matched his first answers at κ [κ] [CI], α [α] [CI]; it cannot measure their reliability."

### 11.6 Tipping, limit, branch not taken, fallback

- **Tipping**, item (e), Table 8/9 footer. Long: "These error rates are computed from the original answers after the results were known (post hoc), for one error rate common to all systems; no registered verdict changes with them."
  [M ≤ 40]: "ε₀*: the false-yes rate at which a verdict would change (point; bound), feasible up to [ε̄₀]; computed post hoc from the original answers, for one rate common to all systems; no verdict changes."
- **Limit**, item (f). [M ≤ 40]: "These checks rest on one additional person, who labelled the first part of the base session and shared the Open Images hints and practice with the investigator; agreement between two people is not an error rate."
- **Branch (i) only:** not taken (PI-1202m). v2's "Not authorised" sentence is deleted; if a use is withdrawn before A2, its rows print "not computed (use withdrawn)".
- **Fallback.** "The new annotator did not finish part 1 by the registered deadline; every label-based result stays single-annotator and between-annotator agreement was not computed." The test-retest of the re-labelling and the disclosure paragraph then go to S11 (V-06, N-10).

---

## 12. Deadline, completion and the timing of the ruling (AU-04, AU-14, A2-06)

- **Completion** is decided only at F3 (PI2) and F4 (R3), by the pinned script, by question id against the key.
- **"Complete at the ruling"** is a conservative trigger. It fires if R3 has sent a "finished" message, or if R3's line count is at least J, whichever comes first. It is recorded at G1 **and again at F0**, by `wc -l` and `sha256sum` only.
- If the trigger has fired by F0, every C3 result carries: "registered after the new annotator had sent a 'finished' message or [k] ≥ [J] lines, but before anyone but the new annotator had read the answers". The tier stays registered unless the custody record shows a read.
- **Deadline (Q1, still unsent; A2-06).** One deadline for both annotators. Default 2027-01-31T23:59Z.
  - PI-1202m (item 19) covers label runs **after both annotators have finished**. "Finished" is never stretched to "the deadline has passed" by a coordinator reading or a judge (PI-1201a).
  - Q1 (b) asks whether, at the deadline, the two runs go ahead on whatever is finished (recommended: yes). With that yes: if R3 has answered every part-1 question of the base session, the part-1 rows run and the other rows print "not computed (incomplete)"; an unfinished re-labelling prints "the investigator re-labelled [k] of [J] questions"; if R3's part 1 is incomplete, the fallback applies.
  - Without that yes: no run at the deadline. The paper goes out with the fallback text (Q1 (a)), and the runs wait until both annotators finish.
- **Submission (V-12, N-10):** see Q1. If the paper goes out on the fallback, the disclosure paragraph is still printed in S11, with no result from the new labels.

---

## 13. Process: gates, freeze points and invocations

| Step | What | Reads | Writes | Gate before it |
|---|---|---|---|---|
| **P0** | **`R3_PROTOCOL.md` and `R3_PROTOCOL_en.md` hashed by an OPS line on the LOG; CHO_THAY's two hashes pinned (T12)** (A2-03) | the two protocol files | LOG | none; **must exist before R3's page first opens**, independent of G0 and G1 |
| S | Each R3 session, as `R3_PROTOCOL.md` fixes: the coordinator's one-server check, start and stop lines; the investigator's attestation; R3's account (A2-04, A2-11) | `ss`, `ps`, `wc -l`, `sha256sum` | LOG | P0 |
| G0 | Panel rounds until no BLOCKING or MAJOR objection (no round cap). **State at v3b:** rounds 1 and 2 ran; v3 answers round 2's 15 MAJOR findings; no round 3 ran, because the coordinator made v3b the closing pass before the registration judge. The G1 judge is told this and may send the design back to a panel round | this folder | panel files | — |
| G1 | Registration text + judge (irreversible tier, ≥ 85): ruling CC-612 (Section 21); R3's answer files recorded absent or empty before the commit (Section 21, W1); the P0 line written before R3's first session, citing this folder's protocol hashes (W2) | registration | CC ruling | G0 (ruled: Section 21, ruling 4); Q2 and Q4 defaulted until answered; item 18 ruled (Section 21, ruling 2). P0 is not a gate of G1: it follows the commit and precedes the first R3 session (W2) |
| F0 | Registration commit through the gatekeeper; R3's counts and sha logged again | — | commit | G1 |
| C1 | `c3_score.py` modes `item3` and `score`. Synthetic self-tests and mutants, including: fractional counts (M7.6) and the H2d/H3 mappings (m-H); the (0, 0) reproduction path on both comparisons (AU-06, A2-08); the file-open log of the tipping stage; the `annotator` field check; the copula checks (N4); **κ and α on hand-computed reference tables** (K3 and K2; identical answers give 1; with two complete sets, α = 1 − (1 − π)(n − 1)/n against Scott's π; a one-category table prints "not defined"; image weights equal to 1 reproduce the unweighted values); the H-C3a rule on the full scenario table of Section 18 with screen clustering from a synthetic key (N1 c, M5); **the H-C3c coverage calibration with the registered estimator** (Section 3.4; N3, m-I). Run time measured on full-size synthetic inputs (AU-24). On the investigator's PC (OPS-1202dw) or a rented host, allowlist only. | code | test record + sha | F0 |
| C2 | Code judge read; code + SHA256SUMS committed; the coverage level of Section 3.4 recorded | — | commit | C1 |
| F1 | Pins checked by sha only (table P, Section 14). The live old label files' sha256 recorded against the LOG. Name-only check that no `labels_PI2*` or `labels_R3*` exists in the old folders (AU-17). A one-time check that `~/.bashrc` holds no autostart line for any rating server (A2-04). | sha, names, `~/.bashrc` | LOG | C2 |
| F3 | PI2 finished (or the deadline path of Section 12): 444 copies, `wc -l`, sha256 | — | LOG | PI2 done or deadline with Q1 (b) = yes |
| F4 | R3 finished (or the deadline path of Section 12): 444 copies, `wc -l`, sha256; R3's server stopped and never restarted (AU-09) | — | LOG | R3 done or deadline with Q1 (b) = yes |
| A1 | Agreement only (Section 7, use (i) rows), one invocation | pinned copies, key, overlap list | `C3_ITEM3.json` + sha | **named exception under PI-1202m, CHO_THAY item 19** (licence line); F3 and F4; the one-server check shows nothing listening on 8790–8793; CORRECTIONS file closed (reason: AU-16 row of RESPONSE v2) |
| A2 | One invocation. (1) Tipping stage on the original answers only, with the (0, 0) check. (2) The H-C3c step-0 rule. (3) Every row of uses (ii) and (iii). It writes only after every check passes. | pinned copies, key, Open Images statuses, stored outputs | `C3_RESULT.json` + sha | **as A1, its own licence line**; A1 committed |
| R1 | Judge read of the result | result | ruling | A2 |
| W1 | Writer package under the gate of Section 20 | ruling | package | R1 |

- **Licence lines** copy the LIC-1202c form:
  - "PI-1202m, CHO_THAY item 19" as the investigator's authority, with the item-18 confirmation when it exists;
  - code sha, each input sha and the registration sha;
  - one invocation;
  - the one-server check: nothing listening on 8790–8793 under any process name (CC-353 gave 8792 to Paper B's pair server as well), and no other I/O-heavy job;
  - load recorded;
  - the run time measured at C1;
  - the on-FAULT rule: code only on the LOG, no rerun without a judge, and a second fault goes to the investigator;
  - "nothing to the annotators".
- **Why A1 and A2 wait for the CORRECTIONS closure (AU-16).** No C3 row uses the CORRECTIONS file (AU-11). The gate exists because the outputs, once shown, could inform corrections that are still open.
- **Order constraints.** No step reads R3's file before F4. A1 comes before A2. No output is shown to anyone still labelling.

---

## 14. CUSTODY block

**Where.** Every label, key, assignment, role file, reference, Open Images status and map, and every stored caption set stays on the **laptop**. Every label-reading step runs there, and only under PI-1202m, CHO_THAY item 19, one licence line per invocation.

**Table P: pinned inputs by row (AU-05).** The builder copies the full sha256 from the named LOG lines at G1. G1 cannot pass with a blank.

| Row(s) | File role | sha256 (prefix; full at G1) | Pinned by |
|---|---|---|---|
| H1, H2b, H2d, H3 tipping; κ-rule statistic; H-C3a, H-C3c author arm | original base answers, **scored copy** (part-1 answers given before the part-1 verdicts were told; 0 later part-1 lines) | ba362466 | LIC-1202a, LIC-1202c |
| Part-2 tipping rows | original base answers, **final copy** | d338896f | LIC-1202c |
| every base row | base key | a2cef894 | A-CERT v1.1 §3; LIC-1202a |
| top-up pooled rows | original top-up answers and top-up key | c5f655a6… (answers) and 4ef0d880… (key); full values in Part I R.7 | OPS-1128gr; PIN-1112-a-e3-topup1 |
| (0, 0) check | A-CERT part-1 result | 7492a16c | PIN-1112-a-cert-RESULT; commit 03ba1a2 (OPS-1113r) |
| (0, 0) check | A-CERT FREEZE.json | c51ea7dc | OPS-1112h; commit 8377e96 |
| (0, 0) check | part-2 result | f8f236f2 | LIC-1202c; commit 2fa8bf6 |
| (0, 0) check; part-2 tipping rows (A2-07) | FREEZE_PART2.json | e7185fca | LOG line FREEZE_PART2; commit a81a8e7 (OPS-1202ba) |
| new labels | PI2 and R3 files of both relabel folders | at F3 and F4 | LOG |
| relabel plan | plan | 81be8e9e | OPS-1202eu |
| authority | CHO_THAY question file, as answered and as read | 17cd80ed (16:10:11Z); 416f059c (17:08:00Z); 585db762 (on disk at CC-612) | recorded, not pinned (Section 21, ruling 3) |
| R3 session protocol | `R3_PROTOCOL.md`, `R3_PROTOCOL_en.md` | this folder's SHA256SUMS | the P0 OPS line |
| overlap list | 150 overlap images | 4f971966… (Part I R.7) | OPS-1111al; committed file |

F1 checks every row by sha only and stops on any mismatch.

**Never on any host (AU-07, A2-09).** C3 `custody.never_on_run_host` and `audit_hook.refuse_paths` copy the A-FAM lists **from the final A-FAM registration JSON** (6ec2d026, committed at bbf49ee, OPS-1202fq; Part I R.7), by sha, not from PREREG §13.3 alone. That JSON adds the seven label-session `refuse_paths` of OPS-1202fl, including Paper B's tracked `b_pref_labels` key and labels. The C3 additions:
- the CORRECTIONS file;
- `RELABEL_PLAN_*`;
- the folders `xm600_relabel_base` and `xm600_relabel_topup`, by name;
- `labels_*.jsonl` and `practice_*.jsonl` anywhere;
- every pinned copy of table P;
- `C3_*` outputs;
- `overlap_images*.txt`.

The G1 set-comparison check of A-FAM (item 17) is copied.

**The audit hook** refuses a write-mode open of **every** path of table P wherever it lives, of every path component `vsps_labels*`, `.vsps_sealed` and `topup1`, and of the A-FAM `audit_hook.refuse_paths`.

**R3 session protocol (AU-08, A2-03, A2-04, A2-11): a separate file.**
- The protocol is `R3_PROTOCOL.md` (plain Vietnamese, for the investigator) with `R3_PROTOCOL_en.md` (English copy) in this folder. **It takes force from its own OPS line (P0), which the coordinator writes before R3's page first opens**, independent of G1. The registration cites that line. If R3 arrives before the line exists, the session waits.
- It is PI-facing, so it names no control quantity and no hypothesis (INC-1202c). R3 never sees it; R3 sees only the messages in its marked block.
- **What it fixes**, in summary:
  - (a) **instructions in writing**: the existing written guideline and the practice round, plus the fixed messages to R3, handed over as written, never paraphrased aloud; the coordinator names the guideline file and its sha256 in the P0 line;
  - (b) **who starts the page**: the coordinator starts R3's server (`--annotator R3`, port 8792) and writes the start and stop lines; the investigator writes only the attestation;
  - (c) **the one-server check** at every R3 session start: nothing listens on 8790, 8791, 8792 or 8793 before R3's server starts, then exactly one `tools/obj_rater/server.py` process runs, with `--annotator R3`, `--dir` of the relabel folder and `--port 8792`; `~/.bashrc` holds no autostart line for a rating server; the sha256 and `wc -l` of `labels_PI2.jsonl` are logged before and after and must be unchanged. A session that fails the check does not start. The same check runs in reverse before every PI2 session. **The PI2 page is never open while R3 works**;
  - (d) **what the investigator may and may not do or say**, breaks, the practice round first, and the end of a session;
  - (e) **attestation** within 24 hours, naming what was not said ("nothing about named or unnamed classes, the hidden check questions, the study's hypotheses or any result"), and R3's written account within 72 hours;
  - (f) **consequence**: a session without its attestation or account on time, or with an adverse one, is reported with the departure disclosed and labelled post hoc (Q5 default).
- **(e′) Annotator field.** The scorer checks that every line's `annotator` field equals the file's id, and stops otherwise.
- **The shared laptop.** R3 keeps only the labelling page open. The paper says that R3 labelled on the investigator's computer.

**Reading before both finish (AU-09).**
- The investigator does not read R3's answers, or R3's page state, until **both F3 and F4**. He is asked to confirm this in his own words (Q5).
- R3's server is not restarted after F4. Any later lines are ignored and counted.
- The paper says this was a commitment on trust.

**During labelling.** Anyone else may read only the line count and sha256, logged at the end of each session. No C3 output exists before F4.

**The role file** is read only by pinned scripts. The investigator does not open it, and R3 never has access to it.

**Old files (AU-17).**
- `labels_PI*` and `labels_R2*` are never written. Their sha256 is checked at F1 and F4.
- Recommendation: the old files are set to mode 444 by someone allowed to touch them (T-item).
- The earlier rater's files are not read by any C3 step.

**Practice first (AU-19).** Answers given before the practice round are counted and used unchanged, in the CC-566 form, and disclosed.

**Consent and release (AU-21).** These are Q7; `R3_PROTOCOL.md` carries the consent text recommended in Q7 (a). Timing fields (`t_server`, `ms_on_screen`) appear in no output and in no public copy (PI-1202h item 3). The only exception is the t_read split counts of Section 8, printed as counts.

**No test look.** XM3600-600 is development data.

**Outputs** hold aggregates only. Cells below 5 print "< 5".

---

## 15. What is new and what is assembly (V-04, m2, m-K)

**Prior work, cited and not claimed:**
- Dawid and Skene (1979); Hui and Walter (1980); Goodman (1974); Rogan and Gladen (1978); Byrt et al. (1993).
- Vacek (1985); Lash, Fox and Fink (2009). (to verify)
- Penquitt et al. (2026); RePOPE; NAME-Bench.
- Royle and Link (2006) and Miller et al. (2011): false positives anchored by certain detections. Here the Open Images verified-present controls play that role.
- Masten and Poirier (2020), cited only for ν*_Z.
- Regression with a misclassified response: Neuhaus (1999); Hausman, Abrevaya and Scott-Morton (1998); Magder and Hughes (1997); Carroll et al. (2006). (to verify)
- Blinded against non-blinded outcome assessors: Hróbjartsson et al. (2012). (to verify)
- Assessor error in IR evaluation: Carterette and Soboroff (2010); Webber et al. (2010; to verify).
- The ADV-04 post hoc tipping analysis.
- Differential item functioning, uniform and non-uniform: Swaminathan and Rogers (1990); Holland and Wainer (1993). (to verify)
- Agreement coefficients: Cohen (1960); Krippendorff (2004) and Hayes and Krippendorff (2007) for α; Gwet (2008). (to verify, except Cohen)

**Used here, not claimed as new:**
- (C3-2), a direction check;
- the difference in naming gaps between an author-annotator and a new annotator told nothing about the study: a blinded-versus-non-blinded assessor contrast;
- the latent-scale contrast Λ, a difference in differences on a threshold model (a uniform-DIF contrast);
- the contrast Ψ, a ratio of gaps on a link scale that a location–scale change leaves unchanged, used to set a lean apart from a discrimination difference (the non-uniform-DIF confound). It is a DIF-style contrast used here, not a contribution.

**The only claim:** the measurement, for this gold and these two annotators, of the completed slope under a new annotator's completion (H-C3b, Δb_F), together with the tipping values of every registered label-based verdict of Paper A, set against the error rate the hidden checks allow. The abstract never calls it a "method" (R_venue round 2).

---

## 16. Risks, and the attack each answers

| # | Risk | Answer |
|---|---|---|
| 1 | (I1) fails: shared ambiguous hints | PASS read at ν_floor = 0.5; PASS UNDER INDEPENDENCE ONLY otherwise; fit rejection makes the latent rows descriptive; ν*_Z to 0.9; model-free step 0 and Δb_F need no (I1) |
| 1b | The latent bound under-covers | C1 coverage calibration with the registered estimator and a fixed consequence (Section 3.4); non-converged replicates count as +∞ |
| 2 | (I2) fails | the (I2) sensitivity row (ε₁ of truly present named-absent items fixed in turn); fit check; latent part conditional |
| 3 | Transport (I5) | stated beside every ε₀* comparison; route difference with interval (m10) |
| 4 | Strictness or lower discrimination read as a lean (N1, N2) | Ψ on two links with the foil floor; simulated false LEAN ≤ 0.031 over every location–scale scenario (0.033 given the author's counts), ≤ 0.014 under lower discrimination (0.012) (Section 18) |
| 4b | Error that differs by system | SETTLED and PASS name one rate for all systems and become "FOR A COMMON RATE ONLY" when the naming-source point passes the differential contour (N6) |
| 5 | Unsure shift | ordinal definition; doubly settled version; McNemar split |
| 6 | Low power of LEAN | stated; C3's weight on H-C3b and Δb_F; NOT SEPARATED is the expected wording |
| 7 | PI2 design-informed | t_read = min(14:32:40Z, his time) (INC-1202c); PI2 never a primary arm; descriptive and in S11 only |
| 8 | R3's identity and session | Q2; `R3_PROTOCOL.md` on the LOG before R3's first session; one-server check; attestation naming what was not said |
| 8b | R3 sees the re-labelling on the shared laptop | nothing listening on 8790–8793 before R3's server starts; PI2 page never open while R3 works; `~/.bashrc` autostart checked |
| 9 | Roles recoverable from the page | T2, widened (AU-18) |
| 10 | The new labels used beyond what the investigator said | Section 0a: PI-1202m quoted with items 18 and 19; one numbered confirmation asked; the G1 judge rules on the reading if it has not arrived |
| 11 | A label run crashes the laptop during a rating session | A1 and A2 only after F3 and F4; no listener on 8790–8793 |
| 12 | Tipping not reproducing the registered computation | (0, 0) check is a fault (Section 6.4) |
| 13 | Paper growth | writer gate (Section 20) |

---

## 17. Changes

**From v2.** One row per round-2 finding, and per round-1 finding marked "partly closed", in `RESPONSE.md`. In short:
- H-C3a: Ψ on two links with the foil floor replaces Λ in the LEAN rule; a fifth source (discrimination) in Section 3.3; the prediction withdrawn; the discrimination signs printed;
- H-C3c: the dependence floor, the copula completion, the fit-rejection, convergence and coverage rules, the fixed tipping value, its ε₁ and the off-grid case, and the common-rate wording;
- authority (PI-1202m with items 18 and 19), the exposure time (INC-1202c), and the R3 protocol as a separate file with its own LOG line;
- paper text: short forms with word counts that close under the gate; the disclosure leads with the hashed plan; the headline agreement is the original answers against the new annotator; "blind" is restricted.

**From v3 (the closing pass v3b, no new review round).** The H-C3a simulation rerun in full (1,000 × 400 in all six grids) and every figure replaced from it; the reviewer's candidate rule computed on the same data sets and compared (Section 3.5); separation and power stated; Krippendorff's α beside every κ with fixed category sets, image-bootstrap intervals and C1 self-tests (Sections 1, 7, 13); the review status stated plainly (header, Section 13 G0). No rule, reading, gate or fixed sentence of v3 changed, except the agreement sentences, which gain α. One record in `RESPONSE.md`, section "Closing pass v3b".

**Kept from v2 (not challenged):** the three-category primary model and its 6 df; δ_c removed; F2 folded into A2; the (0, 0) reproduction check; table P; the outcome-by-place table; the κ-rule statistic and its non-application; the primary arms off PI2; the naming-source split; the image bootstrap and its streams.

---

## 18. Implementation details (concrete values)

**Sessions and counts** (paper Section 6.7.1 and S11.9):
- **Base session:** 4,483 questions.
  - Part 1: 2,233 questions, of which 1,790 are targets and 443 are controls. The controls are 200 named present, 143 named absent and 100 unnamed absent.
  - Part 2: 2,100 questions.
  - Part 3: 150 repeats.
- **Top-up session:** 1,755 questions, whose answer file holds 1,759 lines (S11.9 l.692).
  - The top-up control counts 43/48/31 and the repeat counts 50/46 are **UNSOURCED in the paper text** (AU-12). The builder cites file::key from the top-up registration at G1.
  - The 1,537 targets are DERIVED.
  - A2 checks every count against the key before any statistic. A mismatch is a fault, corrected by a judge-read note.
- **Original control answers** (Table 7, sec7 l.164–167): named absent Y 32, N 75, U 36; foils Y 2, N 96, U 2; named present Y 187, N 4, U 9.
- **DERIVED:** ε̂₁,PI = 4/191; r_PI(an) = 32/107 = 0.299; r_PI(au) = 2/98.

**Registered values** (sec7 l.181–198, Table 9):
- H1a on the second backbone: b_F = +11.41 [+9.23, +13.37].
- First backbone: +17.37 [+15.55, +19.24].
- Brackets: H1b [+5.83, +20.13] and H1c [+1.97, +14.78].
- Pinned ranges over every completion: [+2.31, +23.65] (first backbone) and [−4.68, +21.42] (second backbone).
- The H2b, H2d and H3 values are as in v1 Section 18.
- **Streams:** as v1 Section 18, unchanged.

**New bootstraps:** B = 2,000 multinomial image weights, `default_rng(0)`, over the sorted image ids of the session. B_fit = 1,000 parametric replicates for the goodness of fit.

**Grids:**
- ε₀ ∈ {0.00, 0.01, …, 0.60}, with the feasible ceiling marked;
- ε₁ ∈ {0, 0.021, 0.05, 0.10, 0.15, 0.20};
- ν_Z ∈ {0, 0.1, …, 0.9}, on Z = 0 only and on both classes; ν_floor = 0.5;
- the differential surface: ε₀,short and ε₀,detailed each in {0.00, 0.05, …, 0.60}.

**Latent class:**
- 20 fixed starts (seed 0);
- convergence when the change in log-likelihood is below 1e-9, or after 5,000 iterations;
- a non-converged replicate counts as +∞; NOT ESTIMABLE (convergence) above 10% non-convergence or when the bound is +∞;
- goodness of fit: NOT ESTIMABLE (fit rejected) when p < 0.05 at ν_floor.

**Agreement:** per-lexicon-class κ and α (K3) for classes with at least 20 doubly settled questions; "< 5" cells; the image bootstrap above for every κ and α interval; the 1% rule for degenerate replicates (Section 7).

**Synthetic operating characteristics of H-C3a (`sim/power_sim_v3.py`, seed 20261203; N1, N2, m-D).**
- Scenarios are relative to the original annotator's published rates. Shifts are in latent SD; logit shifts are 1.7 logits per SD; σ is the ratio of the new annotator's latent SD to the original annotator's (lower discrimination when σ > 1). "Lean" shifts the new annotator stricter on named cells (an and np), or on an only ("absent_only"); "plus_discrim" adds a location–scale change.
- **"unc"** means both annotators are drawn: these are the error rates of the registered interval, which resamples items in both arms, and they lead (m-D). **"cond"** means the author's answers are fixed at the published counts: the predictive figures "given the author's published counts".
- Item correlation ρ. **1,000 data sets per cell in all six grids** (ρ ∈ {0, 0.3, 0.5}, both arms drawn and given the author's counts; the two mixture scenarios with both arms drawn only), rerun in full in v3b; B = 400 percentile bootstrap replicates of item pairs within each of the cells an, au and np; +0.5 on every count; MC SE in brackets.
- Reproduce: `python3 -I -B power_sim_v3.py lean RHO COND 1000 400 OUT SCENARIOS…` per chunk (24 chunks `sim/lean_rho{0.0,0.3,0.5}_cond{0,1}_p{1..4}.json`, seven scenarios each, in the order printed by `list`), then `python3 -I -B power_sim_v3.py table sim/lean_rho*_cond*_p*.json`, which prints the first two tables below (`sim/table_v3.md`). The third table (`sim/maxima_v3b.md`) is the maximum or range of each rule over scenario groups and all three ρ: `python3 -I -B maxima_v3b.py lean_rho*_cond*_p*.json`, which reads only those JSON files. Seeds are per scenario, so chunking does not change any row; the 54 rows at ρ = 0.3 equal the v3 writer's first runs (Section 0).

**P(LEAN) under the registered rule v3** ("no-rate np" is the new annotator's mean no-rate on named-present controls, both arms drawn, ρ = 0.3, against 0.021 for an annotator like the original):

| New annotator | unc rho 0 | unc rho 0.3 | unc rho 0.5 | cond rho 0 | cond rho 0.3 | cond rho 0.5 | v2 rule, unc 0.3 | no-rate np |
|---|---|---|---|---|---|---|---|---|
| same_as_author | 0.004 (0.002) | 0.007 (0.003) | 0.004 (0.002) | 0.002 (0.001) | 0.000 (0.000) | 0.003 (0.002) | 0.013 | 0.021 |
| stricter_0.3_probit | 0.002 (0.001) | 0.007 (0.003) | 0.010 (0.003) | 0.000 (0.000) | 0.001 (0.001) | 0.003 (0.002) | 0.031 | 0.044 |
| stricter_0.3_logit | 0.019 (0.004) | 0.009 (0.003) | 0.021 (0.004) | 0.006 (0.002) | 0.008 (0.003) | 0.010 (0.003) | 0.048 | 0.035 |
| stricter_0.5_probit | 0.003 (0.002) | 0.004 (0.002) | 0.014 (0.004) | 0.000 (0.000) | 0.001 (0.001) | 0.001 (0.001) | 0.044 | 0.066 |
| stricter_0.5_logit | 0.010 (0.003) | 0.020 (0.004) | 0.022 (0.005) | 0.006 (0.002) | 0.011 (0.003) | 0.011 (0.003) | 0.063 | 0.050 |
| stricter_0.8_probit | 0.005 (0.002) | 0.007 (0.003) | 0.003 (0.002) | 0.001 (0.001) | 0.003 (0.002) | 0.006 (0.002) | 0.086 | 0.120 |
| stricter_0.8_logit | 0.027 (0.005) | 0.022 (0.005) | 0.029 (0.005) | 0.012 (0.003) | 0.014 (0.004) | 0.026 (0.005) | 0.099 | 0.085 |
| stricter_1.0_probit | 0.007 (0.003) | 0.009 (0.003) | 0.007 (0.003) | 0.005 (0.002) | 0.005 (0.002) | 0.008 (0.003) | 0.129 | 0.172 |
| stricter_1.0_logit | 0.021 (0.004) | 0.020 (0.004) | 0.031 (0.005) | 0.016 (0.004) | 0.023 (0.005) | 0.033 (0.006) | 0.150 | 0.123 |
| lenient_0.3_probit | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) | 0.000 | 0.010 |
| lenient_0.3_logit | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) | 0.000 | 0.013 |
| lenient_0.5_probit | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) | 0.000 | 0.005 |
| lenient_0.5_logit | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) | 0.000 | 0.008 |
| discrim_s1.3_d0.0_probit | 0.004 (0.002) | 0.005 (0.002) | 0.010 (0.003) | 0.001 (0.001) | 0.004 (0.002) | 0.004 (0.002) | 0.020 | 0.061 |
| discrim_s1.3_d0.5_probit | 0.009 (0.003) | 0.005 (0.002) | 0.003 (0.002) | 0.003 (0.002) | 0.005 (0.002) | 0.005 (0.002) | 0.118 | 0.130 |
| discrim_s1.5_d0.0_probit | 0.010 (0.003) | 0.004 (0.002) | 0.007 (0.003) | 0.004 (0.002) | 0.009 (0.003) | 0.007 (0.003) | 0.016 | 0.093 |
| discrim_s1.5_d0.5_probit | 0.006 (0.002) | 0.006 (0.002) | 0.010 (0.003) | 0.002 (0.001) | 0.005 (0.002) | 0.007 (0.003) | 0.220 | 0.168 |
| discrim_s1.5_d0.7_probit | 0.009 (0.003) | 0.006 (0.002) | 0.007 (0.003) | 0.003 (0.002) | 0.001 (0.001) | 0.005 (0.002) | 0.254 | 0.205 |
| discrim_s1.5_d0.5_logit | 0.010 (0.003) | 0.011 (0.003) | 0.014 (0.004) | 0.006 (0.002) | 0.012 (0.003) | 0.011 (0.003) | 0.201 | 0.131 |
| lean_0.3_named | 0.029 (0.005) | 0.041 (0.006) | 0.051 (0.007) | 0.012 (0.003) | 0.027 (0.005) | 0.032 (0.006) | 0.114 | 0.043 |
| lean_0.52_named | 0.105 (0.010) | 0.103 (0.010) | 0.114 (0.010) | 0.069 (0.008) | 0.100 (0.009) | 0.122 (0.010) | 0.243 | 0.068 |
| lean_0.52_absent_only | 0.255 (0.014) | 0.267 (0.014) | 0.318 (0.015) | 0.267 (0.014) | 0.292 (0.014) | 0.377 (0.015) | 0.220 | 0.021 |
| lean_0.52_plus_discrim_s1.3_d0.5 | 0.064 (0.008) | 0.056 (0.007) | 0.081 (0.009) | 0.047 (0.007) | 0.069 (0.008) | 0.084 (0.009) | 0.423 | 0.249 |
| lean_0.52_plus_discrim_s1.5_d0.5 | 0.064 (0.008) | 0.073 (0.008) | 0.096 (0.009) | 0.064 (0.008) | 0.079 (0.009) | 0.093 (0.009) | 0.628 | 0.281 |
| named_yes_to_unsure | 0.075 (0.008) | 0.054 (0.007) | 0.083 (0.009) | 0.040 (0.006) | 0.055 (0.007) | 0.083 (0.009) | 0.071 | 0.021 |
| uniform_more_unsure | 0.013 (0.004) | 0.008 (0.003) | 0.009 (0.003) | 0.003 (0.002) | 0.002 (0.001) | 0.003 (0.002) | 0.019 | 0.010 |
| stricter_0.5_probit_mixture15 | 0.000 (0.000) | 0.000 (0.000) | 0.001 (0.001) | - | - | - | 0.028 | 0.067 |
| discrim_s1.5_d0.5_probit_mixture15 | 0.003 (0.002) | 0.003 (0.002) | 0.007 (0.003) | - | - | - | 0.175 | 0.167 |

**The rule variants on the same data sets** (both arms drawn, ρ = 0.3; panel_candidate also given the author's counts): **panel_candidate** is R_method round 2's candidate (v2's rule, Λ on both links, with Ψ^probit and the foil floor); v3L adds Λ on both links to v3; v3_probit_only drops Ψ^logit from v3 and has no Λ, so it is **not** the reviewer's candidate (v3's RESPONSE called it that; corrected in v3b); v3_no_floor drops the foil floor. "floor failed" is the share of data sets in which some annotator gave no Y on foils.

| New annotator (unc, rho 0.3) | v3 | panel_candidate (unc / cond) | v3L | v3_probit_only | v3_no_floor | NOT SEPARATED (floor) | floor failed |
|---|---|---|---|---|---|---|---|
| same_as_author | 0.007 | 0.006 / 0.000 | 0.006 | 0.007 | 0.011 | 0.004 | 0.228 |
| stricter_0.3_probit | 0.007 | 0.007 / 0.002 | 0.005 | 0.017 | 0.019 | 0.012 | 0.468 |
| stricter_0.3_logit | 0.009 | 0.006 / 0.008 | 0.005 | 0.029 | 0.034 | 0.025 | 0.383 |
| stricter_0.5_probit | 0.004 | 0.001 / 0.002 | 0.001 | 0.014 | 0.026 | 0.022 | 0.654 |
| stricter_0.5_logit | 0.020 | 0.019 / 0.008 | 0.013 | 0.061 | 0.049 | 0.029 | 0.481 |
| stricter_0.8_probit | 0.007 | 0.013 / 0.003 | 0.006 | 0.034 | 0.041 | 0.034 | 0.828 |
| stricter_0.8_logit | 0.022 | 0.021 / 0.012 | 0.017 | 0.079 | 0.078 | 0.056 | 0.662 |
| stricter_1.0_probit | 0.009 | 0.009 / 0.006 | 0.007 | 0.033 | 0.072 | 0.063 | 0.897 |
| stricter_1.0_logit | 0.020 | 0.026 / 0.020 | 0.016 | 0.110 | 0.100 | 0.080 | 0.707 |
| lenient_0.3_probit | 0.000 | 0.000 / 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.137 |
| lenient_0.3_logit | 0.000 | 0.000 / 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.145 |
| lenient_0.5_probit | 0.000 | 0.000 / 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.134 |
| lenient_0.5_logit | 0.000 | 0.000 / 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.138 |
| discrim_s1.3_d0.0_probit | 0.005 | 0.006 / 0.004 | 0.005 | 0.006 | 0.011 | 0.006 | 0.143 |
| discrim_s1.3_d0.5_probit | 0.005 | 0.015 / 0.010 | 0.005 | 0.015 | 0.017 | 0.012 | 0.184 |
| discrim_s1.5_d0.0_probit | 0.004 | 0.005 / 0.009 | 0.004 | 0.005 | 0.009 | 0.005 | 0.136 |
| discrim_s1.5_d0.5_probit | 0.006 | 0.013 / 0.006 | 0.006 | 0.013 | 0.016 | 0.010 | 0.144 |
| discrim_s1.5_d0.7_probit | 0.006 | 0.013 / 0.007 | 0.006 | 0.013 | 0.014 | 0.008 | 0.166 |
| discrim_s1.5_d0.5_logit | 0.011 | 0.022 / 0.020 | 0.011 | 0.022 | 0.026 | 0.015 | 0.148 |
| lean_0.3_named | 0.041 | 0.049 / 0.034 | 0.035 | 0.076 | 0.080 | 0.039 | 0.244 |
| lean_0.52_named | 0.103 | 0.128 / 0.132 | 0.096 | 0.202 | 0.164 | 0.061 | 0.246 |
| lean_0.52_absent_only | 0.267 | 0.126 / 0.134 | 0.123 | 0.407 | 0.384 | 0.117 | 0.245 |
| lean_0.52_plus_discrim_s1.3_d0.5 | 0.056 | 0.139 / 0.173 | 0.056 | 0.145 | 0.096 | 0.040 | 0.214 |
| lean_0.52_plus_discrim_s1.5_d0.5 | 0.073 | 0.133 / 0.145 | 0.073 | 0.133 | 0.123 | 0.050 | 0.155 |
| named_yes_to_unsure | 0.054 | 0.029 / 0.023 | 0.026 | 0.085 | 0.101 | 0.047 | 0.246 |
| uniform_more_unsure | 0.008 | 0.004 / 0.000 | 0.004 | 0.008 | 0.021 | 0.013 | 0.487 |
| stricter_0.5_probit_mixture15 | 0.000 | 0.000 / - | 0.000 | 0.000 | 0.002 | 0.002 | 0.643 |
| discrim_s1.5_d0.5_probit_mixture15 | 0.003 | 0.005 / - | 0.003 | 0.005 | 0.010 | 0.007 | 0.152 |

**Each rule over all six grids** (maximum or range over the scenarios of a group and over ρ ∈ {0, 0.3, 0.5}; both arms drawn, with the figure given the author's counts in brackets; the strictness group includes the same-as-author scenario and the mixture scenario of strictness, the discrimination group its mixture scenario):

| Scenario group | v3 | panel_candidate | v3L | v3_probit_only | v3_no_floor | v2 |
|---|---|---|---|---|---|---|
| Strictness, leniency, unsure (max) | 0.031 (0.033) | 0.036 (0.029) | 0.024 (0.024) | 0.126 (0.140) | 0.113 (0.044) | 0.172 (0.035) |
| Lower discrimination (max) | 0.014 (0.012) | 0.034 (0.020) | 0.014 (0.012) | 0.034 (0.020) | 0.029 (0.012) | 0.262 (0.218) |
| Lean 0.52 SD, both named cells | 0.103–0.114 (0.069–0.122) | 0.127–0.160 (0.099–0.162) | 0.094–0.106 (0.064–0.116) | 0.202–0.235 (0.160–0.251) | 0.164–0.186 (0.069–0.122) | 0.228–0.276 (0.113–0.171) |
| Lean 0.52 SD, named-absent only | 0.255–0.318 (0.267–0.377) | 0.126–0.175 (0.110–0.190) | 0.123–0.172 (0.109–0.187) | 0.380–0.481 (0.455–0.591) | 0.372–0.436 (0.268–0.380) | 0.220–0.266 (0.110–0.190) |
| Lean 0.52 SD with lower discrimination | 0.056–0.096 (0.047–0.093) | 0.122–0.170 (0.119–0.200) | 0.056–0.096 (0.047–0.093) | 0.124–0.175 (0.119–0.202) | 0.096–0.136 (0.047–0.093) | 0.378–0.699 (0.285–0.659) |
| Lean 0.30 SD | 0.029–0.051 (0.012–0.032) | 0.026–0.056 (0.012–0.045) | 0.019–0.043 (0.008–0.030) | 0.065–0.095 (0.028–0.078) | 0.070–0.096 (0.012–0.032) | 0.089–0.138 (0.016–0.060) |
| Named yes to unsure | 0.054–0.083 (0.040–0.083) | 0.029–0.055 (0.017–0.045) | 0.026–0.051 (0.017–0.042) | 0.085–0.124 (0.053–0.122) | 0.101–0.139 (0.040–0.083) | 0.071–0.111 (0.018–0.047) |

**Reading of the tables.**
- **N1 closed on these scenarios.** Under lower discrimination (σ = 1.3 or 1.5, δ from 0 to 0.7, probit or logit, with or without 15% truly present items), v3 reads LEAN in at most 0.014 of data sets (0.012 given the author's counts); v2 read it in up to 0.262 (0.218). Under a true lean of 0.52 SD on both named cells, v3 reads LEAN in 0.103 to 0.114 (0.069 to 0.122): at least 7 times (5 times) its largest rate under lower discrimination. v2 gave about the same rate under the two explanations (0.228 to 0.276 against up to 0.262).
- **N2 closed on these scenarios.** Under strictness up to 1.0 SD on either link, v3 reads LEAN in at most 0.031 (0.033); v2 read it in up to 0.172 (0.035). Without the foil floor the two-link rule reached 0.113 (0.044), and with Ψ on the probit link only, 0.126 (0.140).
- **The largest null rate over all six grids is 0.031** with both arms drawn (MC SE 0.005) and **0.033** given the author's counts (MC SE 0.006), both under the most extreme logit strictness tried (1.0 SD, ρ = 0.5): above the nominal 0.025 by about 1.2 and 1.3 MC SE. Risk 4 of Section 16 cites these maxima.
- **Power** (Section 3.5): a lean of 0.52 SD on both named cells, 0.103 to 0.114 (0.069 to 0.122); on named-absent items only, 0.255 to 0.318 (0.267 to 0.377); with lower discrimination as well, 0.056 to 0.096 (0.047 to 0.093); 0.30 SD, 0.029 to 0.051 (0.012 to 0.032). The power is low, as stated in Section 4.
- **The reviewer's candidate** has more power against a lean on both named cells and against a lean with lower discrimination, less against a lean on named-absent items only, and false-LEAN rates up to 0.036 under strictness and 0.034 under lower discrimination; v3 is kept for the reason given in Section 3.5.
- **Named yes → unsure** reads LEAN in 0.054 to 0.083 (0.040 to 0.083), which the design accepts (Section 3.5).
- **Leniency** never reads LEAN (0.000 in every grid): the ceiling of the named-present cell moves Ψ away from LEAN, so no ceiling rule is needed.

**Simplifications (M5), unchanged from v2:** items are independent (no screen clustering, because the number of controls per screen is in the key, which no design writer may open); cells are resampled separately; base-session counts only. The registered analysis uses the image bootstrap. The registration's own simulation at C1 reruns this table with the registered code, adds clustering from a counts-only histogram of controls per screen written from a synthetic key, and is checked at A2 against the true histogram.

**The v2 rule tables** (v2 `sim/power_lean_*.json`, frozen) are superseded by the tables above. The v2 rule's figures quoted in this design come from those JSONs or from the v2 column above.

**H-C3b (analytic; v2 `sim/power_hc3b.json`, frozen, unchanged).** This assumes the new completion has the registered interval width. The probability of PASS for the bound part stays at or above 0.8 until the point moves down by:
- **8.15 to 8.45** on the second backbone (Holm k = 2 to k = 1);
- **14.47 to 14.73** on the first.

The remainder-end part is not simulated. It depends on R3's unsure rate on targets, whose worst case is the pinned range.

**H-C3c latent row: what is known, and what C1 must show (N3, m-I).**
- v2 (`power_hc3c.json`, frozen): at ν_Z = 0, correctly specified, 2 × 2 collapse, one EM start, 185 and 90 doubly settled named-present and named-absent controls, true ε₀,PI = 0.25, 500 data sets with B = 200: mean estimate 0.249; mean 97.5% upper bound 0.350, against 0.418 for the model-free bound.
- Panel round 2 (R_method N3; the same 2 × 2 model with a bivariate-Bernoulli dependence; 300 data sets, B = 200, MC SE about 0.014): share of data sets with the upper bound below the truth 0.067 (model holds), 0.143 (binary dependence 0.2), 0.320 (0.4); 0.023 and 0.090 when truly present named-absent items are hard (ε₁ = 0.5) at dependence 0 and 0.2. **The latent bound is tighter partly because it under-covers.**
- v3 does not rerun this at the design stage with a stand-in estimator: m-I asks for the registered estimator, which is code-stage work. v3 registers the rules that make an under-covering bound unable to carry a PASS: the dependence floor, the fit-rejection rule, +∞ for non-converged replicates, and the **C1 coverage gate** with its fixed ladder and consequence (Section 3.4).
- **C1 calibration grid:** ε₀,PI ∈ {0.15, 0.25, 0.35}; ε₀,R3 ∈ {0.10, 0.25}; π(absent, named) ∈ {0.05, 0.15}; π(present, named) = 0.98; ε₁ = 0.02 (PI) and 0.04 (R3); P(U | Z) at the published U shares; ν_Z(Z = 0) ∈ {0, 0.25, 0.5, 0.7}; the cell sizes of the base session (143 named absent, 200 named present); 500 data sets per truth; B = 1,000. The target applies at ν_Z ≤ ν_floor; the rest is printed. The run time is measured and stated.
- **ν_floor = 0.5** (polychoric). At error rates 0.25 and 0.12 it implies a binary correlation of 0.27; at 0.25 and 0.25, 0.31.

**Default deadline:** 2027-01-31T23:59Z (Q1).

**File roles:**
- New labels: `~/vsps_labels/xm600_relabel_base/labels_{PI2,R3}.jsonl` and `~/vsps_labels/xm600_relabel_topup/labels_{PI2,R3}.jsonl`.
- Original labels: table P.
- Open Images: `data/xm3600/oiv7_labels.json` and `data/xm3600/vi_oiv7_map.json`.
- Registered functions: `scripts/a_cert/a_cert.py` (2e872588), imported unchanged.
- The folder name `xm600_gold` against `xm600_gold_completion` is T4.

**Outputs:** `C3_ITEM3.json` (A1) and `C3_RESULT.json` (A2), each with a `.sha256` sidecar, under `data/results/a_c3/` through the gatekeeper. There is no `C3_TIPPING_FREEZE.json`.

**References to verify:** Vacek 1985; Lash, Fox and Fink 2009; Gwet 2008; Cicchetti and Feinstein 1990; Neuhaus 1999; Hausman, Abrevaya and Scott-Morton 1998; Magder and Hughes 1997; Carroll et al. 2006; Hróbjartsson et al. 2012; Webber et al. 2010; Royle and Link 2006; Miller et al. 2011; Swaminathan and Rogers 1990; Holland and Wainer 1993; Krippendorff 2004 (Content Analysis, 2nd ed.; nominal α); Hayes and Krippendorff 2007 (bootstrap of α). None enters a registration while marked "to verify" (T8).

---

## 19. Output schema and number traceability (AU-12)

- **Schema `vsps.a_c3.v1`.** One key per placeholder of Section 11 and per cell of every printed table. The key list is written at G1, and the G1 judge checks it against Section 11.
- **`paper_map`.** In the A-FAM form (G1 item 10): each paper number maps to `file::key`.
- **W1** writes one `<!-- src: file :: key -->` comment per number and one row in `number_manifest.tsv` per number.
- **Counts.** Every count of Section 18 carries a source (file::key or LOG line) at G1. DERIVED and UNSOURCED counts are checked at A2 against the key. A mismatch is a fault.

---

## 20. Paper text: writer gate W1 and the outcome-by-place table (V-01, V-02, V-11, N-01, N-03, N-09)

**Gate.** W1 adds at most **550 words** to the main text, at most **one new table** and **no new figure**. This is paid for by moving 6.7.1, 6.7.3 and 6.7.4 to S11, as in the CONTRIBUTIONS word ledger (−2,961). A writer package over the gate is returned. Table cells (numbers and column heads) are not counted; footers are.

**Main text, Section 6.7, in this order, with the short forms of Section 11 and their counts** (the design's `sim/word_gate.py`, frozen at `~/vsps_out/a_c3_design_v3b_frozen/`, with item (g) and the margin of 40 added by CC-612, run on this file; each item is charged its longest form):

| Item | Content | Short forms (Section 11) | Charged | Cap |
|---|---|---|---|---|
| (a) | Label sets and independence: the disclosure, short form; replaces "Who labelled" and "Blinding" | 11.1 | 149 | 150 |
| (b) | Pinned-range sentence | 11.3 | 24 | 30 |
| (c) | H-C3b on both backbones, with Δb_F (PASS, FAIL, INCONCLUSIVE or INCONCLUSIVE (remainder)) | 11.3 | 38 | 50 |
| (d) | Table 7 with a new-annotator column and a row for Δ_N and Ψ; footer: headline agreement and κ-rule statistic; the H-C3a reading and the "always follows" sentence | 11.5, 11.2 | 118 | 125 |
| (e) | Tipping: two columns added to Table 8/9 for H1 only, with their footer | 11.6 | 34 | 40 |
| (e′) | H-C3c, one reading (N-01) | 11.4 | 40 | 45 |
| (f) | One limit sentence ("one additional person") | 11.6 | 36 | 40 |
| (g) | Test-retest, one sentence (P2; CC-612 J03) | 11.5 | 29 | 30 |
| | **Items** | | **468** | **510** |
| | Margin (column heads of the new table excluded; any connective words) | | | ≤ 40 |
| | **Caps + margin** | | | **550 ≤ 550** |

Every short form is within its own cap (0 over). The long forms stay in S11. The κ-rule sentence moves to S11; the main text keeps its ≤ 15-word footer (N-01 fix 2).

**S11:** the long forms of Section 11; the latent fits and assumptions; ν*_Z and the coverage record; the transport routes; the (C3-2) proof and the β rows; the frontier figure; D-C3d to D-C3j; tipping for H2b, H2d, H3 and part 2; test-retest; every PI2 row; the simulation record; the disclosure paragraph in full.

**Which places carry which sentence, by outcome.** The wording stays under the abstract rulings CC-595 and CC-597. The abstract and highlights never use "blind" and never call C3 a method (Section 11).

| Outcome | Abstract | Highlights | §1 contribution 3 | §9.1 limits |
|---|---|---|---|---|
| (i) only | **not taken (PI-1202m)** | — | — | — |
| P1 agreement (every branch except the fallback) | — | — | — (its main-text place is the Table 7 footer, item (d), with the headline short form of §11.5, already counted; no other clause) | — |
| H-C3b PASS | "(single annotator)" → "(reproduced with a new annotator's completion)" | same | same | — |
| H-C3b FAIL or INCONCLUSIVE on a backbone | the clause says the sign is not reproduced (or not confirmed) under the new annotator's completion on that backbone | same | same | same |
| A session of the new annotator without its attestation or account on time, or with an adverse one (N-03 fix 2) | no "reproduced" wording from that session's answers; those rows are labelled post hoc | same | same | the departure, one clause |
| H-C3c SETTLED or PASS | — | — | one clause: "the label error the control questions allow does not reach the tipping value of H1a, for one error rate common to all systems" (SETTLED adds "(post hoc)"; PASS adds "under stated assumptions") | — |
| H-C3c SETTLED or PASS "FOR A COMMON RATE ONLY", PASS UNDER INDEPENDENCE ONLY, not decidable, NOT ESTIMABLE | — | — | — | one sentence naming the reading |
| H-C3c FAIL | a clause: "under an error model with stated assumptions, the sign may not be robust to the error estimated with two annotators" (N-07) | — | same | same |
| H-C3a LEAN (exploratory) | "in an exploratory comparison, relative to a new annotator, the original answers lean towards yes on named absent classes" (N-07); Table 9 prints the new-annotator slope beside every original-completed slope | same | same | same |
| H-C3a NOT SEPARATED or NOT SEPARATED (floor) | — | — | — | one sentence: a difference that these data cannot attribute |
| Fallback | keeps "(single annotator)" | keeps | keeps its single-annotator text and adds nothing from C3 | the deadline sentence; the disclosure paragraph in S11 |

**Contribution 3 (N-09).** In every branch except the fallback, C3 stays part of contribution 3, whatever the outcome; a failed replication is a finding. In the fallback, contribution 3 keeps its single-annotator text, and the late re-labelling is still disclosed in S11.

---

---

## 21. Registration ruling CC-612 (written in by the judge before any new label is read; binding; where it differs from an earlier section, this section wins)

Ruling CC-612, IRREVERSIBLE tier (bar 85), one-judge read, no second reader. Part II is design v3b with the edits of R.9; Part I is the registration built by the judge from it. Full ruling: `.session_backup/2026-10-13/decisions/CC-612.txt`.

### 21.1 Rulings

1. **Primary outputs (OPS-1202gt).** The binding coordinator decision is applied: P1 agreement, P2 test-retest and P3 propagation and tipping are the primary outputs; H-C3a becomes the exploratory E-C3a with its rule unchanged (R.1, R.2, R.6). The judge re-ran one simulation chunk from scratch (`power_sim_v3.py lean 0.3 0 1000 400`, the seven scenarios of `lean_rho0.3_cond0_p3.json`, including `lean_0.52_named`; 1 min 54 s): its output is byte-identical to the frozen file. The judge also re-ran the two summary tables over the 24 frozen JSON files (`power_sim_v3.py table`, `maxima_v3b.py`): both byte-identical. The other 23 chunks were not re-run. The v3 rule reads LEAN in 0.105, 0.103 and 0.114 of data sets under a 0.52 SD lean (both arms drawn, ρ = 0, 0.3, 0.5). The Holm family {H-C3b, H-C3c} is unchanged, because H-C3a was never in it. H-C3b and H-C3c stay registered: they are the propagation rows that OPS-1202gt names under (c).
2. **The uses of the new labels (Part II §0a, item 18).** Uses (ii) and (iii) are granted for this registration. Grounds: PI-1202m answered the numbered item 18, whose printed recommendation was "(i), (ii) and (iii)", in the form PI-1202i → LIC-1202g already used; PI-1203h-goal, the investigator's own goal text, asks for "uncertainty in human-verified gold", which is what use (iii) computes. PI-1203f (23:32:14Z) was a second "Thực hiện theo khuyến nghị" while the question file before him still printed item 18 with that recommendation; its LOG reading does not list item 18, so it is cited as consistent, not as a second grant. The one-line confirmation (OPEN_ITEMS Q3) is still asked. This commit reads no label, so the grant takes effect at the A1 licence line for the agreement cells on control questions (item 18 (ii) says "với Open Images và với nhau", so those cells are use (ii); R.3) and at the A2 licence line otherwise; a narrower answer that arrives before A1 or A2 removes rows by R.3 and the branch table of §9 ("not computed (use withdrawn)").
3. **The question file (T12).** The bytes the investigator answered at 16:15:33Z are not held: 17cd80ed… was recorded by panel round 2 and 416f059c… by the v3 writer, and the file on disk at this ruling is 585db762… (mtime 2026-12-02T20:24:39Z). Items 18 and 19 in 585db762 (l.70–76) agree in content with the quotes of §0a. Table P records the three hashes as **recorded, not pinned**. The coordinator writes the T12 LOG line and keeps a hashed copy of every later revision.
4. **No round 3 (T16).** Design v3 and v3b were not read by a panel. PI-1203a (the investigator's own words against an endless loop of rounds once the output is clear) and OPS-1202ft (one closing pass, then a registration judge) are later than, and for this topic govern over, the open-ended round rule of the UML-and-panel practice. The judge read the v3 and v3b changes in their place: the Ψ rule (one chunk and both summary tables reproduced; now exploratory, so its residual size of 0.031 under extreme strictness carries no confirmatory claim); the dependence floor, fit, convergence and coverage rules (each sends an under-covering bound to a non-supportive reading; the coverage level is set at C1 by the registered estimator and checked by the code judge); the R3 protocol (both languages read in full and compared section by section; the command blocks are identical apart from comments; the server code checked, ruling 6); and the κ and α block (ruling 5). They raise no BLOCKING item beyond J01–J06.
5. **The κ and α block (now primary, never panel-read).** The coincidence form of nominal α in §1 equals 1 − D_o/D_e with D_o = Σ_{k≠l} o_kl / n and D_e = Σ_{k≠l} n_k n_l / (n(n − 1)); for two complete sets it equals 1 − (1 − π)(n − 1)/n with Scott's π, as §1 states. κ is standard. In a weighted replicate, n is the weighted total of pairable values (R.3). The degenerate rules (one-category tables; more than 1% degenerate replicates) are complete. No band word may be attached (R.3).
6. **Roles on the page (T2) and blindness to the PI's labels.** Read as code: `server.py` (e3beb936) binds the loopback address only, writes only `labels_<annotator>.jsonl` and `practice_<annotator>.jsonl` in `--dir`, and its `/state/*` endpoint returns only the started annotator's file; `build_assignment.py` and `build_topup.py` serve per question `qid` (a 12-character hash of seed, part, image and class), the class name and the hint, and per screen `sid`, `part` and `image`; `role`, `bucket` and `named_by` are written to the key only; questions within a screen are shuffled. Roles are not recoverable from the served fields; part 3 (repeats) is visible as its own part, which the paper already states. T2 is closed with this finding, disclosed for both annotators.
7. **Category set of plan item 3 (T17).** Closed by OPS-1202gv (2026-12-03T01:31:33Z): item 3 of the plan fixes no category merge. K3 = {Y, U, N} with A merged into U is the registered set of every P1 and P2 cell, with the K4 tables beside it (S11).
8. **References.** No reference was verified at source by this judge (no network). Every item marked "to verify" in Part II §15 and §18 stays unverified; it is not cited in the paper until verified at source, and until then the paper names the coefficient or rule without an author. Cohen (1960) is the only coefficient source used unmarked.
9. **What this ruling licenses.** The registration commit only. It licenses no labelling session (P0 first), no code, no self-test, no laptop invocation and no read of any label, key, assignment or result file.

### 21.2 Fixes (BLOCKING, closed in this text)

- **J01.** OPS-1202gt was not applied in the design (H-C3a registered and leading; agreement descriptive): R.1, R.2, R.6; §4, §10, §11.2, §20 edited.
- **J02.** The agreement grid "per session and per question type" was not fixed (pairs, question types, the PI copy per part, the small-cell rule): R.3.
- **J03.** The test-retest, now primary, had no α, no interval and no main-text place: R.4; §11.5 long and short forms; §20 item (g), with the margin lowered from 60 to 40 so that caps + margin stay ≤ 550.
- **J04.** Table P had blanks (top-up answers, top-up key, overlap list) that "G1 cannot pass with": R.7 gives the full sha256 of each from the LOG or the committed file.
- **J05.** The output key list was deferred to G1 (§19): R.8.
- **J06.** The disclosure had no form for the expected case, registration before the new annotator's first session: §11.1 variant; R.10 (d).

### 21.3 Fill rules and hardening (NON-BLOCKING, applied)

- **N1.** The A-FAM never-list source is the committed JSON 6ec2d026 at bbf49ee (§14 said "pending").
- **N2.** No evaluative word on κ or α; the dominant-answer clause at 0.90 (R.3).
- **N3.** The full `ss -ltnp` listing is recorded at each R3 session start; other local pages stay closed in R3's browser (R.10 (b)). The protocol bytes are unchanged.
- **N4.** The word gate was re-run on this file with item (g) and the margin of 40 (judge copy of `sim/word_gate.py`; CC-612 records the output): every short form is within its cap, items charged 468, caps 510 + margin 40 = 550 ≤ 550.
- **N5.** `R3_PROTOCOL.md` and `R3_PROTOCOL_en.md` are byte-identical to the design v3b files (6a0789c7…, efaa20aa…); the P0 line cites these values.

### 21.4 Conditions outside this text (for the coordinator)

- **W1 (BLOCKING, before the commit).** OPS-1202gv (01:31:33Z) recorded a name-only check with no `labels_R3` or `practice_R3` file in either relabel folder; it is repeated immediately before the commit, on the LOG: a line, by name and `wc -l` only, that `labels_R3.jsonl` and `practice_R3.jsonl` are absent or empty in `~/vsps_labels/xm600_relabel_base/` and `~/vsps_labels/xm600_relabel_topup/`. If either holds a line, R.10 (d) takes the variant of §12 and the commit message says so.
- **W2 (BLOCKING, before the new annotator's first session).** The P0 OPS line: the sha256 of the two protocol files of this commit and the name and sha256 of the written guideline handed to the new annotator.
- **W3 (BLOCKING).** Commit exactly the files of this folder, through the gatekeeper, with the targets of CC-612.
