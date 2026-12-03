# UML: registration A-C3-AGREE (`2026-12-03_a_c3_agree`), from C3 design v3b (Paper A), 2026-12-03

**Registration note (CC-612).** These are the design v3b diagrams, kept as registered, with the edits below. Section numbers (§) refer to PREREG Part II; R.x to PREREG Part I. Under OPS-1202gt the primary outputs are P1 agreement (box A1: R3 against the original answers and against PI2; per session and question type, grid R.3), P2 test-retest (PI against PI2, box A1) and P3 propagation and tipping (box A2: tipping, step 0, H-C3b, Δb_F, gold variants, H-C3c); H-C3a is the exploratory E-C3a. The registration is committed before the new annotator's first session; P0 follows it and precedes that session.

Activity and data-flow diagrams of the method and the process in `DESIGN.md` v3b (now PREREG Part II) (the closing pass of v3). Section numbers (§) refer to `DESIGN.md`. **Nothing in these diagrams has run on a label.** v3b adds Krippendorff's α beside every κ, with fixed category sets and image-bootstrap intervals (§1, §7), and the full H-C3a simulation (§18). Changes from v2:
- H-C3a's LEAN uses Ψ on two links with the foil floor; Λ is printed only (§3.5);
- H-C3c is read at the dependence floor ν_floor under a Gaussian-copula completion, with fit, convergence and coverage rules, and a fixed ε₀*_{H1a} (§3.4, §6.2);
- PI-1202m grants uses (i)–(iii) and the laptop runs (§0a); INC-1202c sets t_read ≤ 14:32:40Z (§8);
- the R3 session protocol is a separate file with its own LOG line P0, in force before R3's first session; the coordinator starts R3's page and runs the one-server check (§13, §14; `R3_PROTOCOL.md`).

**Hosts.** LAP = the laptop (every label, key, reference and Open Images file; every label read, only as a named exception under PI-1202m, CHO_THAY item 19). TEST = the investigator's PC or a rented host: synthetic self-tests only, named allowlist only (§14). GATE = judge ruling + gatekeeper commit.

**People.** PI = the investigator (original answers; re-labelling as PI2). R3 = the new annotator. CO = the coordinator (starts and stops rating servers, writes session lines). AN = the analyst who runs the pinned scripts (not the PI). J = a judge.

## 1. Method: data flow from files to every computed quantity

```mermaid
flowchart LR
  subgraph IN_LABELS [LAP: label side, read only by pinned scripts from 444 copies, sha256 as argument, table P]
    L_PI["Original answers<br/>scored copy ba362466 (part 1, before verdicts told)<br/>final copy d338896f (part 2); top-up copy (named at G1)"]
    L_PI2["PI2 re-labelling (444 copy at F3)<br/>design-informed from t_read = min(14:32:40Z, his time)"]
    L_R3["R3 answers (444 copy at F4)<br/>annotator field checked"]
    KEY["key.json per session (roles, strata); overlap list"]
  end
  subgraph IN_FIXED [LAP: label-free inputs]
    OI["Open Images statuses + map"]
    CAP["stored caption sets + matcher"]
    REG["a_cert.py 2e872588 (registered functions, streams)"]
    COMMIT["committed 7492a16c, c51ea7dc, f8f236f2, e7185fca"]
  end

  KEY --> ROLE["role and cell c = (O, N) per question"]
  OI --> ROLE

  subgraph A1BOX [A1: agreement, use (i), its own licence line]
    AGR["P1 and P2. unit = one question (image, class); grid R.3: pairs × sessions × question types; categories K3 / K4 / K2 fixed per figure;<br/>every κ with Krippendorff α (nominal) on the same questions; image-bootstrap intervals<br/>headline: original vs R3 on the H-C3b questions (κ, α, PABAK, raw)<br/>beside it: PI2 vs R3 (plan item 3, computed first) with the design-informed clause<br/>PI vs PI2; AC1, 4×4 tables, specific agreement, per-class κ (n ≥ 20)<br/>κ-rule statistic (S11); n_before / n_after at t_read (counts only)"]
  end
  L_PI --> AGR
  L_PI2 --> AGR
  L_R3 --> AGR
  KEY --> AGR

  subgraph A2BOX [A2: one invocation, its own licence line]
    direction LR
    CNT["stage 1 (original answers only): per image and system p, a, h_Y, h_N, ℓ"]
    REPRO{{"(0,0) recomputation vs committed JSON (counts exact, 1e-9)<br/>and vs Table 8/9 at printed precision"}}
    TIP["tipping ε₀*_v: baseline, first and later changes, bracket,<br/>ceiling min ŷ_s, clipping share per grid point, exit direction;<br/>ε₀*_H1a = ε₀*_ci, threat direction, min over ε₁ ∈ {ε̂₁, its upper bound}"]
    S0{{"H-C3c step 0 (post hoc): ε₀*_H1a > r̄_PI(absent, named)?<br/>no change below ε̄ = min(ε̄₀, 0.60): compare with ε̄"}}
    CTRL["stage 2: control tables per annotator and cell an, au, np (Y/U/N)"]
    HC3A{{"E-C3a (H-C3a, exploratory), use (ii): Δ_N bounds; Ψ^probit and Ψ^logit lower bounds; foil floor<br/>NEW HIGHER / LEAN / NOT SEPARATED (floor) / NOT SEPARATED / NO DIFFERENCE<br/>Λ printed; R3 no-rate on np; repeat consistency"}}
    LC["3-category fit (PI,R3), Gaussian copula: at ν_floor = 0.5 and at 0; fit check at both;<br/>(I2) sensitivity row; 2×2 collapse; ν_Z grids → ν*_Z; route difference"]
    FITQ{{"fit p ≥ 0.05 at ν_floor; non-converged ≤ 10% (+∞ each);<br/>C1 coverage level met?"}}
    HC3C{{"H-C3c (conditional on I1 at ν_floor, I2, I4, I5, common rate):<br/>ε₀*_H1a > Holm-level upper bound of ε̂₀,PI at ν_floor?"}}
    CNTR3["stage 3, use (iii): counts with R3's part-1 answers"]
    HC3B{{"H-C3b: each backbone, point > 0 at value and ends, Holm-level lower bound > 0"}}
    DBF["Δb_F = b_F^R3 − b_F^PI, paired, registered streams"]
    SENS["D-C3f, D-C3g (R3 only, intersection, union with ORIGINAL answers, posterior);<br/>D-C3h, naming-source split, D-C3i point (N6 contour), D-C3j (PI arm: upper version)"]
  end
  L_PI --> CNT
  CAP --> CNT
  OI --> CNT
  ROLE --> CNT
  REG --> CNT
  CNT --> REPRO
  COMMIT --> REPRO
  REPRO -- "match" --> TIP
  REPRO -- "mismatch: FAULT, no tipping written" --> FAULT(["LOG; registered verdicts stand"])
  TIP --> S0
  ROLE --> CTRL
  L_PI --> CTRL
  L_R3 --> CTRL
  CTRL --> HC3A
  CTRL --> LC
  LC --> FITQ
  S0 -- "no" --> FITQ
  FITQ -- "yes" --> HC3C
  FITQ -- "no: NOT ESTIMABLE (fit / convergence / coverage); model-free row only" --> HOLM
  S0 -- "yes: SETTLED (post hoc), or FOR A COMMON RATE ONLY; latent rows descriptive" --> OUT
  HC3C -- "holds at ν_floor: PASS; only at 0: PASS UNDER INDEPENDENCE ONLY; else FAIL" --> HOLM
  L_R3 --> CNTR3
  CAP --> CNTR3
  CNTR3 --> HC3B
  CNTR3 --> DBF
  CNT --> DBF
  CNTR3 --> SENS
  LC --> SENS

  HC3B --> HOLM["Holm by branch (§9): expected {H-C3b, H-C3c} k = 2; settled at step 0 → {H-C3b} k = 1;<br/>NOT ESTIMABLE / INDEPENDENCE ONLY / FAIL = not rejected, k stays 2"]
  HC3A -- "unadjusted one-sided α₁ = 0.025; no supportive word" --> OUT["C3_RESULT.json (schema vsps.a_c3.v1, paper_map)"]
  HOLM --> OUT
  TIP --> OUT
  DBF --> OUT
  SENS --> OUT
  AGR --> OUT1["C3_ITEM3.json"]
```

**What never flows.**
- No new label enters a registered verdict.
- No CORRECTIONS file enters any C3 row.
- `labels_R2*` is never read.
- No per-question line and no timing field reaches an output; the only exception is the counts n_before and n_after at t_read.
- PI2 never enters a primary arm.
- Stage 1 opens no new-label file; its file-open log is in the result.

## 2. Process: gates, freeze and hash points, in order

```mermaid
flowchart TD
  S0(["PI-1202k + plan OPS-1202eu 81be8e9e; PI2 under way since 14:14Z;<br/>INC-1202c: PI2 design-informed from 14:32:40Z; PI-1202m 16:15:33Z grants items 18 (i)-(iii), 19"]) --> D3
  P0["P0 (LOG, after the registration commit F0 and before R3's first session): R3_PROTOCOL.md + _en hashed; guideline file named and hashed;<br/>CHO_THAY hashes recorded, not pinned (CC-612 ruling 3)"]
  F0 --> P0
  P0 --> SESS
  D3["Design v3, then the v3b closing pass (this folder) + SHA256SUMS"]
  D3 --> G0{"G0: panel rounds 1-2 ran (round 2: 15 MAJOR, answered in v3);<br/>no round 3: v3b is the closing pass by the coordinator's decision;<br/>the registration judge sees that no panel has read v3 or v3b"}
  G0 -- "judge or coordinator asks for a round" --> D3
  G0 -- "closing pass accepted" --> Q["Neutral message (Part A only; no control quantity, INC-1202c):<br/>Q1 deadline + run at deadline?, Q2 R3 facts, Q3 confirm 18 (i)(ii)(iii),<br/>Q4 fact (time first opened), Q5 commitments, Q7 consent and release"]
  Q --> RG["Registration text (CC-612 builds Part I); table P full sha256 (R.7); never-list from the committed A-FAM JSON 6ec2d026 (bbf49ee) ∪ C3"]
  RG --> G1{"G1: judge CC-612, irreversible ≥ 85; R3 files absent or empty (W1);<br/>item 18 ruled (CC-612 ruling 2); P0 before the first R3 session (W2)"}
  G1 -- "NEXT_ROUND" --> RG
  G1 -- "GO" --> F0["F0: commit; R3 wc -l + sha again; 'complete' trigger checked"]

  subgraph TESTHOST [TEST: allowlist only, synthetic inputs, no .git, never-list refused]
    C1["c3_score.py item3 / score: synthetic worlds, mutants, fractional counts, H2d/H3 mapping,<br/>(0,0) path (JSON + printed precision), copula checks, κ and α reference tables, H-C3a scenario table with clustering,<br/>H-C3c coverage calibration with the registered estimator → percentile level or NOT ESTIMABLE (coverage)"]
  end
  F0 --> C1 --> C2{"code judge read; commit; coverage level recorded"}
  C2 --> F1["F1: table P by sha; live old files' sha; no labels_PI2*/R3* in old folders (names); ~/.bashrc: no rating-server autostart"]

  subgraph SESS [Labelling sessions on the laptop, from P0 on, under R3_PROTOCOL.md]
    CHK["CO: one-server check before each session<br/>(nothing on 8790-8793; then exactly one server.py: --annotator R3 --port 8792 --dir relabel folder;<br/>~/.bashrc clean; labels_PI2 sha + wc -l logged)"]
    R3S["R3 labels; PI2 page never open; CO stops the server when R3 leaves;<br/>labels_PI2 sha + wc -l unchanged; R3 file wc -l + sha"]
    ATT["PI attestation ≤ 24 h (names what was NOT said); R3 account ≤ 72 h"]
    CHK --> R3S --> ATT
  end
  F1 --> WPI2{"PI2 finished?"}
  F1 --> WR3{"R3 finished?"}
  WPI2 -- "yes" --> F3["F3: PI2 444 copies, wc -l, sha"]
  WR3 -- "yes" --> F4["F4: R3 444 copies, wc -l, sha; R3 server never restarted"]
  WPI2 -- "deadline, unfinished" --> DL{"Q1 (b): runs on what is finished?"}
  WR3 -- "deadline, unfinished" --> DL
  DL -- "yes, R3 base part 1 complete" --> F34p["F3/F4 partial: part-1 rows; 're-labelled k of J'"]
  DL -- "yes, R3 part 1 incomplete" --> FB(["Fallback text; disclosure in S11"])
  DL -- "no answer (default)" --> FB

  F3 --> CX{"CORRECTIONS file closed?"}
  F4 --> CX
  F34p --> CX
  CX -- "yes" --> L1{"A1 licence line: PI-1202m, CHO_THAY item 19;<br/>code/input shas, one invocation, nothing on 8790-8793, load, run time"}
  L1 --> A1["A1 (LAP, AN): agreement; C3_ITEM3.json + sha; committed"]
  A1 --> L2{"A2 licence line (as A1)"}
  L2 --> A2["A2 (LAP, AN): stage 1 tipping + (0,0) check; step 0; uses (ii), (iii); C3_RESULT.json + sha"]
  A2 -- "fault" --> FL["code only on the LOG; no rerun without a judge; second fault to the investigator"]
  A2 --> R1{"judge read of the result"}
  R1 --> W1(["W1 writer gate: short forms, 438 of 480 item words + margin ≤ 60 ≤ 550; ≤ 1 table; no figure (§20)"])
  FB --> W1
```

## 3. Who may read what, and when

| Item | Until F3 and F4 | After F3 and F4 |
|---|---|---|
| R3's answer content | R3 only; **not the investigator, even if R3 finished first** | AN's pinned scripts only |
| PI2's answer content | the PI as annotator | pinned scripts |
| R3 and PI2 files: `wc -l`, sha256, time of last line | anyone (logged) | anyone |
| Original label copies, key, overlap list | nobody | pinned scripts (A1, A2) |
| This design, panel files, registration | panel, J, team-lead; **not the investigator** (A2-10: until F3 **and** F4) | everyone |
| The neutral question file (OPEN_ITEMS Part A) and `R3_PROTOCOL.md` | the investigator (no control quantity in either, INC-1202c) | everyone |
| The block of `R3_PROTOCOL.md` marked for R3 | R3 | — |
| `C3_ITEM3.json`, `C3_RESULT.json` | do not exist | after the judge read; not to the investigator before his CORRECTIONS file is closed |
| Labelling page | the annotator in session: image, class, hint, four answers; no caption, system, role or reference | — |

## 4. Blinding and session protocol of R3 (full text: `R3_PROTOCOL.md`)

```mermaid
sequenceDiagram
  participant PI as Investigator (recruits R3; attestation only)
  participant CO as Coordinator (starts/stops the page; LOG lines)
  participant R3 as R3 (new annotator)
  participant PG as Labelling page (server.py --annotator R3 --port 8792)
  participant F as R3 answer file (append-only)
  participant LOG as LOG
  Note over CO,LOG: P0 exists: protocol + guideline hashed before the first session
  PI->>CO: "R3 có mặt" (R3 is at the machine)
  CO->>LOG: one-server check: nothing on 8790-8793; ~/.bashrc clean; labels_PI2 sha + wc -l
  CO->>PG: start R3's server; ps shows exactly one server.py with --annotator R3, port 8792
  CO->>LOG: session start: exact command, time
  PI->>R3: the written guideline and the fixed messages (handed over, not paraphrased)
  R3->>PG: practice round first (answers before practice: counted, used, disclosed)
  loop each screen
    PG->>R3: image + class + hint; four answers
    R3->>F: one line per answer (a change = new line)
  end
  R3->>PI: "xong buổi" (session over) or break > 30 min
  PI->>CO: session over
  CO->>PG: stop the server
  CO->>LOG: session stop; labels_PI2 sha + wc -l unchanged; R3 file wc -l + sha
  PI->>LOG: attestation ≤ 24 h (alone; screen not watched; nothing said about named or unnamed classes, hidden checks, hypotheses or results; no tool)
  R3->>LOG: short written account ≤ 72 h (passed on unedited)
  Note over PI,F: The investigator reads no R3 answer until both F3 and F4 (commitment on trust, disclosed).
```

**Checks at G1 (CC-612):** T2 closed (code read); item 18 ruled; T12 recorded, not pinned; T8 open (no citation used until verified); T4 at F1; Q2 defaulted until answered.

## 5. Freeze and hash points

| Point | Object | Recorded |
|---|---|---|
| OPS-1202fh | PI2 base file at 16:09:55Z | 1,073 lines, sha 3ac46bda |
| P0 | `R3_PROTOCOL.md`, `R3_PROTOCOL_en.md` of the registration folder, the written guideline | sha256 on the LOG, after the registration commit and before R3's first session |
| each session | R3 and PI2 files; listening sockets; server process | `wc -l` + sha before and after; `ss` and `ps` output |
| G1, F0 | registration; R3 files | ruling; commit id; R3 `wc -l` + sha at both |
| C2 | code; coverage level | SHA256SUMS; C1 record |
| F1 | table P; live old files; `~/.bashrc` | sha256 on the LOG |
| F3, F4 | PI2 and R3 444 copies | `wc -l`, sha256 |
| A1, A2 | `C3_ITEM3.json`, `C3_RESULT.json` | sha256; licence lines; commit after the judge read |
