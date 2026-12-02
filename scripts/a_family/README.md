# scripts/a_family: code of registration A-FAM (`2026-12-02_a_fam`, Paper A)

This package is the code for the registration committed at d8fd03c (`manuscript/prereg/2026-12-02_a_fam/`: PREREG.md, UML.md, SELFTEST_PLAN.md, OPEN_ITEMS.md; ruling CC-602r). Nothing in it has run on real data. Round 1 of the PC self-test (record ~/vsps_out/a_fam_reg/selftest/r1/, afam_selftest.json 1a10f421) failed 5 of 211 checks, all defects of `test_family.py`; of the code files only `test_family.py` changed, and this README and `SELFTEST_RUN.md` changed only in their round notes and paths (~/vsps_out/afam_code2/DIAGNOSIS.md), and the corrected bytes have not run. On the laptop only a syntax check (`py_compile`) and a static check of the mutant targets were made. The self-tests run on the investigator's PC (`SELFTEST_RUN.md`). The folder name is the registered one: `scripts/a_family/` (allowlist row 1, PREREG 13.4, 14.1, S10). The task named `scripts/a_fam/`, and team-lead was told.

## Files

| File | Host | What it does (registration section) |
|---|---|---|
| `decode_family.py` | laptop (fetch, snapshot record) and run host (everything else; the only new file on a run host, allowlist row 1) | Section 14.1 names: `load_af_reg`, `make_generate_kw` (EOS-excluded `n_tokens`, `hit_max`, `eos_found`; Section 5), `write_af_output`/`validate_af_output`, `af_provenance` (Section 5 fields, `segments`), `fetch_with_stdin_token` (13.4; the token is read from stdin or getpass, never from argv or env), `check_snapshot_af`, `snapshot_record` (`SHA256SUMS` byte form, `g1s_snapshot.json`, `disclosed_defaults`, S4b), `bind_snapshot_record` (checks (i)–(vi), in memory only), `selftest` (P4 / S10), `main`. The run launcher is the subcommand `step --name <queue step>` (Section 6 queue; a slice step decodes the first n images with the run key of the full list and ends with a planned-stop segment). Subcommands: `fetch`, `snapshot-record`, `check-snapshot`, `list-steps`, `step`, `selftest`. It refuses to decode without `HF_HUB_OFFLINE=1`, or with `HF_TOKEN` or `HUGGING_FACE_HUB_TOKEN` set. No git runs; `git_head` is a job input. |
| `score_family.py` | laptop only | Audit hook as the first statement (14.3). `gate` (KS1, KS2, KS1b and C1, KS1c; counts only; `C1_DECISION.json`, `STOP_RECORD.json`). `ks3-record` (`KS3_RECORD.json` from segments). `score` (stop inputs first, then the registered score: binding, removal of `not_decoded_by_C1` runs before `load_runs`, added KD fields, clean minimum with part nulling, AF-B1 bracket, TRUNC/AF-T1, AF-R1, descriptive outputs, `headline_branch`, `table1_rows`). `truncq` (6a; never calls `provenance_problems`, `load_runs` or `bind_snapshot_record`). `not-run` (sentence N). `replay-g2b` (S1). |
| `push_family.py` | laptop only | Named allowlist staging with `PUSH_SHA256SUMS` (13.3); `never_list` is the one list object that the helper, the PC count check (`count-never`, 13.2) and S6 all read; `never-superset` (G1 item 17); `archive` (Amendments and restart, S12). |
| `test_family.py` | PC (synthetic groups and mutants); laptop at G1 (`--real`) | SELFTEST_PLAN S3 (names), S6–S15, S10; 29 code mutants; S1, S2, S3 (HEAD), S4a, S5, S6 (real) and S8 (real) behind `--real`. |
| `SELFTEST_RUN.md` | | Exact PC commands, expected output, the minimal push list, and what is not covered and where it runs. |
| `PC_TEST_FILES.sha256` | | The 34 reused files and lexicons the PC tests need, with the sha256 of their d8fd03c blobs (the 22 that a registration pins equal their pins; the other 12 are the unpinned import closure; ruling CC-603 J01). |
| `SHA256SUMS` | | sha256 of every file of this folder; written last. |

Reused unchanged and only imported (14.2):
- `score_g2b`: `PREREG` is rebound to the A-FAM registration before any call.
- `decode_qwen3vl`, `decode_hf_vlm`.
- `bracket`: the driver sets `bracket.g = score_g2b`.
- `o31.controls`: `sentences` and `truncate`.
- `evaluate.PROMPTS`, read through `prompt_text`.

No new function shares a name with a function that 14.2 lists (the S3 AST check).

## The registration JSON this code reads (written at G1 by the registered rule; contract for the G1 builder)

The code reads the fields below and nothing else. Each must carry the value fixed in PREREG; G1 item 18 compares them. The file name must not match `*gold*` (CC-602r W6).

| Field | Content (PREREG section) |
|---|---|
| `schema` | `vsps.a_family_prereg.v1` |
| `prereg_id` | `2026-12-02_a_fam` |
| `decoder.sha256` | sha256 of `decode_family.py` (G1) |
| `reused` | `{repo path: sha256}` of every file in 14.2, the pinned instruments of Sections 7 and 8, and allowlist rows 2–14. `score` and `truncq` refuse if any differs (no git). |
| `model` | `hub_id`, `revision`. `registry_block` = `a_t3_registry.json` `models.aya_vision_8b`, copied as JSON (files, `processor_kwargs`, `attn_implementation`, `dtype`, `batch_size` 2 left as copied). `run_overrides.batch_size` = 1. `checksum_manifest` = `{sha256: null, from_record: "data/results/a_family/g1s_snapshot.json", rule}`. `venv.packages` (the four KD packages). `venv.freeze_sha256` = `685ffe2a…`. |
| `decode` | `max_new_tokens` `{short: 60, two: 160, detailed: 160, detailed320: 320}`. `prompts[mode].text_sha256` (full hex); `prompts.detailed320` = `{text_sha256: <detailed sha>, prompt_of: "detailed"}`. |
| `design_constants` | The G2-B constants (`n_boot`, `n_random_subsets`, `top_p`, `top_k`, `sampling_seed`, `ci_lo_percentile`, `ci_hi_percentile`, `tp_floor`, `rmse_max_P`, `set_by_this_registration`), plus `min_clean_share.value` 0.5 and `collapse_min_share.value` 0.5. |
| `datasets[cv295 \| uv231 \| xm600]` | `n_images`, `manifest {path, sha256}`, `image_dir` (relative to `$NCS_DATA/datasets/`) |
| `golds` | G2-B Section 5, unchanged |
| `runs` | 22 runs: 18 LADDER and 4 RUNG. Each is `{run_id, dataset, prompt_mode, temperature, sequences_per_image: 1}`, with ids `af_aya_<set>-<mode>-T<0\|05\|08>`. |
| `families[set]` | `LADDER`, `GREEDY_VI`, `T05_PAIR`, `T08_PAIR`. `Q25_GREEDY` holds the comparator paths. `Q3_LADDER` holds the six `g2b_q3_<set>-…` run ids. `RUNG` (cv295 and xm600) = short-T0, two-T0, detailed-T0, detailed320-T0. |
| `comparators[set][short \| detailed]` | `{path, sha256}`, the G2-B Q25 pins |
| `q3_ladder` | `dir` (`.session_backup/2026-10-20/g2b_score/outputs`), `score_file {path: data/results/g2b/g2b_score.json, sha256: 68be2b7a…}`, and `files {file name: sha256}` for the 18 LADDER backups. Each is checked against the pin, its sidecar and `outputs_sha256`. |
| `analysis_plan.analysis_set_families` | The G2-B form, without P2 and P3a |
| `predictions` | G2B-E1, E2, O1, P1, NS, O2, P3b and P4, with the G2-B parts; AF-B1, AF-T1, AF-R1 and AF-TQ1 with `parts: []` (the code derives them: "E1, E2, O1 with <family> in place of LADDER"). Every prediction has `registration`. |
| `kill_rules` | K1 (its text must contain "FAIL on 2 or more", which `kill_rules` parses), K3, KN1, KL, KD |
| `gates` | `KS1 {n: 10, min_clean_both: 8}`, `KS1b {min_share: 0.65}`, `KS1c {n: 10, min_clean_both: 7}` and `C1 {min_hit_max_share: 0.5}`. `KS2`: `cap_h {without_rung: 10, with_rung: 13}`, the caption counts of 13.7 (`short` 3378, `detailed` 3378, `two` 895, `detailed320` 895) and `per_caption {mode: [base mode, multiplier]}`. The multiplier is 1 for short, detailed and two, and 2 × detailed for detailed320. |
| `queue` | `[{step, runs, stop_after?, planned_stop?, per_c1?}]`, in the order of Section 6: `first_slice` (cv295 short-T0 and detailed-T0, 10, planned), `t0`, `sampled_slice` (cv295 short-T08 and detailed-T08, 10, planned), `t05`, `t08`, `two`, `detailed320` (`per_c1`) |
| `truncq` | `sources.TRUNC_Q3[set] {run_id, path, sha256}` and `sources.TRUNC_Q25.xm600 {run_id, path, sha256}`; `dropped` (G1 item 9); `label_form` `first` or `repeat` (G1 item 8) |
| `audit_hook.refuse_paths` | Repository-relative paths (G1 item 13) |
| `custody.never_on_run_host` | `paths` (exact paths or path globs), `components` (globs on every path component, case-insensitive; `*gold*` is one), `names` (file-name globs), `name_except` (`af_aya_*`). Every `refuse_paths` entry is also in `paths`. |
| `push_allowlist` | `[{row, path, sha256}]` for rows 1–14, 16–18, 19a and 19b, plus `{row: "15", path, self: true}` for the registration JSON itself |

## Judgment calls and limits, for the G1 judge

1. **KS2 projection.** PREREG fixes the cap and the caption counts but not the formula. The code projects `s_per_caption × captions` per mode, from the first-slice timings (`gen_s` per image). It fires if the projection exceeds 10 h without RUNG or 13 h with RUNG.
2. **TRUNC per-k shares.** The denominator is the clean source captions. A caption is "cut" at k when it has more than k sentences, so a caption with exactly k sentences is not counted as cut.
3. **TRUNC-Q LADDER-intersection variant (6a, descriptive).** It needs the clean flags of the other five Qwen3-VL-8B LADDER outputs, so `truncq` reads those sha-checked backups as well as the four sources. The judge should confirm this against "truncq reads the four source outputs".
4. **Sentences C and LX** use the mean over the set's detailed LADDER runs (C) and over its LADDER runs (LX). The headline gives sentence ids with their filled fields; the writer renders the text.
5. **S15 "no output opened"** is read as "no text-mode open". The sha-only completeness check reads the file bytes in binary mode, which an audit hook cannot tell apart from other binary reads.
6. **KS3 records** read `<output>.segments.jsonl`, which the decoder writes next to each partial file. The laptop pulls these together with the partial files.
7. **Mutant rule.** An exception inside a named check fails that check and counts as a kill. An exception that escapes a group before the check fails is a `CRASH`, never a kill. This differs from the a_part2 rule for runs.
8. **Real-data self-tests (S1, S2, S3 at HEAD, S4a, S5, S6 and S8 real).** These sit behind `--real` and read references, golds and committed results on the laptop at G1. This conflicts with PI-1111j, so the coordinator decides; see `SELFTEST_RUN.md`.
9. **P4(h) read-back** prints SKIP on a run host, because `score_g2b` is not allowlisted. S7(g) covers it on the laptop side.

## Not in this package

These are not part of this package:
- the registration JSON builder;
- the G1 record scripts. These are `g1_names_check`, `g1_overlap` (with the CC-602r W4 key rule and its KTVIC-versus-COCO-id case), `g1_report_reread`, `g1_cap`, `g1_allowlist`, `g1_truncq_prior`, `g1_truncq_sources`, `g1_refuse_paths`, `g1_trunc_diff` and `g1_json_vs_text`;
- the H3 headings-only script (A4-4);
- AN2-PRINT;
- the operator's sheet for host setup, push and pull.

## Process disclosures (writer of this package, 2026-12-02)

- **Read:** the registration folder, CC-602r, and the code of the reused files (score_g2b, decode_qwen3vl, decode_hf_vlm, bracket, o31 controls and package headers, and the import lines of the matcher closure). Also read: the G2-B registration JSON (block structure and the predictions, families, golds and kill rules blocks), the `models.aya_vision_8b` block of `a_t3_registry.json`, and `scripts/a_part2/RUN_TESTS.md` with its SHA256SUMS. sha256 values of the reused files were computed from the d8fd03c blobs. No caption, reference, label, key, assignment, practice, overlap, test or result file was opened.
- **Written:** only `~/vsps_out/afam_code/`. That is this package, plus `work/mutants/` for the syntax check of the mutated sources.
- **Commands without `timeout 300`:** some shell builtins and pipeline pieces ran without the prefix. These were `cd`, `echo`, `printf`, `[ ]`, `for` and `while`, `cut` after a timed `sha256sum`, and, in the first command, one `ls` of `~/vsps_out/afam_code`. Every Python, git, sha256sum and grep invocation carried it.
