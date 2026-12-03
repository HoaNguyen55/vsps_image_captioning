# UML: registration A-CCV (`2026-12-03_a_ccv`), Paper A placebo and controlled-truncation validation of the count control (2026-12-03, ruling CC-614)

Activity diagrams of the method (diagram 1) and of the process with its gates (diagram 2). Paths are relative to `/mnt/d/vsps_image_captioning` at HEAD b57ac18; pins are in `PREREG.md` Part I R.3 and Part II Sections 4.3–4.4. Nothing has run; no code exists.

Hosts:
- **LAP**: the laptop. Ids only: the pool rebuild and walk step (i), the image-sha check against the KTVIC-test and OV-test sha lists, record checks, commits. No caption is read here.
- **HA / HB**: development decode hosts (the investigator's PC first; rented RTX 3090/4090/5090 otherwise). HA also runs walk steps (ii)–(iii) and the one scoring pass. Never the laptop.
- **GATE**: judge ruling and gatekeeper commit.

## 1. Method (one model m; the pool over models is the mean in each bootstrap draw)

```mermaid
flowchart TD
  L["CCV list: 9,000 COCO development images (train2017), committed before any decode"] --> D1
  L --> D2
  D1["Seed 1: C1 = sampled caption (T 1.0, top-p 1.0, top-k 0, 512 tokens)"]
  D2["Seed 2: C2 = sampled caption, same settings, other seed"]
  D1 --> T["Truncations of C1: T1 (drop last sentence), W20, W40, W60, T2 (descriptive)"]
  D1 --> R["Reverse: T1(C2) vs C1; seed check: C1 vs C2 (descriptive)"]
  D2 --> R
  T --> M["E1 matcher on X and B = C2: ordered classes U, tp against CHAIR gold (COCO 2014 instances + reference captions)"]
  D2 --> M
  M --> P["Plant: X+ = T1(C1) with its first non-gold class set to tp = 1 (count unchanged)"]
  M --> S["score_k2_n9.pair_arrays / stats: raw, mcp (matched prefix), mcp_sent, mcp_rand, trf, Mratio, share lowered"]
  P --> S
  S --> B["Bootstrap B = 10,000, one index matrix for all models, arms and rows (seed 20261203)"]
  B --> F["Family F: P_m per model, P_pool, CT_20, CT_40, CT_60; Holm over F; TOST at 90% within ±1.0"]
  F --> V{"First-match list (Part II 6.2, R.6)"}
  V -- "no model entered / exception" --> NR(["NOT_RUN: sentence N"])
  V -- "a row survives Holm + |point| >= 1.0 (either sign), or a model with contrast misses the plant" --> NV(["NOT VALIDATED: F-row or F-plant"])
  V -- "4 models, >= 2 LM lines, all P_m and P_pool TOST pass, >= 2 depths with contrast all pass, all plants detected" --> VA(["VALIDATED: sentence V"])
  V -- "otherwise" --> IN(["INCONCLUSIVE: sentence I with its reason clauses and closing"])
```

## 2. Process and gates

```mermaid
flowchart TD
  G0["G0-REG: this registration committed (CC-614)"] --> G1
  G1["G1: scripts/a_ccv code + SHA256SUMS + self-test records T1-T18 (PC or rented host, synthetic only), one ruling"] --> W1
  Q["Q-614a: the investigator's 'no' to the restval ledger line stops here"] -.-> W1
  W1["LAP walk step (i), ids only: pool from cen_memory_allowed val2014 rows - val2017 - exclusion.json lists = 26,077 (1bacbc77);<br/>skip 2,020; drop the R.3.2 lists; candidate 19,255 (2e7ef6d5). Any hash or count off: STOP"] --> W2
  W2["HA steps (ii)-(iii): candidate order only (no list travels); drop no-instance and undecodable images; keep 9,000"] --> W3
  W3["LAP: kept image sha256 vs KTVIC-test and OV-test sha lists (registered 0); list + walk record committed after a one-judge read"] --> RUN
  RUN["HA, HB per model: G-snap, G-venv, G-load, G-par (8 images), speed step (64 images); summed projections <= 58 GPU-h before any decode (else judge); per-model cap 1.5 x projection; backstop 87 GPU-h = whole study NOT_RUN"] --> DEC
  DEC["Decode seed 1 and seed 2 (resume from partial files); G-done"] --> SC
  SC["HB captions to HA (sha-checked); ONE scoring pass score_ccv.py score on HA; result JSON + sidecar pulled to LAP"] --> J
  J["One judge reads the result (labels recomputed by hand from keys); text package for Paper A per Part II 6.3-6.4"] --> CL
  CL["Captions: PC disk or LAP ext4 home outside the repository (tar + sha256); rented hosts cleaned (PI-1115s); OPS ledger line for the CCV list (R.4)"]
```

## 3. What travels where

| Item | LAP | HA / HB | Repository |
|---|---|---|---|
| Exclusion lists (ids, sha lists) | read by id only | never | already committed |
| Candidate order (ids) | written | read by HA | no (its sha256 is registered) |
| CCV list (id, file name, image sha256) | yes | yes | committed before decode |
| Images, snapshots | never | yes, deleted at clean-up | never |
| Captions, per-image rows | storage copy only (R.11), never read | yes | never |
| Decode records, result JSON | yes | written | committed (no caption text) |
