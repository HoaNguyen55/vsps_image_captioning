# Ledger line L-558 (ruling CC-558 W2; custody and fields by ruling CC-559), entered before any C-GATE list is built

L-558 | C-GATE pilot (Paper C; registration manuscript/prereg/2026-11-30_c_gate_pilot/PILOT_PREREG_C_GATE.md sha256 6ab39a2c721d349e55284b93230d69d6772625fcea058c21dd3ba8da6e956334, run repository commit 03a5dcdbfcdb74965a3c015fd7cab8deb5c8829a; ruling CC-558) | C-GATE: OpenViIC training images (OV-carve-G, ≤ 1,000 queries, plus their foreign images and 50 D1 images, all from `c_conf_carve_order.json` rows after p_R, rule of this registration §2.2) as development queries; disjoint from OV-carve and from the rows reserved by CC-483 item 5; no test set of any paper staged, decoded, scored, listed or read; results labelled DEVELOPMENT / C-GATE, NON-CONFIRMATORY.

## Fields (registration §2.2 step 2, §2.4, §8, §11 items 3 and 6)

| field | value | source |
|---|---|---|
| registration | `manuscript/prereg/2026-11-30_c_gate_pilot/PILOT_PREREG_C_GATE.md` sha256 `6ab39a2c721d349e55284b93230d69d6772625fcea058c21dd3ba8da6e956334` | commit 03a5dcd; equal to CC-558's expected text |
| order file | `manuscript/prereg/2026-11-18_c_conf/c_conf_carve_order.json` sha256 `8e11bad51c77adc54c05b91a86f7b6f5a1f2d0e9032f06faf80f05e438d42850`; 5,925 rows; rows counted 1-based | committed; re-hashed 2026-11-30 |
| C-CONF carve list, logged sha256 | `c5ba41fe7f6c080fb8861d6bee2dd6aa9626332bd51031211992b5dc3e11cefc` | decision log OPS-1119aa-cconf-block0 (2026-11-19T00:49:44Z) |
| carve list, path of record | `.session_backup/machines/CONF_H1/root/final/outputs/c_conf_b0/c_conf_carve.json` (sidecar `.sha256` equal) | the only copy found; re-hashed 2026-11-30, equal |
| carve list, path the code opens | `manuscript/prereg/2026-11-30_c_gate_pilot/c_conf_carve.json`: a byte-equal copy of the path of record, mode 444, with its line in that folder's `SHA256SUMS` (licensed by CC-559 ruling 1); the ext4 reference copy and the host copy are byte-equal to it | CC-559 ruling 1 |
| p_C | **2013**: the largest order-file position of a carve row. The list is sorted by cluster id (`scripts/c_conf/c_conf_arms.py`, block 0: `carve = sorted(carve)`), so its last list entry is not its last row in the order; that entry sits at position 1209 and is NOT p_C | CC-559 ruling 2 |
| rows 1 to p_C | 2,013 rows = the 2,000 carve rows + 13 rows removed by C-CONF's near-copy pass; no carve row lies after 2013 | carve list against order file |
| CC-483 item 5(i) start index | 2014 | p_C + 1 |
| p_R | **4228** = p_C + ⌈1.10 · p_C⌉ = 2013 + ⌈22143 / 10⌉ = 2013 + 2215 | integer arithmetic |
| reserved rows (CC-483 item 5) | 2014 to 4228 (2,215 rows); no pass of any kind by C-GATE | registration §2.2 step 2 |
| C-GATE rows | 4229 to 5925 (1,697 rows), walked backwards from 5925 | registration §2.2 step 3 |
| reserve check | STOP unless r_G · 2215 ≥ 2134, that is, unless at least **1,635** of the 1,697 C-GATE rows survive the walk (r_G ≥ 0.96343) | registration §2.2 step 2 |
| r_G | OWED: computed only by the walk over rows 4229 to 5925 at the re-read owner register | construction pass |
| owner register | `c_pvr_owners.json` (registered 0cf330d3…), re-read at the new date, and the sha256 of every owner list of exclusion (iii): OWED | registration §11 item 4 |
| memory lists | `lists.json` sha256 `5c479f03e8be544f4cd12b5d997b5dc92b6c622df061760cd02f6ba82f6b4371` (pin `LISTS_SHA256` in `scripts/c_stage1/decode_icl.py`); its path on the run host: OWED | decode_icl.py |
| near-copy tools | `scripts/w25/w25.py` `d6d127807929c0534e6140d77831b682e3a7202484fa074d56229e0d091316c0` (commit 8f99bc8); `scripts/match_openviic.py` `c0d9dd30e3222ab6542a7e1acfbb9bd3899e4b6db5c896b0adc4d805c1005a8b` (commit e564ed6; the KTVIC-OpenViIC image-copy matcher, NOT the object matcher); SSCD weights 9f26bd4c… as registered, sha256 on the host: OWED | git show at the commits |

## Instruments (registration §8, B24): the versions Paper C's registered rows used

| role | file | sha256 | commit that pins it | trace |
|---|---|---|---|---|
| Vietnamese object matcher (support gold of §2.3; CHAIR_i) | `rescap/chair.py` | `e47d249ac7290070f2387d3fa8b22dac77728265ad276f55aa6520f5cbc591a3` | a0accb574735ec771115a8904bea70046d4c3ecc (2026-10-14; last change) | imported as `rescap.chair` by `scripts/c_stage1/score.py` ("matcher v2"); equal at 68f3851 (Table S8 scorer `scripts/c_test/score_t.py`), 1ae7339 (Table S14, `scripts/c2_ablation`), 3d7a119 and eb4286a (Table S39) and HEAD |
| its lexicon | `rescap/vi/lexicon.py` | `fbc945f2247418275144ac75b893f7c51f8951b9ea42018680d433775dd79eb9` | 996c32f (2026-10-11; last change) | imported by chair.py; equal at the same commits |
| its canonical form | `rescap/svp/matching.py` | `a9253060131aacfca8eaab9a4b2c473c487db96a7c1222f0b8e31f9f61b24003` | 1f30d09 (last change) | imported by chair.py; equal at the same commits |
| matcher package tree | `rescap/` | git tree `2a2a2d9cf714637ea28366d6570b7c344a7afcf3` | at 3d7a119 and eb4286a | the only later change in `rescap/` is `rescap/pipeline/verify.py` (07fd1d5), which the matcher does not import |
| matcher setting | environment variable `RESCAP_RAW_TONE` unset (tone normalisation on) | n/a | n/a | `rescap/chair.py` l.74, l.168 |
| CIDEr-D kit | `scripts/kit_b/protocol_pilot.py` | `6aee428207a2d1a045cd72d054e26a2e2ac8d9c2e414cb0c161e3b95dffd92bf` | 7fa7b83fb36f4322bd303f742db73d5e7d4e182c | pinned in `scripts/c_stage1/score.py` KIT_B |
| kit, stripped column | `scripts/kit_b/punctuation_audit.py` | `a7e8024030f56cbff07124278cd631964b7b1197607426d7212fd665b6c2f9b1` | 7fa7b83 | pinned in score.py KIT_B |
| kit, PTB column | `scripts/kit_b/ptb_protocol.py` | `ea5fbe6e1528e339abfcb9ba00bdd0c4d4e4bde07ae6edd30fffaa72d60754d2` | 34323eb26fd9e2de6d225777f24d530ba1831739 | pinned in `scripts/c_stage2/stage2.py` PINS |
| kit loaders | `scripts/c_stage1/score.py` / `scripts/c_stage2/score2.py` | `258daa8499d6ff61606d67bec9c9dc1905a300d5658ef9710eb7e06ec2bd1832` / `0f99e36e96c86685c212f34cde318d155b5fe1400bcbbd4db18eddfc89d159e9` | 133bd16 / 53776ef | `kit()` and `kit2()` |
| segmenter | VnCoreNLP-1.2.jar | `9e2811cdbc2ddfc71d04be5dc36e185c88dcd1ad4d5d69e4ff2e1369dccf7793` | score.py `JAR_SHA256` | asserted at load by the scorers |
| scorer of the Table S39 look | `scripts/c_attr/c_attr_score.py` | `bb2077b9f5ee21837746d38bdd378c3e1ba06f7e482d31ea3c83c11b452c24d1` | eb4286a80a50556f228ebb8906278c8bc73fefd7 | LOG OPS-1112bb-c-score-ovb (job run at eb4286a) |
| batch-size-1 runner (Table S39 decodes, block 1b) | `scripts/c_attr/c_attr.py` | `50780f5912e8bad1f812d7733c8332d918bf639596cd4586efd943576a0fcd19` | 3d7a119b6cea41391e8445e6339393606cc4c097 | LOG CC-346 code read; OPS-1112j (block 1b calls at HEAD 3d7a119). The later block-3 version a3bd7b93 (60358b2) is NOT the registered-row version |
| runner job and imports at 3d7a119 | `c_attr_job.sh` / `c_stage1/decode_icl.py` / `c_stage1/build_memory.py` / `c_en/cen_decode.py` / `lb/decode_hf_vlm.py` | `a2613a79…` / `fa5a2511…` / `e771b92d…` / `777a5af0…` / `e2de1881…` | 3d7a119 | git show at 3d7a119 |
| `c_t1.py` | `scripts/c_t1/c_t1.py` (the registration's path `scripts/c_conf/c_t1.py` does not exist) | `022af90e143e91161ed594d67248aaddf80209430762b060185b14b59d501dfa` | 6a0ab0f612ec05fe8fe00101d407f1be8287c2e9 | Paper C's C-T1 dev-explore script; C-CONF REG2 §11.2 pins it as the source of `eligible`, `rand_draw`, `example_ids`, `boot_idx` and the LMCap code, which `scripts/c_conf/c_conf.py` carries as its own copies. It is neither C-CONF's list builder nor its runner |

Not read in any role: every file of the folder of record other than `c_conf_carve.json` (and its sidecar for the sha only), every other file under `.session_backup/machines/`, the rows 2014 to 4228 of the order file in any pass, and every set barred by the registration §2.1.

## Granting sentence for PORTFOLIO §2.3 (after the C-CONF closing ledger line)

**C-GATE development pool (ledger line L-558; registration 6ab39a2c, ruling CC-558; custody ruling CC-559):** rows 4229 to 5925 of `c_conf_carve_order.json` (8e11bad5), after p_C = 2013 (C-CONF carve list c5ba41fe) and p_R = 4228, are C-GATE's development queries, foreign images and D1 images (≤ 1,000 queries); rows 2014 to 4228 stay reserved by CC-483 item 5 and receive no pass of any kind; no test set of any paper is staged, decoded, scored, listed or read; results labelled DEVELOPMENT / C-GATE, NON-CONFIRMATORY. A second role for these OpenViIC training images beside Paper C's datastore role, which it does not change.
