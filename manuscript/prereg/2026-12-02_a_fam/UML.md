# UML: registration A-FAM (`2026-12-02_a_fam`), Paper A, second language-model family (2026-12-02T09:25Z)

Activity diagram of the method and the process, revised after expert panel rounds 3 and 4 (round 4: `FIXES.tsv`). Each step names its host, its inputs (repo paths at `/mnt/d/vsps_image_captioning`, HEAD 2fa8bf6) and its outputs. Nothing in this diagram has run.

Changes for the registration text (panel round 4):
- **A4-3:** the `STOP` decision reads registered stop records: `gate` writes `STOP_RECORD.json` (KS1, KS1b, KS1c, KS2), `ks3-record` writes `KS3_RECORD.json` from `segments`, and "cv295 LADDER complete" is a sha-only check (stop boxes, L3).
- **A4-4:** the H3 headings-only read is licensed and comes after the TRUNC-Q read (Q3 node).
- **A4-6:** diagram 2 has one order (self-test before the licence), lists the design judge's four inputs, and takes the bytes by `git cat-file blob` with the blob id computed in Python.
- **A4-1:** LOG OPS-1202db and OPS-1202dc are cited by id; A5 is the committed registration text, and the JSON is written from it at G1 (G1 item 18).

Changes from v3:
- **R3-1:** the snapshot steps (A-E3 snapshot check, fetch, `SHA256SUMS`, `disclosed_defaults`, S4b) leave the G1 lane and form the pre-decode lane D, after G1 and after the investigator's Q1 answer; they end in the committed record `g1s_snapshot.json`. G1 needs no token and no snapshot. The TRUNC-Q lane follows the coordinator's rule (LOG OPS-1202dc): after G1, own licence after the label CORRECTIONS file is closed, no wait for Q1 or Q5.
- **R3-3:** A8 carries 17 checklist lines, among them the LOG line of the H3 read, the TRUNC diff against v2 and the never-list superset check; the G1 and TRUNC-Q judges get the PREREG Section 15a provenance table and do not open the H3 report.
- **R3-11:** the token goes to no run host (v3 Route 2 deleted).
- **R3-12:** one list `custody.never_on_run_host` feeds the push helper, the PC count and S6.
- **R3-13, R3-14:** planned slice stops are segments, not KS3 stops; what is scored after each stop is fixed (PREREG Section 10).
- **R3-2:** the scorer writes the Table 1 rows and the count increment (`table1`) into each result file.
- **R3-15:** AN2-PRINT (diagram 2) is specified in `AN2PRINT_BLOCK.md`.

Hosts:
- **LAP**: the laptop, the scoring side. References, label golds and sealed labels stay here. The model is obtained here, so the token never leaves it (the only route; PREREG Section 13.4).
- **RUN**: the run host, either the investigator's PC (one RTX 3090, Ubuntu 22.04) or a rented host (RTX 3090/4090/5090, Ubuntu 24.04). It receives only the named allowlist (PREREG Section 13.3); nothing of `custody.never_on_run_host` ever reaches it.
- **GATE**: judge ruling plus gatekeeper commit, on the laptop.

## 1. The registration and its run

```mermaid
flowchart TD
  A0(["Start: PI-1202e accepted, PI-1202f item 3"]) --> A1

  subgraph LAP_PREP [LAP: before G1; no token, no snapshot; no Aya caption of cv295 or uv231 exists; xm600 greedy pair exists from A-E3]
    A1["Manifests: reuse the committed TSVs<br/>cv295.tsv 16d1ddd4, uitviic_test.tsv dbadc287, xm600.tsv d414e04e<br/>checks: rows, ids vs pinned id lists (uv231: uitviic231_ids.txt 96e6ffe9), image sha256, no caption text"]
    A1b["Names-only check over every registry and registration file: any Aya output of cv295 or uv231? (G1 item 1)<br/>names-only check for earlier sentence-cut slopes of the TRUNC-Q sources (G1 item 8)"]
    A2["Held-out overlap check (PREREG 13.6): counts only, key per list; a count other than the registered counts = STOP to team-lead"]
    A3b["Re-read Aya report arXiv 2505.08751 sections 2.1-2.4 (network read-only)<br/>quotes of PREREG 11 hold -> sentence L as written; else L rewritten before G1"]
    A4["Measured cap: Aya gpu_s and hit_max counts from the A-E3 part-7a OPS line (counts only)"]
    A4b["TRUNC-Q sources sha-checked: g2b_q3 detailed-T0 backups vs g2b_score outputs_sha256 + sidecars;<br/>xm600 Qwen2.5-VL-7B zero-shot detailed vs 47db3b9d (G1 item 9)"]
    A5["Registration text committed (manuscript/prereg/2026-12-02_a_fam/); at G1 the registration JSON written from it, G1 item 18 (G2-B schema + LB dataset shape; model.registry_block from a_t3_registry a4356496;<br/>model.checksum_manifest = {sha256: null, from_record: g1s_snapshot.json, rule}; SHA256SUMS byte form fixed;<br/>truncq.sources; audit_hook.refuse_paths; custody.never_on_run_host; paper_map = M status in Paper A)"]
    A6["Write code: decode_family.py (eos_found, segments, snapshot-record, bind_snapshot_record),<br/>score_family.py (gate, score, truncq, headline_branch, table1_rows)"]
    A7["Laptop selftests S1-S3, S4a, S5-S15 (SELFTEST_PLAN.md), incl. allowlist-only tree S10,<br/>branch + Table 1 mutants S7(k), no-record TRUNC-Q S13, synthetic snapshot binding S14"]
    A8["G1 checklist (PREREG Section 17): 18 lines, each with its record<br/>(incl. H3-read LOG record OPS-1202db, OPS-1202dc, TRUNC diff vs v2, never-list superset, JSON vs text)"]
    A1 --> A1b --> A2 --> A3b --> A4 --> A4b --> A5 --> A6 --> A7 --> A8
  end

  A8 --> G1{"GATE G1: registration + code + SHA256SUMS of the code committed<br/>before any Aya caption of cv295 or uv231 exists<br/>judge given PREREG 15a; H3 report not opened"}
  G1 -- NEXT_ROUND --> A5
  G1 -- GO --> C0
  G1 -- GO --> Q0

  subgraph LAP_TRUNCQ [LAP: TRUNC-Q, zero GPU, no run host, no token, no snapshot record, separate output]
    Q0{"Investigator's label CORRECTIONS file closed<br/>AND licence LIC-id-truncq in the LOG + judge GO<br/>(no wait for Q1 or Q5: LOG OPS-1202dc)"}
    Q1["score_family.py truncq, one pass, audit hook first; no provenance_problems, no load_runs<br/>in: 4 Qwen detailed sources (sha-checked), refs, label golds<br/>out: data/results/a_family/AF_TRUNCQ.json + .sha256 (three verdicts per family and set; table1 rows R-AF13, R-AF14 + increment)"]
    Q2["Judge read (given PREREG 15a; H3 report not opened); sentence TQ, S-TQL;<br/>Table 1 rows and the count enter the paper now"]
    Q0 -- "not yet (default)" --> QW(["TRUNC-Q waits"])
    Q3["H3 headings-only read (A4-4): licence LIC-id-h3-headings names the reader (not the writer, not a judge);<br/>script prints the masked headings of sections 0-1 only; LOG line; not confirmed -> S-TQL clause dropped"]
    Q0 -- "licensed" --> Q1 --> Q2 --> Q3
  end

  C0{"Investigator's words (OPEN_ITEMS Q1): snapshot check / fetch allowed?"}
  C0 -- "no answer (default)" --> W(["Nothing runs; registration waits (sentence N if never run)"])
  C0 -- "yes" --> D1

  subgraph LAP_PREDECODE ["LAP: before the first decode, PREREG 17a"]
    D1["A-E3 snapshot checked by sha only against the 13 pins; else fetch on LAP, token on stdin of one command"]
    D2["decode_family.py snapshot-record: SHA256SUMS in the fixed byte form; g1s_snapshot.json + sidecar<br/>(13 entries, SHA256SUMS text + sha, disclosed_defaults, S4b result)"]
    D3{"GATE: record committed; decode licence line quotes its sha256 and commit"}
    D1 --> D2 --> D3
  end

  D3 --> C1x{"Custody (investigator's words only, OPEN_ITEMS Q5)<br/>and his label CORRECTIONS file closed"}
  C1x -- "no answer (default)" --> W
  C1x -- "PC: custody lapse confirmed in his words AND CORRECTIONS closed" --> P0
  C1x -- "rented host chosen AND CORRECTIONS closed" --> P0

  subgraph RUN_HOST ["RUN: allowlist only, rows 1-22; nothing of custody.never_on_run_host; no .git, no token"]
    P0["PC: count check of custody.never_on_run_host in any existing tree (PREREG 13.2)<br/>rented: fresh host"]
    P1["Host bundle: install_system.sh --verify base gpu (committed SYSTEM_PACKAGES.txt 2c938374)<br/>venv-lb: four packages equal; freeze sha recorded (685ffe2a expected)"]
    P2["Push by named allowlist + PUSH_SHA256SUMS; sha256sum -c on host<br/>snapshot: sha256sum -c SHA256SUMS; decode_family.py check-snapshot (record binding, PREREG 4)"]
    P3["Host selftest (SELFTEST P4): tiny model; parity with make_generate; resume + segments; hit_max; eos_found"]
    P4["First slice: first 10 cv295 images of short-T0 and detailed-T0 (partial files; planned stop = segment, not KS3)<br/>HF_HUB_OFFLINE=1, HF_TOKEN unset"]
    P0 --> P1 --> P2 --> P3 --> P4
  end

  P4 --> K1

  subgraph LAP_GATES [LAP: operational gates, counts only, score_g2b.is_clean, no matcher, no caption shown]
    K1{"KS1: at least 8 of 10 clean in both T0 runs?<br/>KS2: projection within cap?"}
    K2{"C1 after the T0 block: KS1b share clean in both T0 runs >= 0.65 on every set?<br/>detailed-T0 hit_max share >= 0.5 -> detailed320 decided; C1_DECISION.json + sha"}
    K3{"KS1c: at least 7 of 10 clean in both cv295 T08 slices?"}
  end

  K1 -- "fail" --> S1(["STOP: gate writes STOP_RECORD.json + sha; report; nothing scored; first-slice captions archived unread, sha-listed (B4/B5)<br/>amendment = restart from image 1"])
  K1 -- "pass" --> P5

  subgraph RUN_DECODE [RUN: decoding; laptop pulls partials + outputs every 30 min, sha-checked]
    P5["T0 block: 6 runs (cv295, uv231, xm600 x short, detailed); batch 1"]
    P5c["Sampled slice: first 10 images of cv295 short-T08 and detailed-T08 (partial files; seed once, RNG state saved; planned stop)"]
    P6["T05 then T08: 12 runs; seed 42 once per sampled run; the two cv295 T08 runs resume from image 11;<br/>KS3 resume once (unplanned stops only); segments record machine and GPU"]
    P7["RUNG: two-T0 (cv295, xm600); detailed320-T0 where C1 decided"]
  end
  P5 --> K2
  K2 -- "KS1b fires" --> S2(["STOP before T05/T08: STOP_RECORD.json + sha; nothing scored; T0 outputs archived (sha256, counts only) (B4)"])
  K2 -- "pass" --> P5c --> K3
  K3 -- "fires" --> S3(["STOP before T05: STOP_RECORD.json + sha; nothing scored; T0 + slice archived (B4)"])
  K3 -- "pass" --> P6 --> P7

  P7 --> L1

  subgraph LAP_SCORE [LAP: scoring side; references and label golds read only here]
    L1["Pull outputs; sha-check against sidecars; one backup copy on ext4<br/>token-pattern scan hf_[A-Za-z0-9]{30,} = 0 (rented: before deletion)"]
    L2{"GATE G2: licence to score (investigator's words quoted in the LOG line)"}
    L3["score_family.py score, one pass; audit hook installed first (component match); PREREG rebound;<br/>stop inputs first: STOP_RECORD.json, KS3_RECORD.json (ks3-record from segments), sha-only cv295 LADDER check; STOP = nothing opened (A4-3)<br/>bind_snapshot_record (record sha from the licence); not_decoded_by_C1 runs removed before load_runs<br/>in: outputs, C1_DECISION.json, g1s_snapshot.json, refs, OIV7 label gold, COCO instance gold, Q25 + Q3 comparators (sha-pinned)<br/>TRUNC in memory; clean minimum nulls parts; headline_branch STOP / MIXED / B0 / OPEN; table1 rows R-AF1..R-AF12 + increment<br/>out: data/results/a_family/AF_SCORE.json + .sha256"]
    L4["Read of the result (judge panel); paper rows by the fixed sentences of PREREG Section 12 for the branch in AF_SCORE.headline;<br/>Table 1 rows + count; xm600 rows: outcome-informed (sentence X); cv295: unseen outputs; MA appended to the writer's M"]
    L1 --> L2 --> L3 --> L4
  end
  L4 --> E(["End: commit through the gatekeeper; rented host cleaned and deleted per host rules"])
```

A second KS3 stop of a run ends the block, as `KS3_RECORD.json` records it (from `segments`; A4-3): before the cv295 LADDER is complete (a sha-only check) it is a `STOP` like S2 (nothing scored); after it, L1–L4 run and the missing predictions are NOT_EVALUABLE (PREREG Section 10, R3-14).

## 2. AN2-PRINT (separate block, not part of this registration's run; `AN2PRINT_BLOCK.md`)

```mermaid
flowchart TD
  N0(["AN2-PRINT design (AN2PRINT_BLOCK.md), reviewed by panel rounds 3 and 4 (ready; M4-3 and A4-6 applied)"]) --> N1{"One-judge ruling on the design. Inputs: AN2PRINT_BLOCK.md; the A-N2 registration JSON;<br/>scripts/lb/score_a_n2.py; Paper A b04c771 (Section 6.3 A-N2 paragraph, Table S4.0 A13 and A14, Table S7.5d).<br/>Not given: the round-2 reviews, the result file"}
  N1 -- "no GO (default)" --> NW(["Waits; nothing read"])
  N1 -- "GO" --> N2["LAP: self-test on synthetic JSON in a synthetic git repository (round trip; blob, sha, key, K3 part-index and mapping mutants; two subprocesses only); record + sha"]
  N2 --> NL{"Licence LIC-id-an2-print in the LOG, quoting the self-test record (LOG OPS-1202dc: nothing read before it)"}
  NL -- "no licence (default)" --> NW
  NL -- "licensed" --> N3["LAP: print_lbap2.py: bytes = git cat-file blob 80405b1:data/results/a_n2/a_n2_run.json;<br/>git rev-parse blob id 65d34fb7 = blob id computed in Python over the bytes; sha256 prefix 1f6ce422; then only the LBA-P2 leaves<br/>out: data/results/an2_print/AN2_LBAP2_TABLE.tsv + .json + .sha256"]
  N3 --> N4{"Consistency with the paper's printed statements<br/>(hold = per-model compound PASS; K3 = part index 2; registered mapping)"}
  N4 -- "mismatch" --> NS(["STOP to team-lead: the paper text would be wrong"])
  N4 -- "equal" --> N5["Judge read of the table (equality with the committed values; language-model column vs its sources)"]
  N5 --> N6(["Writer: table next to Table S7.5d; sentence M in Section 6.3 as computed; never abstract or conclusions"])
```

## Data flow by host (what may cross)

| Item | LAP | RUN | Rule |
|---|---|---|---|
| Image files (Open Images, COCO) named in the TSVs | yes | yes | images are not references or labels |
| The three committed TSV manifests (id, file, image sha256) | yes | yes | committed inputs, no caption text |
| `uitviic231_ids.txt` (id list, S5 check) | yes | never needed | reference-free id list |
| Prompt texts (`scripts/evaluate.py` `PROMPTS`: short, two, detailed) | yes | yes | sha-checked by the decoder |
| Registration JSON | yes | yes | names gold paths, holds no gold values |
| Code (14 named files) and the committed host bundle | yes | yes | named allowlist; no git tree, no `.git` |
| Model snapshot (13 files + SHA256SUMS) | yes (obtained here after G1 and Q1) | yes | sha-checked on both sides; bound to the record |
| `g1s_snapshot.json` + sidecar (pre-decode record) | written here after G1 | yes (allowlist row 22) | hashes and settings only; sha quoted in the decode licence |
| HF token | stdin of one command on LAP only | **never** (no route) | never in argv, env, file or log |
| Everything in `custody.never_on_run_host` (PREREG 13.3) | see rows below | **never** | one list, read by the push helper, the PC count and S6 |
| `data/datasets/*/test_data.json` (references) | yes | **never** | binding |
| `data/xm3600/oiv7_labels.json`, `vi_oiv7_map.json`, `data/coco_probe/instance_gold.json`, `data/uitviic/instance_gold.json`, `data/results/a_dchecks/freeze/instance_gold_full5000.json`, any file name or path component matching `*gold*` (CC-602r J01) | yes | **never** | binding (tracked in git, so no git tree goes to the host) |
| A-E3 topup1 `assignment.json`, `practice.json`, `overlap_images_topup1.txt` | not opened | **never** | label-session files |
| `xm600_gold_completion` assignment, overlap, overlap_r2 assignment, practice; `PLANT_KEY.json`; A-CERT label and key files | refused by the audit hook | **never** | label-session and key files |
| Human completion labels (`vsps_labels`) | sealed; refused by the audit hook | **never** | no new gold labels; A-CERT not reopened |
| A-E3 Aya captions of xm600 (`ae3_*`) | not read by this study (an equality count is an option in Q11 only) | **never** | development outputs of another registration |
| TRUNC-Q sources (Qwen3-VL-8B detailed-T0 backups; Qwen2.5-VL-7B xm600 zero-shot detailed) | after G1, CORRECTIONS closed and its licence | **never** | outputs of earlier registrations, sha-checked |
| `C1_DECISION.json` | written here (counts only) | never needed | scorer input |
| `a_n2_run.json` (AN2-PRINT only) | after that block's licence, by `git cat-file blob` | **never** | committed result, read once by the block |
| Aya captions of this study | after pull (scripts only until G2) | written here | outputs only |
