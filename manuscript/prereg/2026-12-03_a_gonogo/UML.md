# UML: registration A-GONOGO (`2026-12-03_a_gonogo`), Paper A go/no-go test (2026-12-02T18:23Z)

Activity diagrams of the method (diagram 1) and of the process with its gates (diagram 2), then the data flow by host. Paths are relative to `/mnt/d/vsps_image_captioning` at HEAD bbf49ee; pins are in `PREREG.md` Section 10.5. Nothing has run. Cut from v3's UML: C2, LVIS (NET, MAP, FZ-L, S4), COCO-5000, S2 and FZ-Q, S5, S6, S7 (PREREG Section 14).

Hosts:
- **LAP**: the laptop, scoring side. References and Open Images statuses are read only here, in one invocation under one licence that is a named exception to PI-1111j citing PI-1202m, after CON.
- **PC**: the investigator's PC, or a rented host: synthetic self-tests and mutants only.
- **GATE**: judge ruling and gatekeeper commit.

## 1. Method (data flow inside the one invocation)

```mermaid
flowchart TD
  subgraph IN ["Inputs (pins: PREREG 10.5)"]
    I1["Caption sets, untracked, pinned in bracket.py PINS: first backbone x6, second backbone x6 (two are TRUNC-Q sources, read whole)"]
    I2["Registered scorers: v3 evaluator (untracked, 24356632) via bracket.s75_context; score_g2b via bracket.g2b_context;<br/>both registration JSONs; executed closure recorded by self-test T9"]
    I3["References: xm3600 test_data.json (untracked, pinned); OIV7 statuses oiv7_labels.json; oidv7 class descriptions; vi_oiv7_map.json"]
    I4["Anchor keys: bracket_result.json (A1, A2, A4); xm3600_full_verdict.json (A3, 0b2b3aa5 only); g2b_score.json (A5); a1_system_robustness.json (A7)"]
  end

  CEN["S0 G-CENSUS: re-hash untracked pins and the six sidecars, check tracked blobs (bytes hashed, nothing parsed);<br/>mismatch stops that backbone"]
  I1 --> CEN
  I2 --> CEN
  CEN --> S1
  S1["S1 (phase P1, label-free): M_is from the matcher on captions; x_s, h_s, w_s, s* with its tie rule<br/>out: RANKS.json written once, sha printed, BEFORE any reference or status file is opened (an ordering, not a blind)"]
  S1 --> S3a
  I3 --> S3a
  I4 --> S3a
  S3a{"S3a (phase P3) anchors A1-A5, A7 per backbone through its registered path<br/>(A3 vs 0b2b3aa5 only, no anchor switch); M_s equals the context M"}
  S3a -- "fail on a backbone" --> NR(["A_b = NR: no cells there (T-NR)"])
  S3a -- "pass" --> S3b
  S3b["S3b: 24 cells per backbone (v x p x r x omega), n+ and common support; coincidence checks;<br/>Shapley over V, Pg, Ph, Rg, Omega (Pg before Ph; 60 orders); Ph split and u_V; w_s and phi_j(s);<br/>leave-one-out refits of every cell; leave-s*-out attribution; D-C1-0<br/>out: C1_CELLS.json, C1_ATTRIB.json, C1_ANCHORS.json"]
  S3b --> RD70
  RD70["Reading (PREREG 7.0-7.1, unchanged): carries / acts against with SESOI, leverage (d), Holm over 4 groups, Monte Carlo flag;<br/>branch texts T-C1-*"]
  S3b --> RD72
  RD72["Leverage and jackknife (PREREG 7.2): J1 ordering in every leave-one-out fit; J2 label step without s* above 0, >= 1.0, MC flag;<br/>L_b = PASS / FAIL"]
  RD70 --> A
  A["A_b, first match: NR, LEV0, SPLIT, GOLD, AGAINST, RULE, UNSPLIT, OTHER, NONE<br/>(gold content = Pg, Rg; rule = Ph)"]
  A --> ST
  RD72 --> ST
  NR --> ST
  ST["State per backbone: STANDS / FALLS / OPEN / NR"]
  ST --> V{"Paper verdict over the two backbones (16 pairs)"}
  V -- "STANDS, STANDS" --> GO(["GO: Paper A continues as planned"])
  V -- "one STANDS" --> C1(["CONDITIONAL-ONE: five sentences change; claim on one backbone"])
  V -- "OPEN without FALLS" --> C2(["CONDITIONAL-OPEN: ordering only; no gold reading"])
  V -- "no STANDS, a FALLS" --> NG(["NO-GO: short negative-result report"])
  V -- "NR, NR or NOT_RUN" --> NV(["NO VERDICT: Paper A waits; licence or amendment"])
  GO --> OUT
  C1 --> OUT
  C2 --> OUT
  NG --> OUT
  NV --> OUT
  OUT["GONOGO_RESULT.json: states, reasons, verdict, every sentence filled by rule; README_DEPOSIT.md"]
```

Every output holds counts, rates, slopes, shares, intervals and sha256 values; no caption, reference or label text and no per-image label.

## 2. Process (gates)

```mermaid
flowchart TD
  P0(["v3 frozen (panel rounds 1-3); OPS-1202fw: one closing pass, no new round"]) --> PK
  PK["This package: AU3-01 and M3-01 fixed; cut to the go/no-go scope; GO / CONDITIONAL / NO-GO rule and its sentences; ledger re-run"] --> PR
  PR["Before G0-REG: LOG lines owed (G-5); title (O-T); A7 key names (G-3). The A3 provenance read (G-6) moves to G1 (CC-608 J04)"] --> G0
  G0{"G0-REG: commit manuscript/prereg/2026-12-03_a_gonogo/ (PREREG, UML, SELFTEST_PLAN, OPEN_ITEMS, FIXES, SHA256SUMS)<br/>IRREVERSIBLE-tier ruling >= 85; rules O8, O8', G-2, G-4; no code exists before it"}
  G0 -- "NEXT_ROUND" --> PK
  G0 -- "GO" --> CD
  CD["Code: scripts/a_gonogo/gonogo.py, test_gonogo.py, SHA256SUMS; wraps pinned functions unchanged; audit hook with phases P1/P3"] --> ST
  ST["PC or rented host: synthetic self-tests T1-T13 and mutants; T9 executed closure and opened-files record"] --> G1
  G1{"G1: code + self-test records + closure list + opened-files record + sidecar shas + A3 provenance read (CC-608 J04) committed;<br/>held-out count repeated; any opened path off the lists = STOP (amendment)"}
  G1 -- "fail" --> CD
  G1 -- "GO" --> CON
  CON{"CON: annotators and CORRECTIONS (G-1: both frozen by default; PI2 only if he says so);<br/>TRUNC-Q record (G-2 kept by CC-608); named exception citing PI-1202m; no rating server (ports 8790-8793, pgrep)"}
  CON -- "no (default)" --> W(["Nothing on real data runs"])
  CON -- "yes" --> RUN
  RUN["LAP, one invocation under LIC-gonogo-run: S0, S1, S3a, S3b, readings, verdict; caps; NOT_RUN on any cap, error or refusal (no resume)"] --> RR
  RR{"Result read (judge): each output against PREREG 7.0-7.8; tiers; no Table 1 entry"}
  RR --> LOGV(["Verdict line to the LOG and to the investigator the same day"])
  LOGV --> WR(["Writer: GO / CONDITIONAL sentences by PREREG 7.6 priority; NO-GO report skeleton by 7.8"])
```

## 3. Data flow by host

| Item | LAP | PC or rented host | Rule |
|---|---|---|---|
| Synthetic worlds, code, self-test records | yes | yes | the only thing the PC or a rented host receives |
| Caption sets | yes (one invocation) | **never** | PI-1127a |
| References, OIV7 statuses, class descriptions | yes (phase P3 only) | **never** | label custody; PI-1202m item 19 |
| Anchor key files | yes (anchor function, named keys only) | never | result files read only by the code |
| Hash-only paths of the pin checks (59) | hashed only, from the `check_pins` frames | never | AU2-02, AU3-01 |
| Completion, re-labelling and second-annotator labels; keys, assignments, practice files | **never** | never | not inputs of this registration |
| Outputs (counts, slopes, shares, verdict) | write-once with sha | never | no text, no per-image label |
