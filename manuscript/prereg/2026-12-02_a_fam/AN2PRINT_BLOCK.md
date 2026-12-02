# AN2-PRINT: printing the registered A-N2 per-model ladder verdicts (block for its judge)

- **Written:** 2026-12-02T08:50Z (`date -u`) as part of design v4; the round-4 wording fixes M4-3 and A4-6 applied 2026-12-02T09:25Z for the registration package (`PREREG.md` Section 16 of registration `2026-12-02_a_fam` points here; this file is the only copy of the design).
- **Status:** design, not run. No value of the result file was read to write it. The panel round 3 found no BLOCKING or MAJOR objection; its one MINOR finding (R3-15: which bytes are hashed; what "hold" means) is applied in Sections 3 and 7. Panel round 4 ruled the block ready for its own judge (SYNTHESIS §4); its two wording findings are applied: M4-3 (K3 names the part, Sections 6 and 7) and A4-6 (one order, the judge's inputs, the subprocesses; header, Sections 3, 5 and 6, UML diagram 2).
- **Order (coordinator, LOG OPS-1202dc; one order everywhere, A4-6):** panel review (done, rounds 3 and 4) → a one-judge ruling on this design → self-test on synthetic data (Section 6), with its record and sha256 → a licence line `LIC-<id>-an2-print` in the LOG that quotes the self-test record's sha256 → one run → a judge read of the printed table → writer use. Nothing is read from the result file before the licence line. It is independent of the Aya registration's G1, of any Aya decode and of TRUNC-Q.
- **What the judge of this design is given:** this file; the A-N2 registration `manuscript/prereg/2026-10-19_a_n2_lvlm_gold_ladder.json`; the scorer `scripts/lb/score_a_n2.py`; Paper A at b04c771 (Section 6.3 A-N2 paragraph, Table S4.0 rows A13 and A14, Table S7.5d). **Not given, and not to be opened:** the panel round-2 reviews in `~/vsps_out/panel/a_fam_r2/` (they print A-N2 values read from the result file) and the result file itself.

## 1. Why

Paper A prints the A-N2 per-model ladder (prediction LBA-P2) only in summary. Paper A at b04c771, Section 6.3: "FAIL on COCO-295: Qwen3-VL-8B fails the complete-gold part (−1.124 [−11.52, +6.62]) and two models are INCONCLUSIVE, while all 8 models hold on UIT-ViIC"; Table S4.0 row A14: "Eight LVLMs: per-model ladder (LBA-P2 …) | registered | FAIL (COCO-295)". Which two models are INCONCLUSIVE, which models PASS on COCO-295, and the part values are not printed. A-N2's own reporting rule, `reporting[0]` of the registration, reads: "LB-A verdicts are registered SECONDARY: they appear in the body (Section 7) as computed (PASS, FAIL, INCONCLUSIVE, NOT_EVALUABLE) with the clean-set sizes, never in the abstract or the conclusions". This block prints them as computed. No statistic is recomputed and nothing new is estimated.

Tier wording: the registration lists LBA-P2 with `"tier": "primary"`, while `reporting[0]` calls LB-A verdicts "registered SECONDARY". The block quotes both and does not resolve this; the paper's existing wording ("registered secondary", Section 6.3) stands unless the judge rules otherwise.

## 2. The registered prediction (registration text, not a result)

LBA-P2, sets `cv295` and `uv231en`: "per model m, compound of `slope[refs_all](PAIR_m) - slope[refs1_randk](PAIR_m)` sign_gt_0, `slope[complete](PAIR_m) - slope[refs_all](PAIR_m)` sign_gt_0 and `slope[complete](PAIR_m)` sign_gt_0; per set models_compound". Eight models, in registration order: `llava15_7b`, `llava_ov_7b`, `qwen25vl_3b`, `qwen25vl_7b`, `qwen3vl_8b`, `internvl3_8b`, `idefics3_8b`, `smolvlm2_2b`.

## 3. Input: which bytes, checked how (R3-15 (i))

- **Bytes:** the output of `git -C /mnt/d/vsps_image_captioning cat-file blob 80405b1:data/results/a_n2/a_n2_run.json` (`cat-file blob` has no textconv path, unlike `git show`; A4-6). The working-tree file is never opened, so the rule does not depend on the working tree being unmodified.
- **Checks on those bytes, before parsing:** `git rev-parse 80405b1:data/results/a_n2/a_n2_run.json` equals `65d34fb73fb2c96370350e963570809146aadabb`; the git-blob sha1 of the bytes, computed in Python as `hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()` (no subprocess; A4-6), equals the same id; the sha256 of the bytes begins with `1f6ce422`, the prefix in Paper A's source comment. Any failure: the script stops and prints only which check failed.
- **Writer of the file (layout source):** `scripts/lb/score_a_n2.py`, git blob `7d48dde0d20e49b54e25e93d61fecfb0cf096548` at both 80405b1 and HEAD 2fa8bf6 (sha256 `6946bc4b…`). Its `analyse()` writes, per set, `{models_kept, models_left_by_KM, n_images, analysis_set_n, verdicts_on_analysis_set, sensitivity_all_images}` under the top-level key `datasets`; `stats()` writes, inside `verdicts_on_analysis_set`, `LBA-P2 = {models: {<m>: {parts: [{stat, rule, point, ci95, verdict}], verdict}}, verdict}`, where the outer `verdict` is `models_compound`.

## 4. What is displayed: exactly these leaves

For each set `<ds>` in (`cv295`, `uv231en`):

| Leaf | Shown as |
|---|---|
| `datasets.<ds>.n_images` | integer |
| `datasets.<ds>.analysis_set_n` | integer (the clean-set size of `reporting[0]`) |
| `datasets.<ds>.models_kept` | model ids |
| `datasets.<ds>.models_left_by_KM` | model ids |
| `datasets.<ds>.verdicts_on_analysis_set.LBA-P2.models.<m>.parts[i].stat`, `.rule`, `.point`, `.ci95`, `.verdict` (i = 0, 1, 2) | the stored strings and numbers, full precision (`repr`), `nan` and `null` as stored |
| `datasets.<ds>.verdicts_on_analysis_set.LBA-P2.models.<m>.verdict` | the per-model compound |
| `datasets.<ds>.verdicts_on_analysis_set.LBA-P2.verdict` | the per-set `models_compound` |

- **Total over the eight registered models:** one row per model and set, in registration order. A model in `models_left_by_KM` gets the state "left by KM" and empty part cells. A model in neither list is a STOP (the file's layout differs from the scorer's).
- **Never displayed or written to the output:** `LBA-P1` (already printed as Table S4.0 row A13), `descriptive`, `sensitivity_all_images`, `runs`, `kill_rules`, `excluded_runs`, `inputs_sha256`, and every other key. The script must parse the whole JSON to reach the leaves; it copies nothing else. A missing leaf path stops the script, which then prints the key names on the path (names only, no values).

## 5. Code and output

- `scripts/an2_print/print_lbap2.py` (new, about 80 lines), laptop only, `timeout 300 python3 -I -B`, no network, no ssh. It starts exactly two subprocesses, one `git cat-file blob` and one `git rev-parse`, and writes only its outputs (A4-6).
- Output: `data/results/an2_print/AN2_LBAP2_TABLE.tsv` (columns: set, model, language model, state, part index, stat, rule, point, ci95 low, ci95 high, part verdict, model verdict, set `models_compound`, `analysis_set_n`, `n_images`) and `AN2_LBAP2_TABLE.json` (the same leaves in the source key shape), each with a `.sha256` sidecar, committed through the gatekeeper after the judge read.
- **Language-model column:** a fixed table in the script, one entry per model, each with its source. Proposed entries, from the builder's knowledge and **not verified**; the judge checks each against the model card at the revision pinned in the A-N2 registration's `models`, or a Paper A supplementary model table:

  | Model id | Language model (proposed) |
  |---|---|
  | `llava15_7b` | Vicuna-7B v1.5 (Llama 2 base) |
  | `llava_ov_7b` | Qwen2-7B |
  | `qwen25vl_3b` | Qwen2.5-3B |
  | `qwen25vl_7b` | Qwen2.5-7B |
  | `qwen3vl_8b` | Qwen3-8B |
  | `internvl3_8b` | Qwen2.5-7B |
  | `idefics3_8b` | Llama-3.1-8B |
  | `smolvlm2_2b` | SmolLM2-1.7B |

  The paper never writes "non-Qwen" (CC-184 F3); sentence M names language models.

## 6. Self-test (before the licence, on synthetic data only)

On a synthetic JSON of the same key shape (8 models × 2 sets, one model left by KM on one set), served through a synthetic git repository so that the `git cat-file blob` path is exercised; it runs before the licence, and its record (JSON with its sha256) is quoted by the licence line (A4-6):
- the table round-trips: re-parsed values equal the source strings and numbers, `nan` and `null` included;
- the output's key set equals the leaf list of Section 4 exactly; a mutant that copies `descriptive` or `LBA-P1` fails the test;
- refused, each by its own mutant: a changed blob id; bytes whose sha256 prefix differs; a working-tree file that differs from the blob (the script must still read the blob, and the test checks that the working-tree file was never opened, by an audit hook on `open`); a missing leaf (stop, key names only); a model in neither KM list;
- a mutant that rounds a value is caught;
- an audit hook on `subprocess.Popen` counts exactly two subprocesses (`git cat-file blob`, `git rev-parse`); a mutant that starts a third is caught (A4-6);
- the consistency mapping of Section 7, with one mutant per check: "hold" read as "not FAIL" (caught on a synthetic file with one INCONCLUSIVE model on `uv231en`); the INCONCLUSIVE count off by one; the FAIL model not `qwen3vl_8b`; the FAIL part's rounded values differ; **the FAIL values placed on part index 1 instead of part index 2 (K3 must fail; M4-3)**; `models_compound` on `cv295` not FAIL.

## 7. Consistency check with the paper (registered mapping; R3-15 (ii))

Run on the real table after the licence; prints PASS or the failed check with counts. The mapping of the paper's words to verdict states is fixed here, before any value is read:

| # | Paper statement (b04c771) | Check |
|---|---|---|
| K1 | "FAIL on COCO-295" (Section 6.3; Table S4.0 A14) | `cv295` `models_compound` = FAIL |
| K2 | "Qwen3-VL-8B fails …" | on `cv295` exactly one model has compound FAIL, and it is `qwen3vl_8b` |
| K3 | "… the complete-gold part (−1.124 [−11.52, +6.62])" | **"the complete-gold part" is part index 2, `slope[complete](PAIR_m)`, the endpoint** (index in `cfg["p2"]` order, as `score_a_n2.stats` writes the parts; M4-3): that model's part index 2 has verdict FAIL, point rounded to 3 decimals = −1.124 and interval rounded to 2 decimals = [−11.52, +6.62]. Part index 1 (`slope[complete](PAIR_m) - slope[refs_all](PAIR_m)`) also contains `slope[complete]`; values that match on part index 1 only are a K3 failure. A FAIL whose interval covers 0 is consistent with the verdict rule (`sign_gt_0` fails on `point <= 0`, `score_g2b.verdict`) |
| K4 | "two models are INCONCLUSIVE" | on `cv295` exactly two models have compound INCONCLUSIVE |
| K5 | "all 8 models hold on UIT-ViIC" | on `uv231en` `models_left_by_KM` is empty and **all eight per-model compounds are PASS** |
| K6 | Table S4.0 A14 lists FAIL for COCO-295 only | `uv231en` `models_compound` is not FAIL |

**Why "hold" = compound PASS (one choice, written now).** The paper sets "hold" against "INCONCLUSIVE" in the same sentence, so the plain reading is PASS. The stricter reading also has the cheaper error: if a model is INCONCLUSIVE on UIT-ViIC, K5 fails and the result is a STOP and a text check, whereas the looser reading ("not FAIL") would let a sentence that overstates the result stand.

**Mismatch:** a STOP to team-lead. The table is not used in the paper until the paper sentence is corrected under its own ruling; the table itself is still committed as computed.

## 8. Paper use (writer, after the judge read)

- One table in Supplementary S7, next to Table S7.5d: the per-model parts, compounds and `models_compound` per set, with the clean-set sizes, as computed.
- Sentence M in Section 6.3 (Paper A writer text; the Aya registration fixes only its Aya clause MA) takes the per-model outcomes from this table, as computed, in the body only. **Never in the abstract or the conclusions** (`reporting[0]`).
- The P10 reply of the response letter may cite the table.

## 9. Timing

The block needs no decode, run host, token or label file: one committed result read on the laptop. LOG OPS-1202dc says the block is independent of Q1/Q5 and that nothing is read before the licence line; it does not say whether the licence waits for the investigator's label CORRECTIONS file to be closed. Recommendation: it does not wait (no label or custody question). Default: the licence line states it (OPEN_ITEMS T2).
