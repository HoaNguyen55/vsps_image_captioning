# Open items: registration A-FAM (`2026-12-02_a_fam`), 2026-12-02T09:25Z

Each open item carries a recommendation and the default that applies if no answer comes. **The default for every investigator item is that nothing runs.** The question numbers Q1–Q15 are those of the design (`~/vsps_out/a_family_design_v4/OPEN_QUESTIONS.md`), because `PREREG.md` cites them; items for team-lead are numbered T1–T3. The decided questions are listed at the end with the place in `PREREG.md` that carries each decision.

## For the investigator (his own words are needed)

**Q1. The run-host session and the model snapshot.**
- The decode needs the run host on for about 7–10 hours (PREREG Section 13.7; the figure is replaced by a measured value before G1, G1 item 6).
- The model is obtained on the laptop only (PREREG Section 13.4). First, the A-E3 snapshot of `CohereLabs/aya-vision-8b` at revision `d7601ac8` is checked against the 13 registered pins by sha256 only; if it matches, no token is used. Otherwise his stored read token is passed on standard input of one command on the laptop, once; it is never written, put on a command line or in the environment, and it goes to no run host by any route.
- The token is his, so the snapshot check and the fetch wait for his go. The Aya gate was accepted on his account on 2026-10-30 (PI-1030a), so no new click is expected.
- The answer gates the pre-decode record and the first decode (PREREG Section 17a). It does not gate G1 or TRUNC-Q.

*Recommendation:* ask him once, together with Q5: "We will reuse the A-E3 snapshot of Aya-Vision-8B if its 13 pins match; otherwise we fetch it on the laptop with your stored read token on standard input of one command, with nothing written. The run host has to stay on for about 7–10 hours. May we?"
*Default:* the snapshot check, the fetch, the pre-decode record and every decode wait until he answers.

**Q5. Custody and the run host, after his label CORRECTIONS file is closed.**
- PI-1127a: "Paper A custody still binds (the PI is the held annotator: no Paper A pilot output on his PC)". Only his own words lift it; a recommendation does not, and closing the CORRECTIONS file does not either.
- His PC is used only if he (a) confirms in his own words that the custody rule has lapsed for this study and (b) has closed his label CORRECTIONS file. Otherwise the decode runs on a rented host (PI-1129b) under the same allowlist and token rules (PREREG Sections 13.2–13.4); no label, key, reference or label map reaches it.
- On either host, no decode starts before his label CORRECTIONS file is closed.

*Recommendation:* "Run the decode on a rented host once your CORRECTIONS file is closed; use your PC only if you say that PI-1127a no longer applies to this study."
*Default:* **nothing runs** until he answers, and no decode runs before his CORRECTIONS file is closed. TRUNC-Q needs no run host; it waits only for G1, the closing of the CORRECTIONS file and its own licence (LOG OPS-1202dc).

## For team-lead

**T1. A separate INCIDENT line for the H3 read (round-4 A4-1).** The read is recorded as the EXPOSURE clause of LOG OPS-1202db (decisions LOG l. 3899). That line does not say that the read was outside the instruction that no result file be opened, nor when it happened. The v4 reviser's two process slips and this builder's process note are disclosed in PREREG Section 15; OPS-1202df already records the v4 slips.
*Recommendation:* add one new INCIDENT line that states the two missing facts (outside the instruction; the time of the read as the v3 reviser states it), citing OPS-1202db, which is not edited. *Default:* no new line; G1 item 14 accepts OPS-1202db alone.

**T2. Does the AN2-PRINT licence wait for the CORRECTIONS file?** LOG OPS-1202dc makes AN2-PRINT independent of Q1/Q5 and says nothing is read before its licence line; it does not say whether the licence waits for the investigator's label CORRECTIONS file.
*Recommendation:* no wait. The block reads one committed result file on the laptop and touches no label, custody or token question (AN2PRINT_BLOCK Section 9). *Default:* the licence line states the choice.

**T3. The registration JSON is written at G1, after this commit.** The task fixes the text first and writes code after the commit. The machine-readable JSON, whose sha256 is the `prereg_sha256` of every output and part of every run key, is therefore written at G1 by the rule fixed in this text (PREREG header "Commit order", Section 14.1), and G1 checklist item 18 compares it field by field with this text before any output exists.
*Recommendation:* accept; the JSON holds no value that this text does not fix, and nothing is decoded or scored before G1. Alternative: write the JSON now and commit it with this text (it then needs its own judge read now). *Default:* the JSON at G1, as registered.

**Answered after this file was frozen (CC-602r J03):** LOG OPS-1202dj (2026-12-02T09:32:48Z): T1 yes, the INCIDENT line is INC-1202a (same time; cites OPS-1202db, which is not edited); T2 the AN2-PRINT licence does not wait for the CORRECTIONS file; T3 accepted, the registration JSON is written at G1 by the registered rule.

## Decided (no answer needed)

| Q | Decision | Where |
|---|---|---|
| Q2 | RUNG (`two`; `detailed320` only where the `detailed-T0` hit-max share is at least 0.5, checkpoint C1) and TRUNC are registered; a KS2 cut drops `two` first; AF-R1 printed "not run" when RUNG was not decoded (B6) | PREREG 6, 9, 12 |
| Q3 | Fallback if Aya fails KS1, KS1b or KS1c: STOP and report. A fallback needs its own amendment. The candidate is Gemma-3-4B-it: its pins are filled (`A_E3_REG_v2.json` key `gemma3_4b_lb26`, revision `093f9f38…`), it needs venv-lb26 (torch 2.6.0+cu124; under venv-lb it fails at load, A-E3 "MODEL FAIL" twice), so its KD packages differ, and it was decoded on xm600 in A-E3, so its xm600 rows would be outcome-informed | PREREG 3, 10 |
| Q4 | The "four LVLMs not used in the XM3600 label-gold tests" clause gets "when this (that) test was registered" in all five places, in one writer change, only once the Aya xm600 scoring has happened | PREREG 12 |
| Q6 | Snapshot checksum: the 13 pins fix the bytes; `SHA256SUMS` in the registered byte form goes into the committed pre-decode record after G1; the decoder and scorer bind it in memory (checks (i)–(vi)) | PREREG 4, 13.4, 17a |
| Q7 | Host bundle: committed `SYSTEM_PACKAGES.txt` (`2c938374…`); PC python3.10 substitutes in an operator note; rented 24.04 python3.10 from deadsnakes, patch level recorded as a deviation | PREREG 4, 13.8 |
| Q8 | KN1: the N1 sign-flip claim is restricted to the Qwen backbones, not dropped (B2) | PREREG 10, 12 |
| Q9 | No Aya English runs and no other image sets; stated as a limitation | PREREG 2 |
| Q10 | G2-B prediction ids kept; every prediction carries `registration`; the paper writes "E1 (Aya)" | PREREG 9 |
| Q11 | xm600 is outcome-informed for Aya (A-E3 greedy captions exist and are printed): option 1, the G2-B `exposure.uv231_handling` form (a FAIL counts; a PASS is not counted as support from unseen outputs; sentence X). The unseen-output support for the family half of P10 rests on cv295 | PREREG 2, 9, 12 |
| Q12 | Held-out overlap check, counts only, key per list; registered counts: cv295 295 in the C-EN COCO test list and 5 in the VSPS-J M0 Karpathy-test list, both spent; every other pair 0; at G1 a count other than these stops G1 (CC-602r J02) | PREREG 13.6; G1 item 2 |
| Q13 | One registration; TRUNC-Q scored after G1 under its own licence, after the CORRECTIONS file is closed, without waiting for Q1/Q5 (LOG OPS-1202dc) | PREREG 6a |
| Q14 | AN2-PRINT: panel, then its own one-judge read and licence, independent of Q1/Q5 (LOG OPS-1202dc) | PREREG 16; `AN2PRINT_BLOCK.md` |
| Q15 | Answered (LOG OPS-1202df): the H3 read is OPS-1202db, the coordinator's answers are OPS-1202dc, both in the decisions LOG; the remaining choice is T1 | PREREG header, 15, 17 |
