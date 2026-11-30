# A-CONF development pilot on the K2 captions: run document v2

Written from the `date -u` reading 2026-11-19T01:35:37Z (08:35 Vietnam time, 2026-11-19), for §1.4 of `A_CONFIRM_PREREG_DRAFT_2026-11-19_v3.md`, the registration draft of a registered known-null validity test of count removal (ruling CC-463, J3 B3; coordinator decision (c)). The decision-rule bullets and the PILOT SLOT of §1.4 are byte-identical in prereg v2 (`e712ceb5…`) and v3. It replaces run doc v1 (`A_CONFIRM_PILOT_RUN_DOC_2026-11-19.md`, sha256 `43ea7df8928e65149dc9e5a901a47f415175d0d666532ae52e46b6d6724a9852`, kept unchanged). New in v2: the scripts are written (§3); the exact host commands (§4); the push list by sha256 (§2); the outputs and the slot map (§5); the decision rule as the code applies it (§6). Not run, not committed, no LOG line. On the laptop the scripts were only written, compiled (`py_compile`) and syntax-checked (`bash -n`); every self-test and mutant runs on the host (PI-1111j).

## 1. What it is, and its gate

- **Purpose.** Choose the primary truncation T\* of A-CONF (T1 or T2), or STOP, by the rule of prereg §1.4, on development data only. Nothing else in the registration is set from it.
- **Tier.** Reversible. Two one-judge reads, bar 85 each: (1) the scripts with their host test records (§4 step 3), before any pilot run; (2) the result against the rule (§7).
- **Data.** The K2 caption runs and the COCO 2014 annotations already used by K2 (CHAIR-500, n 495, LLaVA-1.5-7B). No Objects365 file, no pool image, no test set, no held material, no label or key file, no `gt_cache.json`.
- **Where.** A rented host (PI-1111j), CPU only, used with notice to the investigator (PI-1118t, PI-1119b). The host holds no test-role material of another study at the time of the run (CC-295 ruling 12). If no such host is up, one is rented for this run and deleted after it (PI-1109g), and its local files are cleaned (PI-1115s). No host name or address is written in any file; below, `$H` is the operator's ssh alias for the host, set in the operator's own shell.
- **Caps.** Run: CPU 1 h (`timeout 3600`). Host time with setup, tests and run: at most about 3 h (at most about 30,000 VND at 10,058 VND per hour). GPU 0 h.
- **Stop condition.** One run. No re-run except a FAULT re-run (a crash or a pin mismatch before `a_conf_pilot.json` exists), recorded on an OPS line. No second development set.

## 2. Push list (host work root `W=/root/a_conf_pilot`; the layout mirrors the run repo, because `score_k2_n9.py` resolves the repo root from its own path)

| host path under `$W` | source on the laptop (run repo root) | sha256 |
|---|---|---|
| `scripts/lvlm/score_k2_n9.py` | same path | `b0f270c4db2758d0171970f9fd708c034081b3c8399d5b03855d75a1a8818aa6` |
| `scripts/lvlm/e1_chair_count.py` | same path | `1e59ff12100b4d489f92b88045ef99bee1f8c36045e449c37e282504653213b4` |
| `data/coco_probe/chair_synonyms.txt` | same path | `b685537b36fe21b791c87151b96a991ceb582edff19f3da204dcc7a7905502f2` |
| `manuscript/prereg/2026-10-18_n9_count_matched_leaderboard.json` (read by `load_e1` for the zip pin) | same path | `2b232bd3a9e6663a35f3a33da6a1a3f2b9e7530dec44a1d84b08521df0cb6381` |
| `scripts/a_conf/a_conf_trunc.py` | same path | `60f51a91f5e59677dd304b3eeb964c8e8a3fd8507106f2ffffe016f20e012386` |
| `scripts/a_conf/a_conf_pilot.py` | same path | `36a7e4b453b45067696b10f3b483ded599a5192c11b01d5b24b03b83e6f8ca5d` |
| `scripts/a_conf/run_a_conf_tests.sh` | same path | `de0992d68c2eefb6a79800ef86c46021023e8c342f213977e9b0744aa7780b0f` |
| `scripts/a_conf/SHA256SUMS` (the three lines above) | same path | `3b92edec1915c945630972348d62eb0f48947840b15961bb333b9e47bf9b49cb` |
| `inputs/annotations_trainval2014.zip` (252,872,794 bytes) | `.session_backup/2026-10-18/n9k2_scoring/inputs/annotations_trainval2014.zip` | `031296bbc80c45a1d1f76bf9a90ead27e94e99ec629208449507a4917a3bf009` |
| `inputs/k2/k2_seed1.json` | `.session_backup/2026-10-18/n9k2_scoring/k2/runs/e1_k2_placebo/k2_seed1.json` | `2485ef58b865a7f824b2821f78dad6603a3418cee6f6e5f878e6587ab7716535` |
| `inputs/k2/k2_seed2.json` | `.session_backup/2026-10-18/n9k2_scoring/k2/runs/e1_k2_placebo/k2_seed2.json` | `ac320fe84f62bca22c6d3a9e319a1380a6e1dda618e87d0abd559f2980e17977` |

Every sha256 above was re-read on the laptop on 2026-11-19 and equals its pin. The pilot itself re-checks every input against constants in `a_conf_pilot.py` before use (a mismatch is a FAULT and nothing is written). Environment on the host: Python 3 and numpy only, in a fresh venv (`numpy==2.5.4`, the version of the a_cert host records; if the host Python is older than 3.11 and that wheel does not install, `numpy==2.2.6`, recorded as a deviation on the OPS line).

## 3. The scripts (written; `scripts/a_conf/`)

### 3.1 `a_conf_trunc.py` (stdlib; imported unchanged, by file path and sha256, by `a_conf_pilot.py` and later `a_conf_score.py`)
- `pieces(caption)`: start offsets of the non-blank pieces of `re.split(r"[.!?]+", caption)` (the splitter of `score_k2_n9.per_image_ext`).
- `t1(caption)`: with at least two pieces, `caption[:start of the last piece]` stripped; otherwise `caption`.
- `t2(caption)`: with s ≥ 2 pieces, `caption[:start of piece ⌈s/2⌉ + 1]` stripped (the first ⌈s/2⌉ pieces kept); otherwise `caption`.
- `plant(row, gold)`: a copy (new lists, the input row is never edited) of a `per_image_ext` row; if the row has a class outside `gold` and `gold` has a class the row does not mention, the first class outside the gold is replaced, in `u`, `tp` and the same flat place of `sent_groups`, by the alphabetically first such gold class (tp True); otherwise the copy is unchanged. The class count is unchanged.
- `--selftest` (exit 0 pass, 3 a failed named check): eleven fixed strings with hand-written T1/T2 outputs (one sentence; two; a trailing fragment; "e.g." inside a sentence; no punctuation; "!"; a blank piece; three, four and five sentences; the empty string), each also checked against the `per_image_ext` splitter; `plant` on hand-built rows (first group, second group, the `sent_groups = [tp]` alias of `per_image_ext`'s fallback, no false class, no unmentioned gold class, input unchanged, flattened groups equal `tp`).

### 3.2 `a_conf_pilot.py` (numpy; imports `score_k2_n9` and `a_conf_trunc` by file path after their sha256 check; never copies their code)
1. FAULT unless every input of §2 has its pinned sha256; `score_k2_n9.load_e1(zip)`.
2. Read both runs (`preds[*].image_id`, `preds[*].caption`); `gt, found = e1.load_gt(ids)`; images in both runs and in `found`: FAULT unless n = 495.
3. For T in (T1, T2): X = `per_image_ext(T(seed-1 caption), g_i)`, B = `per_image_ext(seed-2 caption, g_i)`, X⁺ = `plant(X_i, g_i)`; `a = pair_arrays(B, X, ids)`, `a⁺ = pair_arrays(B, X⁺, ids)` (A-CONF orientation, the reverse of K2's labels).
4. Draws `numpy.random.default_rng(0).integers(0, n, (5000, n))`, the same rows for every statistic and both truncations; per draw `stats(a, s)` and `stats(a⁺, s)`: raw, mcp = `mcp_pref`, sent = `mcp_sent`, rand = `mcp_rand`, gap = rand − mcp, plant = mcp(a⁺) − mcp(a), trf.
5. Per truncation: point estimates and 95% percentile intervals (`score_k2_n9.summarize`); M ratio = ΣM_X / ΣM_B; share of images where M of T(seed-1 caption) is below M of the full seed-1 caption; σ_mcp = SD of the 5,000 mcp draws × √n; `n_not_prefix` = images whose class list under T is not a prefix of the full caption's (descriptive: CHAIR's double-word and toilet-seat rules can cross a sentence boundary; counted, never asserted).
6. Decision by §6 below; record only: planning σ and the admission chances.
7. Write `a_conf_pilot.json` with mode `'x'` (refused if it exists), the JSON text built before the file is opened; then print the slot block and the verdict line. No caption, class list or per-image row is written or printed.
- `--selftest` (exit 0 pass, 3 a failed named check; needs the pushed code, synonyms, n9 registration json and zip, not the K2 runs): the decision rule on eight fixed cases (both bounds exactly 0.92 and +1.0; T1 failing on the M ratio, on raw; both failing; T1 qualifying with its interval above 0 or below 0, which must STOP with no fall-through to T2; interval endpoints exactly 0); planning σ; the §7.8 admission figures (σ 23.0 and 28.7 at b = 0 and 0.30: 0.99, 0.91, 0.92, 0.79 within 0.006); the bootstrap seed; a one-image hand case through the same `score` function (raw 16.667, mcp 0, sent 0, rand = gap 16.667, plant 50, M ratio 2/3, share 1, for T1 and T2); the slot key set (25 keys); a built null of 40,000 synthetic images (two exchangeable captions per image with salience ordering, S a sentence prefix of one: raw > +2, |mcp| < 1.0, gap > 0, plant > +1, share near 0.75, M ratio near 0.70, every X a prefix); the refusal to overwrite.

### 3.3 `run_a_conf_tests.sh` (the host runner; pattern of `scripts/a_cert/a_cert_kappa_mutants.py`)
Checks `SHA256SUMS`, records the Python and numpy versions, runs both unmutated self-tests (both must pass, or no mutant runs), then 23 mutants. Each mutant replaces one target string (it must occur exactly once; on the laptop each of the 23 targets was counted once in its file) and runs that file's own `--selftest` with `__file__` = the original path. KILLED = exit 3 (a named check failed); SURVIVED = exit 0; any other exit is ERROR (a crash is never a kill). Exit 0 only if every mutant is KILLED. Records: `sums_check.txt`, `env.txt`, `tests.log`, `mut/*.log`, `mut/*.py`, `mutants_result.json`, `SHA256SUMS`.

| mutant | change | expected to be caught by |
|---|---|---|
| T01_t2_keeps_floor_half | T2 keeps ⌊s/2⌋ pieces | `t2` on three and five sentences |
| T02_t1_keeps_last_piece | T1 keeps the whole caption | `t1` cases |
| T03_splitter_without_bang | "!" no longer splits | splitter equality, "A dog. A cat! A car" |
| T04_plant_alphabetical_last | plant takes the last unmentioned gold class | `plant_first_wrong_to_alphabetical_first_gold` |
| T05_plant_tp_not_set | planted class keeps tp False | `plant_tp` |
| T06_plant_groups_not_set | `sent_groups` not updated | `plant_sent_groups` |
| T07_plant_last_wrong_class | the last false class is replaced | `plant_first_wrong_to_alphabetical_first_gold` |
| T08_plant_edits_input | the input row's `tp` is edited | `plant_input_unchanged` |
| P01_m_ratio_bound_095 | M-ratio bound 0.92 → 0.95 | `rule_T1_fails_m_ratio_T2_passes` |
| P02_raw_bound_strict | raw ≥ +1.0 → raw > +1.0 | `rule_T1_at_both_bounds` |
| P03_T2_before_T1 | T2 tried first | `rule_T1_at_both_bounds` |
| P04_plant_off | X⁺ = X | `hand_T1_plant` |
| P05_orientation_swapped | X = T(seed 2), B = seed 1 | `hand_T1_raw` |
| P06_boot_seed_1 | rng seed 0 → 1 | `boot_seed_0` |
| P07_ci_stop_removed | the STOP-on-interval check removed | `rule_T1_ci_above_0_stop_no_fall_through` |
| P08_ci_falls_through_to_T2 | a biased T1 falls through to T2 | `rule_T1_ci_above_0_stop_no_fall_through` |
| P09_ci_endpoint_0_excludes | an endpoint of exactly 0 counts as excluding 0 | `rule_ci_lower_endpoint_0_covers` |
| P10_gap_sign | gap = mcp − rand | `hand_T1_rand_gap` |
| P11_m_ratio_inverted | M ratio = ΣM_B / ΣM_X | `hand_T1_m_ratio_share` |
| P12_overwrite_allowed | output opened with `'w'` | `refuse_overwrite` |
| P13_share_counts_equal | "lowered" counts equal M | `null_share_lowered` |
| P14_admission_one_z | 3.699 → 1.645 in the admission formula | `admission_prereg_7_8_*` |
| P15_sigma_allowance_1 | planning allowance 1.25 → 1.0 | `planning_sigma_floor` |

The eight mutants named in run doc v1 are P01, P02, P03, P04, P05, P06, P07 and T01.

## 4. Steps (laptop shell at the run repo root `R=/mnt/d/vsps_image_captioning`; `$H` is the host alias)

1. **Laptop checks.**
```
cd /mnt/d/vsps_image_captioning && sha256sum -c scripts/a_conf/SHA256SUMS
```
2. **Host setup and push.**
```
ssh "$H" 'test ! -e /root/a_conf_pilot && mkdir -m 700 /root/a_conf_pilot && mkdir -p /root/a_conf_pilot/inputs/k2 /root/a_conf_pilot/out && stat -c %a /root/a_conf_pilot'
tar -cf - scripts/lvlm/score_k2_n9.py scripts/lvlm/e1_chair_count.py data/coco_probe/chair_synonyms.txt \
  manuscript/prereg/2026-10-18_n9_count_matched_leaderboard.json scripts/a_conf/a_conf_trunc.py \
  scripts/a_conf/a_conf_pilot.py scripts/a_conf/run_a_conf_tests.sh scripts/a_conf/SHA256SUMS \
  | ssh "$H" 'tar -C /root/a_conf_pilot -xf -'
S=.session_backup/2026-10-18/n9k2_scoring
ssh "$H" 'cat > /root/a_conf_pilot/inputs/annotations_trainval2014.zip' < $S/inputs/annotations_trainval2014.zip
ssh "$H" 'cat > /root/a_conf_pilot/inputs/k2/k2_seed1.json' < $S/k2/runs/e1_k2_placebo/k2_seed1.json
ssh "$H" 'cat > /root/a_conf_pilot/inputs/k2/k2_seed2.json' < $S/k2/runs/e1_k2_placebo/k2_seed2.json
ssh "$H" 'cd /root/a_conf_pilot && stat -c %a . && sha256sum -c - <<EOF
b0f270c4db2758d0171970f9fd708c034081b3c8399d5b03855d75a1a8818aa6  scripts/lvlm/score_k2_n9.py
1e59ff12100b4d489f92b88045ef99bee1f8c36045e449c37e282504653213b4  scripts/lvlm/e1_chair_count.py
b685537b36fe21b791c87151b96a991ceb582edff19f3da204dcc7a7905502f2  data/coco_probe/chair_synonyms.txt
2b232bd3a9e6663a35f3a33da6a1a3f2b9e7530dec44a1d84b08521df0cb6381  manuscript/prereg/2026-10-18_n9_count_matched_leaderboard.json
60f51a91f5e59677dd304b3eeb964c8e8a3fd8507106f2ffffe016f20e012386  scripts/a_conf/a_conf_trunc.py
36a7e4b453b45067696b10f3b483ded599a5192c11b01d5b24b03b83e6f8ca5d  scripts/a_conf/a_conf_pilot.py
de0992d68c2eefb6a79800ef86c46021023e8c342f213977e9b0744aa7780b0f  scripts/a_conf/run_a_conf_tests.sh
3b92edec1915c945630972348d62eb0f48947840b15961bb333b9e47bf9b49cb  scripts/a_conf/SHA256SUMS
031296bbc80c45a1d1f76bf9a90ead27e94e99ec629208449507a4917a3bf009  inputs/annotations_trainval2014.zip
2485ef58b865a7f824b2821f78dad6603a3418cee6f6e5f878e6587ab7716535  inputs/k2/k2_seed1.json
ac320fe84f62bca22c6d3a9e319a1380a6e1dda618e87d0abd559f2980e17977  inputs/k2/k2_seed2.json
EOF'
```
   Expected: mode `700` twice and 11 lines `OK`. Any other line is a FAULT; nothing runs.
3. **Venv, self-tests and mutants (no pilot run).** On a fresh rental `python3 -m venv` may be missing: the system-package bundle of PI-1115r is installed first, with `python3-venv` added if the bundle lacks it; a host already set up under its own run doc needs nothing.
```
ssh "$H" 'test ! -e /root/a_conf_pilot_venv && python3 -m venv /root/a_conf_pilot_venv && /root/a_conf_pilot_venv/bin/pip install numpy==2.5.4 && /root/a_conf_pilot_venv/bin/pip freeze'
ssh "$H" 'bash /root/a_conf_pilot/scripts/a_conf/run_a_conf_tests.sh /root/a_conf_pilot /root/a_conf_pilot_venv/bin/python /root/a_conf_pilot_tests; echo "rc $?"'
mkdir -p .session_backup/2026-11-19/a_conf_pilot/tests
rsync -a "$H":/root/a_conf_pilot_tests/ .session_backup/2026-11-19/a_conf_pilot/tests/
(cd .session_backup/2026-11-19/a_conf_pilot/tests && sha256sum -c SHA256SUMS)
```
   Expected: `SELFTEST a_conf_trunc.py: rc 0`, `SELFTEST a_conf_pilot.py: rc 0`, 23 lines `KILLED`, `23/23 killed`, `rc 0`. Any SURVIVED, ERROR or BAD_TARGET stops here: a code fix, a new sha, a new runner record. The coordinator logs the rc and the kill count (OPS line) and sends the scripts with these records to the one-judge read. **No pilot run before that read is GO.** Between the tests and the GO the host waits; if the expected wait exceeds the setup time (about 0.5 h for this CPU-only host), the delete rule of PI-1109g applies, and step 2 is repeated on the next host.
4. **The run (after the GO; once).**
```
ssh "$H" 'cd /root/a_conf_pilot && sha256sum -c scripts/a_conf/SHA256SUMS >/dev/null && test ! -e out/a_conf_pilot.json \
  && date -u +%FT%TZ > out/times.txt \
  && { env OMP_NUM_THREADS=1 timeout 3600 nice -n 19 /root/a_conf_pilot_venv/bin/python -I -B scripts/a_conf/a_conf_pilot.py \
       --root /root/a_conf_pilot --out /root/a_conf_pilot/out/a_conf_pilot.json > out/stdout.txt 2> out/stderr.txt; echo "rc $?" >> out/times.txt; } \
  ; date -u +%FT%TZ >> out/times.txt; /root/a_conf_pilot_venv/bin/pip freeze > out/pip_freeze.txt \
  ; cd out && ls | grep -v "^SHA256SUMS$" | xargs sha256sum > SHA256SUMS; cat times.txt'
```
   Expected: `rc 0`, `a_conf_pilot.json` present, `stderr.txt` empty. `rc 124` is the 1 h cap (final, reported); any other non-zero rc with no json is a FAULT (one FAULT re-run allowed, with an OPS line).
5. **Pull, check, clean.**
```
mkdir -p .session_backup/2026-11-19/a_conf_pilot/run
rsync -a "$H":/root/a_conf_pilot/out/ .session_backup/2026-11-19/a_conf_pilot/run/
(cd .session_backup/2026-11-19/a_conf_pilot/run && sha256sum -c SHA256SUMS)
ssh "$H" 'for d in /root/a_conf_pilot /root/a_conf_pilot_venv /root/a_conf_pilot_tests; do find "$d" -depth -delete; test ! -e "$d" && echo "absent $d"; done'
```
   Then delete the host if it was rented for this run, and remove its ssh alias, host keys, password and askpass files on the laptop (PI-1115s; logs and session records are kept).

## 5. Outputs and the slot map

- `out/a_conf_pilot.json`: `schema`, `label` ("development record (K2 captions), post hoc to K2"), `registration`, `script_sha256`, `inputs_sha256` (all 8 inputs of §2 that the script reads), `python`, `numpy`, `n_img`, `n_boot`, `boot_seed`, `orientation`, `rule`, `per_truncation.{T1,T2}` (`summary` of raw, mcp, sent, rand, gap, plant, trf with est and 95% interval; `m_ratio`; `share_lowered`; `n_not_prefix`; `sigma_mcp`; `rule_inputs`, the unrounded M ratio, raw and mcp interval the rule used), `primary_truncation` ("T1", "T2" or "STOP"), `stop_reason`, `chosen_before_ci_check`, `planning_sigma`, `admit_b0`, `admit_b30` (record only), and `slot`.
- `slot` holds exactly the 25 keys of the PILOT SLOT that come from the run: `n_img`, `pilot_script_sha256`, `trunc_sha256`, `T1.m_ratio`, `T1.share_lowered`, `T1.raw`, `T1.raw_ci95`, `T1.mcp`, `T1.mcp_ci95`, `T1.gap`, `T1.plant`, `T1.sigma_mcp`, the same nine for T2, `primary_truncation`, `planning_sigma`, `admit_b0`, `admit_b30`. Each `{key}` of prereg §1.4 is replaced by `slot[key]`, copied as printed (`{T1.raw_ci95}` is the string "lo, hi"). The coordinator fills the other three: `{pilot_json_path}` (`.session_backup/2026-11-19/a_conf_pilot/run/a_conf_pilot.json`), `{pilot_json_sha256}` and `{pilot_log_id}`.
- `out/stdout.txt`, `stderr.txt`, `times.txt`, `pip_freeze.txt`, `SHA256SUMS`; the test records of §4 step 3.
- These are development numbers on CHAIR-500 (not test data, not held) and may be shown in full.

## 6. The decision rule, as the code applies it

The rule, unchanged from run doc v1: Decision, exactly as prereg v2 §1.4: PRIMARY = T1 if M ratio ≤ 0.92 AND raw ≥ +1.0; else T2 if T2 meets both; else STOP (reason "no truncation meets the M ratio and raw rule"). Then STOP if the 95% interval of mcp under the chosen truncation excludes 0 (reason "control biased on dev").

`a_conf_pilot.decide`, applied to the unrounded `rule_inputs` (`ORDER = ('T1', 'T2')`, `M_RATIO_MAX, RAW_MIN = 0.92, 1.0`):

```python
def decide(res):
    """res[T] = {'m_ratio', 'raw', 'mcp_lo', 'mcp_hi'}, unrounded. Returns (primary, stop_reason, chosen)."""
    pick = next((t for t in ORDER if res[t]['m_ratio'] <= M_RATIO_MAX and res[t]['raw'] >= RAW_MIN), None)
    if pick is None:
        return 'STOP', 'no truncation meets the M ratio and raw rule', None
    lo, hi = res[pick]['mcp_lo'], res[pick]['mcp_hi']
    if lo > 0 or hi < 0:
        return 'STOP', f'control biased on dev: the 95% interval of mcp under {pick} excludes 0', pick
    return pick, None, pick
```

An interval with an endpoint of exactly 0 covers 0 (as K2's `lo <= 0.0 <= hi`). A T1 that meets the M-ratio and raw rule but whose interval excludes 0 is STOP: the code does not fall through to T2. Planning σ = max(23.0, 1.25 × σ_mcp of `chosen`), with the admission chances at n_test 60,000 by the formula of prereg §7.8 (`Φ((T − b)/se_c) − Φ((−T − b)/se_c)`, T = 1 − 3.699·σ/√60,000, se_c = σ/√8,000), for the record only; both are null when no truncation qualifies.

## 7. After the run

- The coordinator pins the json on the LOG (sha256) and asks one judge to read the result against the rule (labels recomputed from `rule_inputs`).
- If `primary_truncation` is T1 or T2: the PILOT SLOT of prereg v3 §1.4 is filled by key from `slot` (each value copied, nothing else edited; the fill is shown as an OLD/NEW diff), and the filled v3 goes to round 2 of CC-463.
- If STOP: no registration; the design goes back to the panel with the json. Nothing of A-CONF is downloaded or rented.
