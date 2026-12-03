# scripts/a_gonogo: code of registration A-GONOGO (`2026-12-03_a_gonogo`, Paper A)

This package is the code for the registration committed at 5a52bf8 (`manuscript/prereg/2026-12-03_a_gonogo/`, PREREG.md 43895574, with ruling CC-608 written in as Section 18). The folder and file names are the registered ones (PREREG 8, 11.2): `gonogo.py` with modes `run` and `selftest`, and `test_gonogo.py`. The laptop invocation the task called `--real` is `gonogo.py run`.

Nothing in this package has run on real data or in a self-test. On the laptop only three things were run: `python3 -I -B -m py_compile` on the three `.py` files and on the 34 mutated sources (CC-610 added four: 38), a static count showing that each mutant target occurs exactly once, and a 30-image smoke of the synthetic generator (`test_gonogo.py --world`). The self-tests run on the investigator's PC or a rented host (`SELFTEST_RUN.md`). Judge CC-610 then ran a spot check on the laptop, in a copy under its own folder, as its brief allowed: every group at 30 images (P at 60) and the 38 mutants; it is not the registered self-test, and its records are not G1 records.

## Files

| File | Host | What it does (registration section) |
|---|---|---|
| `gonogo.py` | laptop (`run`), test host (`selftest`) | Holds the audit hook (10.6), installed before any project import, with phases P1 and P3, parse lists, the hash-only list bound to the `check_pins` frames, an executed-closure rule, a Popen rule, read-only opens under the Python installation and the user site, and a never-list. **`run`** does the following, in order. Before the hook: the start check (CON (iv): ports 8790–8793 and `pgrep -f obj_rater/server.py`). Refusals: PREREG.md not 43895574, interpreter not `-I -B`, CON (v) environment (thread variables 2, `nice` ≥ 15, `RESCAP_RAW_TONE` unset), `g1_pins.py` not filled, any existing output or NOT_RUN. Then the caps (CON (vi)). **S0 G-CENSUS** (35 `bracket.PINS` through `bracket.check_pins`; the six sidecars against `g1_pins`; tracked P1 inputs by git blob id and sha256), `bracket.load_modules`, the executed-closure check, and **S1** (M_s from the registered matchers on captions only). **`RANKS.json`** is written once, then the phase switches to **P3**. The P3 census covers the P3-only tracked inputs. Then come both registered contexts (`bracket.s75_context`, `bracket.g2b_context`), the **S3a** M check and **anchors** A1–A5 and A7, then **S3b**: 24 cells per backbone by column substitution into the pinned draw functions, common support, coincidence checks, the 60-order attribution, P_h split and u_V, per-system φ, all leave-one-out refits, D-C1-0, the readings of 7.0–7.2 with the CC-608 J01 cuts, A_b, L_b, state, verdict, and every sentence of 7.1, 7.5, 7.8 and 18. Outputs are write-once with `.sha256` sidecars. Any cap, error or hook refusal removes the partial outputs and writes only `NOT_RUN.json` (NO VERDICT). **`selftest`** runs the same pipeline in a synthetic tree, with the hook in record mode (T9). |
| `g1_pins.py` | laptop | G1 facts that `run` reads: `SIDECAR_SHA256` (six sidecars, bytes hashed) and `EXECUTED_CLOSURE` (path → blob id, from the T9 record). Both are `None` now, and `run` refuses until the G1 builder fills them. Filling them changes this file and `SHA256SUMS`, not `gonogo.py`. |
| `test_gonogo.py` | PC or rented host | SELFTEST_PLAN T1–T13 on synthetic worlds; 38 mutants, each in its own child process; the synthetic generator (`--world`). The T7 hand tables come first in the file. They are a verbatim copy of `~/vsps_out/a_gonogo_code/work/hand_tables_T7.py` (sha256 968d8342…, written 2026-12-02T19:22:02Z before `gonogo.py` existed; stamp in `work/HAND_TABLES_STAMP.txt`; CC-608 N7). |
| `PC_TEST_FILES.sha256` | | The 28 files the test host needs besides this package: 27 tracked files at 5a52bf8 (code and the two public lexicons `chair_synonyms.txt`, `coco80_vi.json`) plus the untracked v3 evaluator, at its `bracket.PINS` sha256 24356632…. |
| `SELFTEST_RUN.md` | | Exact commands for the test host, the expected output, and what this run does not cover. |
| `SHA256SUMS` | | sha256 of every file of this folder; written last. |

Reused unchanged and only imported: `scripts/n_f1/bracket.py` (`check_pins`, `load_modules`, `s75_context`, `g2b_context`, `s75_bracket`, `g2b_bracket`, `s75_cols`, `g2b_scores`, `PINS`), `scripts/g2b/score_g2b.py` (`scores`, `ols`, `stat_slope`, `ci`, `div`, `load_runs`, `is_clean`, `mentions`, `MATCH`, `jload`, `check_pins`), and the v3 evaluator (`oi_draws_extended`, `prf_draws_extended`, `image_counts`, `_ancestors`, `objects_in`, `load_preds_file`, `ols_slope`, `PCT_LO/HI`, `EPS9`, `B_MSTAR`, `PREREG_JSON`, `xo.resolve_map`). Constants come from the pinned modules at run time.

## How each cell is computed (PREREG 4.1, M-07)

- **First backbone.** Every (v, p, r) goes through `v3.oi_draws_extended` by column substitution, as `bracket.s75_cols` does it. Column 1 is the precision numerator, column 2 the denominator minus the numerator, column 5 the recall denominator and column 6 the recall numerator. `F1_pos` is the pooled-recall cell (ω = mic) and `F1_pos_macro_nonempty` the per-image cell (ω = img). Fed counts come from the registered `caption_rows` (columns 1, 1 + 2, 6, 5). O and R come from the same matcher calls. Draws are `idx_boot[:B_MSTAR]`, slopes are `v3.ols_slope` per row, and x per row is `ln max(M_dr, EPS9)`.
- **One-reference cell.** It uses `refs1_randk` as v3's `score_gold_variant` does.
- **Second backbone.** Precision with a reference gold and per-image recall come from `score_g2b.scores` reference-path rows; fed precision and pooled recall come from OIV7-path rows. F = `div(2PR, P + R, 0)` × 100, as `scores` and `stat_slope` compute it. The weights are the registered W, the slopes `score_g2b.ols` along the system axis, and x per row is ln of the registered M.
- **Checks in the run.** It stops if a check fails (`coincidence_checks` in `C1_CELLS.json`). The checks: c⁰, c¹, the lower bracket and the one-reference cell equal the registered routes in every point and draw row (c⁰ through `prf_draws_extended` on `image_counts` rows, or `scores` on `rows`; c¹ and lower through `s75_cols`/`g2b_scores`); the c¹ and lower slopes and per-system F equal `bracket.s75_bracket` and `g2b_bracket`; P(L, fed-drop) = P(L°, fed-drop); R(L, fed, ·) = R(L°, fed, ·); the counts agree with `caption_rows` and `oiv7_rows`; β = Σ w_s F_s and φ_j = Σ w_s φ_j(s) per row. Tolerance is 1e-9; the routes should agree exactly.

## For the G1 builder: what `run` needs

1. **`g1_pins.SIDECAR_SHA256`.** The sha256 of the six sidecars `.session_backup/2026-10-20/g2b_score/outputs/g2b_q3_xm600-{short,detailed}-{T0,T05,T08}.preds.json.sha256` (bytes hashed, nothing parsed; G1 item 5).
2. **`g1_pins.EXECUTED_CLOSURE`.** The `executed_closure` map of the PC T9 record (`T9_record.json`): repository path to git blob id (G1 item 3). It holds the files under the root in `sys.modules`, plus the v3 file, which `bracket.load_modules` executes without entering it in `sys.modules` (an addition to the literal 10.5 rule, stated here). The PC tree paths are the repository paths.
3. **Caps.** These are licence arguments: `--cpu-cap-s` and `--wall-cap-s`. The measured time is `pass2_cpu_s` and `pass2_wall_s` in the PC record: one full synthetic pipeline pass at the real sizes (600 images, 6 + 6 systems, B = 500 and 1000), so real ÷ synthetic size = 1. The arithmetic of 8 (vi) goes in the licence.
4. **The A3 provenance read (CC-608 J04)** is a separate registered command; it is not in this package.

## AMENDMENT_01 and the judge fixes of ruling CC-610

`import score_g2b` (l.42) opens `data/coco_probe/coco80_vi.json` and `data/coco_probe/chair_synonyms.txt` when the module loads. Both are G2-B `frozen_files` (hash-only list) and were on neither registered parse list, so the hook of 10.6 refused them and T9 failed. Registration amendment `manuscript/prereg/2026-12-03_a_gonogo/AMENDMENT_01.md` (ruled in CC-610) adds exactly these two files, read-only, to the P1 parse list and so to P3 (`LEXICONS` in `gonogo.py`). Their sha256 is still checked by `score_g2b.check_pins` (G2-B instruments), and a mismatch stops both backbones.

Judge fixes in these bytes (CC-610; the writer's frozen package was SHA256SUMS 408bc3b4):
- **J01** `LEXICONS` added to `PARSE_P1` (AMENDMENT_01); T8 checks a lexicon open from any frame (allowed) and a write to it (refused); mutant M37.
- **J02** `refused_paths` reads the path list of a `check_pins` refusal. The old `split(": ", 1)` parse raised ValueError, so any pin mismatch ended in NOT_RUN instead of the registered per-backbone stop. When pinned code (`.py`) differs from `bracket.PINS`, the invocation stops before `bracket.load_modules`, because that step executes both backbones' code and a changed instrument never executes. T12 checks; mutants M35, M38.
- **J03** G-CENSUS now checks the tracked code blobs (PREREG 10.5 "checks every tracked blob"; `bracket.py`, `person_uncap.py` and the `rescap` package files had no run-time check): before the hook, the git blob id of every file in `g1_pins.EXECUTED_CLOSURE` is computed (`g1_pins.py` is read as text, not imported), and `run` refuses before any project data is opened if one differs (`closure_drift`; this package's own files are left out, since they are pinned by the code commit). T12 checks; mutant M36.
- **J04** `a1_system_robustness.json` holds anchor keys of both backbones, so a mismatch now stops both (it was listed under the first backbone only, judgment call 2).
- **J05** (test file) `craft_grid` built a scalar slope for the c⁰ cell, which switches no player, so the four T7 (h) worlds crashed.
- **J06** `pipeline` looked up `RANKS.json` among the late outputs (KeyError in every full pass, which would have ended the real run in NOT_RUN); it is written once in S1 and is now skipped there.
- **J07** (test file) T1 took the hand common support from the code under test, so mutant M28 survived; the hand support is now computed from the sets, with its own check.

## Judgment calls and limits, for the G1 judge

1. **Census placement.** The P1 lists cannot open the tracked P3-only inputs (`oiv7_labels.json`, `vi_oiv7_map.json`, the three tracked anchor files), so their git blob ids are checked at the start of P3, before any of them is parsed. Their sha256 in `bracket.PINS` (labels, g2b_score.json) is still checked in P1. The registration says "before S1".
2. **Which backbone an input mismatch stops** (`B1_ONLY`, `B2_ONLY`). Captions, the registration JSON, the v3 evaluator and the A3 verdict files stop the first backbone. G2-B outputs, sidecars, the G2-B JSON, `g2b_score.json`, `precheck.json` and `selfcheck.json` stop the second. Everything else (references, labels, the class map, the matcher closure, `bracket_result.json`) stops both. `a1_system_robustness.json` holds keys of both backbones and stops both (CC-610 J04). Pinned code that differs stops the whole invocation (CC-610 J02).
3. **`selftest` test-only patches**, as SELFTEST_PLAN T9 allows ("`check_pins` patched to a no-op in this test only"):
   - `bracket.check_pins` is not called, and `score_g2b.check_pins` returns `[]`;
   - `bracket.v.PREREG_JSON` is pointed into the tree, because the v3 module hard-codes `ROOT = /mnt/d/vsps_image_captioning`;
   - the census is skipped.
   On the laptop the v3 ROOT equals the repository root, so `run` patches nothing.
4. **RANKS `M_check`.** `RANKS.json` is written before S3, so its `M_check` key names the S3 record (`C1_ANCHORS.json` `M_check`) instead of a result.
5. **A8** is not registered (CC-608 fixed no `f1_pos_macro` key) and is printed as such.
6. **T-NR for a census, S1 or M-check stop** uses id `G-CENSUS`, `S1` or `M-CHECK`, cell "inputs", and the mismatch text in place of `<value> vs <key value>`.
7. **Sentence fills not fixed word for word by PREREG.** No one chooses among these; each is a rule in the code.
   - **T-C1-SC with no named player (UNSPLIT).** It prints "the two scoring players together (<φ_scoring> [<ci>])".
   - **T-C1-RG without "completeness".** It appends ", a different gold, not a more complete one (<ratio> times …)" before the final period. "Completeness" is allowed only if R_g carries on both backbones and the D-C1-0 ratio is ≥ 2 on both (`completeness_allowed`).
   - **T-C1-VO with V and Ω both carrying** joins two "<term> carries <φ> [<ci>]" clauses with "and".
   - **T-C1-BB.** "carrying terms" are the carrying groups, joined with "and", with their φ separated by ";". With none it prints "no single factor". It applies only when both backbones have an attribution branch (not NR, not LEV0) and the branches differ.
   - **T-SUP's <branch>** is a short description of the common-support branch (`BRANCH_SHORT`).
   - **T-OD's <player>** uses the five names of the printed C1 paragraph.
   - **The C1 paragraph's <branch sentence>.** It is T-C1-BB when it applies, otherwise both backbones' branch sentences.
   - **CONDITIONAL-ONE verdict line.** Of "the second-backbone or first-backbone support", it prints the one that names <other>.
   - **NO-GO abstract head, "<reasons, at most 8 words>".** The first reason of each FALLS backbone in a ≤ 3-word form (`NOGO_SHORT`), followed by "on both backbones" or "on the <b>" when there is only one form; with two different forms, they are joined by "and". The head therefore has at most 17 words.
   - **NO-GO report sentence counts.** They stay as "<count>", to be filled from the S4.0 ledger at writing (CC-608 N3).
   - **Number format.** Two decimals with a sign, using the minus sign U+2212, and intervals as "[lo, hi]", as the paper prints them.
8. **J2's far-side count** is the number of draws ≤ 0 (PREREG 7.2). For groups and players it is min(#≤0, #≥0), the count behind p = 2 min(share ≤ 0, share ≥ 0).
9. **"Acts against" under LEV0** is still evaluated and printed; LEV0 blocks only "carries" (PREREG 7.0 (d)).
10. **Players V, R_g and Ω** are read through their one-player groups (Holm). P_g and P_h are read on their own unadjusted intervals, with the 2.5% cut flag on the first backbone.
11. **Custody rule (T12).** Output strings must not contain a caption of length ≥ 12, and no list or dict in an output may have more than 64 entries (per-image data).
12. **Output key layout.** `C1_ANCHORS.json` groups the anchors by backbone (`anchor.b1.{A1,A2,A3,A7}`, `anchor.b2.{A4,A5,A7}`), because A7 exists on both. `C1_ATTRIB.json` gives `phi.<term>.loo` as a map from system to value rather than a list.
13. **The system-jackknife t-interval** uses the hard-coded t(0.975, 5) = 2.5705818366147395, which is printed and never read. There is no scipy on the laptop scoring side.

## Not in this package

- the G1 builder (filling `g1_pins.py`, the sidecar hashing, the held-out count repeat of PREREG 12, the A7 key-name confirmation);
- the A3 provenance read (CC-608 J04);
- the licence and the CON evidence;
- the ledger re-run and the writer step.

## Process disclosures (writer of this package, 2026-12-02/03)

- **Read.**
  - The registration EXPECTED folder (PREREG, UML, SELFTEST_PLAN, OPEN_ITEMS, FIXES) and CC-608.
  - The A-FAM package (README, SELFTEST_RUN, `SHA256SUMS`, `PC_TEST_FILES.sha256`, the head and audit hook of `score_family.py`, the mutant-runner lines of `test_family.py`).
  - Code: `bracket.py` and `score_g2b.py` in full; `xm3600_oiv7.py` l.1–100 and `caption_rows`; `rescap/chair.py` (imports, `objects_in`); `rescap/vlm/mock.looks_vietnamese`; `object_prf.image_counts`; and, by `sed` and `grep`, the untracked v3 evaluator (header, constants, `load_*`, `prf_draws_extended`, `oi_draws_extended`, `ols_slope`, the per-system scoring and N1 slope loop). It is code, at its pin 24356632.
  - `git show HEAD:scripts/paperA/a1_system_robustness.py` l.1–140, for the A7 key names.
  - One `git show HEAD:<G2-B registration JSON>` piped to Python, which printed only the `frozen_files` paths, `families.xm600`, `datasets.xm600`, the `design_constants` key names and `golds.xm600`.
  - `git ls-files -s`, `git rev-parse`, `git log -1` and `git show <commit>:<path> | sha256sum` for the pins.
  - The 30-image synthetic smoke world: three captions and the map keys it printed, all synthetic.
- **Not opened.** No label, key, assignment, practice, reference, caption, result or test file of the project.
- **Written.** Only `~/vsps_out/a_gonogo_code/`: this package, plus `work/` (hand tables and stamp, the 34 mutated sources, the smoke world, `PC_TEST_FILES.head`).
- **Commands without `timeout 300`.** Several shell commands ran without the prefix:
  - `cd`, `mkdir`, `rm -rf __pycache__` and `rm -rf` of `work/` subfolders, `ls`, `cat`, `sed`, `awk`, `cut`, `wc`, `find`, `date`, `echo`, `cp`, and the `for` loops (their inner `git` and `sha256sum` calls ran under `timeout 60`);
  - the first `grep` and `sed` reads of `bracket.py`, `score_g2b.py`, `score_family.py` and the v3 evaluator;
  - Read-tool reads, which are not shell commands.

  Every `python3` and `git` invocation carried a timeout (60 or 300 s), except the `rtk recall` of one condensed `grep` output.
- No network, no ssh, nothing written to `/tmp` or `/dev/shm`. Every Python run used `-I -B`.
