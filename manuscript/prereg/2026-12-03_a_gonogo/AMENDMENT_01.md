# Registration A-GONOGO, AMENDMENT 01: the two lexicons that `import score_g2b` reads, added read-only to the P1 and P3 parse lists

- **Amends** `PREREG.md` of registration `2026-12-03_a_gonogo` (sha256 43895574514780902add2ebdb3f44f92dcc1db5961a507c74a0855c203cad5ee, committed at 5a52bf8; unchanged by this amendment), Section 10.6 only.
- **Ruling.** CC-610 (IRREVERSIBLE tier, bar 85), written in by the judge. Text written 2026-12-02T20:14Z (`date -u`).
- **State when written.** Before any registered self-test of the code and before any real-data step. No caption, reference, label, status, anchor key or result file of the project has been opened for this registration's run; nothing has been computed on real data.

## 1. The change

The **parse list P1** of Section 10.6 gains exactly two entries, both **read-only**:

| Path | sha256 (`git show 5a52bf8:<path> \| sha256sum`) | git blob at 5a52bf8 | Last commit | Bytes |
|---|---|---|---|---|
| `data/coco_probe/coco80_vi.json` | 926e08571ef6e80a7f8aae8f2b73753d6c5c54c431a750ba2b67bfaae71b540b | 49e77f635a07b0d3e42003bab03457c34e56d9ff | ee7cad1 | 5,337 |
| `data/coco_probe/chair_synonyms.txt` | b685537b36fe21b791c87151b96a991ceb582edff19f3da204dcc7a7905502f2 | 44c16d179683468892d9e85e26d2de7aca95a5e9 | 1f30d09 | 3,577 |

Parse list P3 is "P1 plus …" (Section 10.6), so both entries are on P3 as well. The sha256 values equal the pins of these two files in the G2-B registration `manuscript/prereg/2026-10-18_g2b_qwen3vl_ladder.json` (`frozen_files.instruments`), and HEAD and the working tree held the same bytes when this text was written.

**Nothing else changes:** no other path, list, phase, precedence rule, never-list pattern, custody rule, reading, statistic, threshold, verdict rule, sentence or output. The two files stay on the hash-only list as well; under the precedence rule of Section 10.6 (AU3-01 (a)), a path on the current phase's parse list may be opened from any frame, so the frame binding of the hash-only list no longer applies to them.

## 2. Why

- `scripts/g2b/score_g2b.py` l.42 (`VI_TERMS, SYN = sc.load_vi_terms(), sc.load_synonyms()`) reads both files when the module is imported, through `scripts/score_coco_probe.py` l.59 (`chair_synonyms.txt`) and l.80 (`coco80_vi.json`). `bracket.load_modules` imports `score_g2b` in phase P1, so the open comes from no `check_pins` frame.
- Both files are G2-B `frozen_files` instruments, hence on the hash-only list, and on neither registered parse list. Under Section 10.6 as registered the audit hook refuses them: the one invocation would end in a `NOT_RUN` record at `bracket.load_modules`, and self-test T9 fails. Section 10.6 fixes the remedy: "Any path outside the registered lists stops G1, and the fix is an amendment ruled before any real data."
- The code writer foresaw the stop from the code (package README, "Foreseen G1 stop"). The judge confirmed it with a synthetic spot check: in the T9 record both files are opened in phase P1 from `score_coco_probe` frames, and no other path outside the registered lists is opened (the one other recorded event came from the spot check's location on the laptop, not from the route; CC-610).

## 3. What the two files are

Public word lists of the matcher: the COCO-80 class names with their Vietnamese terms, and the English CHAIR synonym list. They are not labels, golds, references, captions, keys or results, and no never-list pattern matches their paths. They are code-side inputs of every score of Paper A and of the G2-B registration.

## 4. Their check

- Their sha256 is checked by `score_g2b.check_pins` against the G2-B registration, inside `bracket.load_modules`. In that pinned function the import that reads them comes before the check; this order is not changed here.
- A mismatch stops **both** backbones by the G-CENSUS rule of Section 10.5, so no number is computed from changed lexicons.

## 5. Effect on what was fixed before any value

None. The pinned route already loads the lexicons whenever it imports `score_g2b`, as it did for the registered scores behind the anchors, so adding them to the parse list changes which opens the hook allows, not what is computed. The verdict rule, the readings and every sentence of Sections 7 and 18 are unchanged.
