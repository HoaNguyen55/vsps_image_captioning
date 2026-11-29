# The W25 adapter of CC-547a, as written (2026-11-29, 14:35Z–15:15Z, laptop)

What it follows: `~/vsps_out/judge_cc547a/CC-547a_AS_RECEIVED.txt`, read in full, together with the lead's correction that a W25 hit removes the image from the pool and does not block night_t0. Only an incomplete pass blocks night_t0.

Rules kept while writing it:
- No real COCO image was used, except the pool that was already staged and the restval id list from `dataset_coco.zip`. From both, only counts were printed.
- No pilot model was run, and there was no ssh.
- Every Python call ran with `-I -B`.
- Nothing was read on /mnt/d.

## Files
| file | what it is |
|---|---|
| `w25_adapt.py` | The adapter: `decide`, `names`, `gate`, `--selftest`. |
| `host_w25.sh` | The host wrapper: stages restval into tmpfs, runs `decide`, deletes the images and logs it, with a trap on every exit. |
| `test_host_w25.sh` | The wrapper test: 20 synthetic JPEGs and a stub decide. |
| `mutants.py`, `mutants.json` | 26 of my own mutants, all killed. |
| `w25code.tar` (40f26e9d), `w25code.sha256` | The bundle for `--code-root` on the host (contents below). |
| `RUN_NOTE.md` | Exact host commands for RELATION's pool and for XLING's drawn 3,000. |
| `selftest_bundle.txt`, `test_host_w25.out` | Test outputs. |

The bundle holds:
- the W25 import closure: `w25.py` d6d12780, `build_memory.py` e771b92d, `match_openviic.py` c0d9dd30, `common.py`, `cen_fetch.py`, `decode_icl.py`, `decode_hf_vlm.py`, `decode_qwen3vl.py`, and `evaluate.py` (only as a root marker);
- RULE.md 289c0a59, ut2402.txt 3969bfd4 and the feature-venv freeze 1a639a50.

It was extracted into a fresh folder and its sums check OK. `load_w25` and `K.ids("ut2402")` (which gives 2,402) work from there, and the selftest passes with `--code-root` set to it.

## How it meets CC-547a
- **Imports.** It imports `w25.py`, `build_memory` and `match_openviic` unchanged. All three, plus RULE.md, are sha-checked before any import, and a changed `w25.py` is refused (tested). It contains no rule code.
  - Per-set rule and union: `w25.decide`, which calls `w25.rule` (`build_memory.near` ∨ `w25.sscd_any` > 0.75).
  - Feature files: `w25.load` and `w25.save`.
  - Features: `w25.bm().features`.
  - SSCD weights: `w25.ok_sscd` checks the 9f26bd4c pin.
- **Query side.** It is given by `--query-list`: RELATION's pool or XLING's `drawn.txt`.
  - Every id must be in Karpathy `train`, per `dataset_coco.zip` at its 4cfd7013 pin.
  - Each image is checked against `--query-sha`, a sha256sum list.
  - Features are computed fresh. The query side is x, so its mirrored hashes count.
- **Comparison sets.**

| set | how it is given | checks |
|---|---|---|
| KV | `--kv-feats` + `--kv-sha`, so the judge binds the file: `tier3.npz` 32e42476 or C-EN's 9783f7a6 | no unreadable row, finite SSCD |
| UT-2,402 | `--ut-feats` + `--ut-sha` (CC-153's file 17d3ebf0), or `--ut-images` + `--ut-sha-list` (N7: recompute) | ids must equal the pinned `ut2402.txt` |
| restval | every Karpathy `restval` id, from `--restval-images-dir` | features computed in memory, never written |

- **FAULT rule.** Any lost or unreadable image in the query, restval or UT side, any unreadable row in a feature file, or any image that differs from its sha list is a FAULT, and no record is written. A wrong pin or a wrong UT set is a REFUSED, also with no record.
- **Outputs.** It writes `w25_excluded_ids.txt` (query ids only), then `w25_decide.json`, then `w25.json`, last.
  - `w25_decide.json` has schema vsps.w25.v1 as `w25.decide` writes it. It adds `n_query`, `n_sets`, the input shas (query list, query and restval image-sha digests, KV, UT, zip, the four code pins, SSCD), and a note that `n_ut` and `pool_after` count the query side.
  - `w25.json` is `{drawn_sha256, complete: true, removed, w25_decide_sha256, rule_sha256, w25_py_sha256}`.
  - All three are written as tmp files and then renamed.
- **One look.** A folder that holds `w25_decide.json` is refused, and nothing in it changes (tested).
- **Gate.** `gate` writes night_t0 only when all of these hold:
  - `w25.json` exists, says `complete: true`, and its `drawn_sha256` matches this query list;
  - `w25_decide_sha256` matches the `w25_decide.json` beside it;
  - `night_t0` does not already exist.

  Hits do not block: the selftest passes the gate with 3 hits.
- **Host wrapper.**
  - It refuses an SHM folder that already exists or is not under `/dev/shm`, and it checks free tmpfs space.
  - It stages the restval names (from `w25_adapt.py names --split restval`: 30,504 on the real list, count only), with three fetch passes for missing files.
  - It runs `decide --restval-images-dir SHM`, then deletes the folder and logs the file count, through a trap that also fires on a crash.
  - Any image still lost after the three passes is left to `decide`, which FAULTs.

## Tests
- **Selftest** (`--selftest`, about 40 s, synthetic shape scenes with the real SSCD weights). It passes on the laptop, both with `o31_code2_src` and with the extracted bundle as code root. It checks:
  - **The pass.** An exact byte copy of a KV image is caught by C1, a mirrored copy of a restval image by C2 through the mirrored hashes, and a cropped, desaturated copy of a UT image by C3 only (C1∨C2 is 0 for it). All three are removed; the unrelated image is kept. `removed` is [1, 2, 3] and `pool_after` is 1. The `w25.json` keys and values and the `w25_excluded_ids.txt` content are checked.
  - **One look.** A second run is refused and the files are unchanged. The UT feature-file path gives the same result, and a wrong UT sha is refused.
  - **FAULTs, each with no record:**
    - an unreadable restval image;
    - a lost restval image;
    - an unreadable query image;
    - a lost UT image;
    - a query image that differs from its sha;
    - a KV file with an unreadable row.
  - **REFUSED:**
    - a wrong KV sha;
    - a UT set other than the expected ids;
    - a query id outside Karpathy train, with its image present;
    - an unpinned zip;
    - a changed `w25.py`.
  - **Gate:** refused with no record, with another query list, with `complete: false`, and with an edited `w25_decide.json`. It passes with 3 hits and then refuses a second time.
- **Wrapper** (`test_host_w25.sh`, local `http.server`, no COCO image): ALL 4 CASES PASS.
  - Everything is staged and handed over, and the files are deleted and logged.
  - A lost image gets three passes, then rc 1, and the files are deleted.
  - An existing SHM folder is refused and left untouched.
  - A crashed decide still has its images deleted by the trap.
- **Mutants** (`mutants.py`): 26 of 26 killed (`mutants.json`): 22 on the adapter (selftest) and 4 on the wrapper (wrapper test).
  - In round 1, 2 survived: a feature file with an unreadable row, and the query-split check. I added the two tests above, and round 2 killed them.

## Not done here, and owed
- CC-547a W5: one judge reads `w25_adapt.py` and `host_w25.sh` as code, and the selftest passes on the host for both pilots.
- The W5 judge binds the KV file.
- The real pass runs only on the rented host (RUN_NOTE.md sections 2 and 3).

## Superseded
- `../step2/host_w25_restval.sh`, `w25_restval.py` and `test_host_w25_restval.sh`, and the gate text of `../step2/RUN_NOTE_FIX.md` section 3, which blocked night_t0 on hits. They stay frozen at step2's SHA256SUMS bed2a577.
- The `-E -s` lines of RUN_NOTE_FIX.md sections 1, 4 and 5 still hold.
