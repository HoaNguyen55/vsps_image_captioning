# Open items: registration A-GONOGO (`2026-12-03_a_gonogo`), 2026-12-02T18:23Z

**G0-REG ruling CC-608:** O-T, O8, O8′, G-2 (the default kept: CON (ii) stays), G-3, G-4, O22 and O12 are ruled in PREREG Section 18, and G-6 moves to G1 (J04). Where a default below differs from Section 18, Section 18 applies. G-1 remains with the investigator (default: CON (i)). G-5 remains with team-lead.

Each item carries a recommendation and the default that applies if no answer comes. **For every item that gates the run on real data, the default is that the run does not happen.** Code, synthetic self-tests and the registration text are reversible and proceed. Items carried from v3 keep v3's ids (O-T, O4, O8, O12, O22); new items are G-1 to G-7.

## For the investigator (his own words are needed)

**G-1. When may the one run happen? (PI-1202m item 19.)** PI-1202m item 19 puts every laptop label run of Paper A after both annotators finish (his re-labelling PI2 and the second annotator R3), each run its own named exception to PI-1111j, with no rating server running; OPS-1202dc also makes registered laptop scorings wait for his label CORRECTIONS file. This registration reads the XM3600 references and the Open Images statuses, so the rule binds it. It reads **none** of the completion, re-labelling or second-annotator labels.
- What waiting costs: the go/no-go of Paper A (PI-1203c) waits for R3, the slowest step.
- What an earlier run risks: the result concerns how mentions that the Open Images labels cannot verify are counted, which is what his re-labelling settles; a result read by him before PI2 is frozen could inform PI2. R3 is blind to results, so a result read before R3 finishes does not reach R3 if it is not shown to R3.

*Recommendation:* ask him once: "May the Paper A go/no-go run happen on the laptop after your re-labelling (PI2) is frozen and your CORRECTIONS file is closed, without waiting for the second annotator, as one named exception citing PI-1202m, with the result kept from the second annotator until R3 is frozen?"
*Default:* the run waits until both annotators are frozen and the CORRECTIONS file is closed (CON (i)).

**O-T. Title (carried from v3).** The current title, "Gold Completeness and the Verbosity Slope of Object Hallucination Metrics: A Registered Audit", is supported only if the recall gold alone carries the label step on both backbones and the label gold is at least twice the references within the mapped vocabulary (PREREG 7.1); the printed size ratio 0.87 makes that unlikely.
*Recommendation:* fix now, before any value, "Gold, Scoring Rule and the Verbosity Slope of Object Hallucination Metrics: A Registered Audit". Under NO-GO the report's title is the one of PREREG 7.8.
*Default:* the recommended title is written into PREREG at G0-REG; nothing waits for it.

**O4 (carried, narrowed). Reading of PI-1202m item 19.** The item is posed under the C3 addition but its words are general ("các phép tính có đọc nhãn", computations that read labels). This registration reads it as covering this run. v3's separate question about a label-free S1 host is gone: S1 runs inside the one invocation under the same named exception.
*Recommendation:* as stated, in the same message as G-1. *Default:* this reading.

## For the G0-REG judge

**O8 (carried, C1 rows) and O8′ (new). Changes against the reading PI-1202m approved (PREREG 7.7).** Carried: five players with one precedence and 60 orders (method change), the new term φ_V. New: (a) the go/no-go layer of PREREG 7.8, which reads Sections 7.0–7.1 unchanged and names P_g and R_g as the gold-content players; (b) the scope cut (PREREG 14); (c) the RANKS freeze as an ordering inside one invocation instead of a separate commit.
*Recommendation:* confirm all; none of them makes a reading of a term easier, and (a) only fixes, before any value, what the paper does with the readings. *Default:* as registered.

**G-2. TRUNC-Q order (PREREG 11.4).** v3 made every step wait for A-FAM's `AF_TRUNCQ.json` or its NOT_RUN because v3 ranked mentions inside two TRUNC-Q sources. This registration ranks no mention and cuts no caption; it scores both sources whole through their registered scorers, as Paper A already did. A-FAM clause A4-5 says the TRUNC-Q sources are "truncated and scored only by the licensed `truncq` pass".
*Recommendation:* rule that A4-5 concerns truncation and does not bind a whole-caption re-scoring, so CON (ii) is dropped. *Default:* CON (ii) stays (the run waits for TRUNC-Q or its NOT_RUN).

**G-3. Anchor A7 key paths.** The builder confirms at G0-REG, by key names only (the committed source notes of the paper text and `scripts/paperA/a1_system_robustness.py`, blob ef020729), the paths `families.XM3600.{1 ref, 5 refs, label gold}.{slope_full, loo}` and `families.G2-B xm600.{1 ref, label gold}.{slope_full, loo_min, loo_max}` in `a1_system_robustness.json` (blob fbb957dd). A key that does not exist is dropped and printed; no other key replaces it. *Default:* as stated.

**G-4. The method reviewer's round-3 closure did not run.** Its pending check (re-running `sim/null_calibration.py` for N-01) belongs to C2 and moves. The adopted round-2 C1 fixes have no closure ruling by that reviewer: M2-N-05 (tie rule and "acts against" with leverage; v3 RESPONSE l.19; PREREG 4.4 "Tie rule", 7.0 "acts against"), M2-N-06 (SESOI unit; RESPONSE l.20; PREREG 7.0 (c)), M2-N-07 (Holm over the four group totals; RESPONSE l.21; PREREG 7.0 "Multiplicity"), M2-N-08 (1) (T-C1-VO and T-C1-NONE; RESPONSE l.22; PREREG 7.1), M2-N-12 (P_h split and u_V; RESPONSE l.26; PREREG 4.3 "Structural zeros"), M2-N-13 (Monte Carlo flag; RESPONSE l.27; PREREG 7.0).
*Recommendation:* the G0-REG judge rules each closed or open against those lines, as part of the ruling, with no new panel round (OPS-1202fw). *Default:* an item the judge finds open is a NEXT_ROUND of the registration text, not of the design.

**G-6. The A3 provenance read (O22, AU2-06, AU3-07 (a)).** Before G0-REG a judge runs the one registered command of PREREG 4.1 ("Form of the provenance read") on `xm3600_full_verdict.json` and `xm3600_full_verdict_v2.json` and writes the printed lines into PREREG. Registered whatever it finds: A3 is compared with the 0b2b3aa5 key only.
*Default:* G0-REG does not proceed without this read.

**O22 (carried). The untracked first-backbone scorer.** `evaluate_xm3600_predictions_v3.py` (24356632…) is a registered instrument that was never committed.
*Recommendation:* a separate gatekeeper evidence commit of the file at its pinned bytes, with a judge's byte match and the sentence "pinned 2026-10-21, after its results of 2026-10-15; which script wrote the A3 file is recorded in the A-GONOGO registration". *Default:* it stays untracked and pinned.

**O12 (carried, narrowed). Citations to verify.** Faigle and Kern 1992; Shorrocks 2013. *Default:* not cited; the derivations are printed without authors.

## For team-lead

**G-5. LOG lines owed (R_audit r3 AU2-12 residual; AU-18).** The v3 texts of the DEVIATION supplement (v3 OPEN_ITEMS O20) and of the OPS-1202fk re-stamp (O24) are still not on the LOG; R_audit r3 asks to add its own slips (R_audit r3 Section D). This package's slips are in PREREG Section 0.
*Recommendation:* before G0-REG, team-lead writes v3's O20 and O24 lines as written there, R_audit r3's slips as a second supplement line, and one line for this package: `<UTC> | DEVIATION-1203-a-gonogo-pkg | Package-time slips of registration 2026-12-03_a_gonogo (PREREG Section 0): Read-tool reads without timeout; several ls, grep, wc, date, mkdir and cd prefixes and one for loop outside timeout 300 (inner git calls under timeout 60); one attempted print of the committed A-FAM record data/results/a_family/selftest/COMMAND.txt (home paths masked; nothing printed); one python3 -I import check of numpy. No label, key, assignment, practice, result or test file opened; no network, ssh or sudo.` *Default:* not written; PREREG Section 0 discloses the slips anyway.

**G-7. A-FAM G1 note (v3 O21).** v3 asked for an OPS line telling A-FAM's G1 builder that a later analysis ranks mentions of two TRUNC-Q sources. A-FAM G1 is committed (bbf49ee) and this registration ranks no mention.
*Recommendation:* no line. *Default:* no line.

## Decided (no answer needed)

| Item | Decision | Where |
|---|---|---|
| Scope | C1 factorial on both XM3600 backbones, the leverage and system-jackknife rule, per-system attribution; everything else moves | PREREG 1, 14 |
| AU3-01 | precedence, added parse paths, opened-files record stops G1 | PREREG 10.6 |
| M3-01 | resolved by the cut; ledger re-run, verdict sentences never leave the main text | PREREG 7.6 |
| Hosts | synthetic tests on the PC or a rented host, never the laptop; the real run on the laptop only | PREREG 8 |
| Held-out | xm600 counts all 0 (A-FAM §13.6), repeated at G1 | PREREG 12 |
| LVIS | not part of this registration; PI-1202m's hold stays | PREREG 14 |
