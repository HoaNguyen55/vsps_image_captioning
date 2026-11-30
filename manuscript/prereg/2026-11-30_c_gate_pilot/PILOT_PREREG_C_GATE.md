# C-GATE pilot: is borrowing from in-context captions gated by the image? (DRAFT registration, round 2)

**Status: registration, round 2, with ruling CC-558's blocks B01-B24 applied (CONDITIONAL GO); to be committed before any list is built.**
- It revises round 1 (`~/vsps_out/depth_1130/c_pilot/PILOT_PREREG_C_GATE.md`, ca22004e) after ruling CC-554 (NO, round 1). `CHANGES_v2.md` maps every item W1–W12 of that ruling to the lines here.
- No code beyond the simulation in `sim/` exists. No list, swap, probe score or decode exists. Nothing has been run on any model.
- It derives from `~/vsps_out/depth_1130/c/DEPTH_BRIEF.md`, Section 2. Every number cited from Paper C is printed in the paper, with its table. "Paper C" means `~/vsps_out/w1130/c_clarity/`.
- **Label for every row this study produces:** "DEVELOPMENT / C-GATE, NON-CONFIRMATORY; OpenViIC training images used as queries, own cluster removed".
- No test set of any paper is used in any role, and no list of a test set is read (§2.1).
- **Machine:** one rented 24 GB card (RTX 3090, 4090 or 5090), development only. Caps are per block (§7).

**Map to the group's pilot form** (headings as in `~/vsps_out/judge_cc547/expected/PILOT_PREREG.md`):

| pilot-form heading | here |
|---|---|
| question | §1.1 |
| foundations, derivation and rival predictions | §1.2–1.7 |
| data, no test role | §2 |
| model, arms, readout | §3 |
| exact quantities | §4 |
| decision rule | §5 |
| predictions and the contradicting result | §1.4, §5.3 |
| gates | §6 |
| work order, GPU hours and caps | §7 |
| code and self-tests | §8 |
| what each outcome licenses | §9 |
| owed before the run | §11 |
| what the pilot does not decide | §12 |

---

## 1. Foundations

### 1.1 The question

Paper C's development rows establish **pairing-specific lexical borrowing**: the gain of retrieved over random examples needs the list retrieved for this image, and it travels through borrowed wording. The rows behind this claim:
- τ_pair is +7.30, +5.57 and +6.78 for Qwen2.5-VL-7B, InternVL3-8B (τ = −∞) and Aya-Vision-8B, while τ_marg is +0.96, −0.35 and −0.53 (Table S39).
- The OV-carve rehearsal repeats the pattern: τ_pair +8.41, +5.29 and +7.05 (Table S43).
- The copy bound L_cp is REVERSED on 5 of the 6 OV-dev-B rows (Table S40).
- Masking word 3-grams shared with the shown captions turns `ret` − `rand` negative on the Flickr30K carve: −3.58, −10.37 and −14.33 (Table S19).

These rows do not show **how** the model decides which shown words to take. Two accounts fit them equally well:
- the model takes a shown object only when the image supports it (gating);
- the model takes shown objects at a rate that ignores the image (mixture).

C-GATE asks which of the two holds. It changes only whether the shown objects are present in the image, while the wording, length and style of the shown captions stay fixed. It reads the answer from the model's **probabilities** of the object names at one fixed position (§3.4), because a greedy caption cannot separate the two accounts (ruling CC-554, item 1; §1.6).

### 1.2 Notation

| symbol | meaning |
|---|---|
| i | query image; i* its foreign image (§3.3 step 6); a star marks a quantity read on i* |
| φ(u) | the surface form of u in the swapped captions: for o its most frequent form in the K_b captions, for o′ its first lexicon form |
| σ(u) | the scored string of §3.4: " " + φ(u) in lower case |
| u | a content unit; here an object class of the Vietnamese matcher (Paper C, "Instrument definitions") |
| C | the example list shown with i (K captions, text only); K = 8 for Qwen2.5-VL, 4 for InternVL3 and Aya-Vision |
| n_C(u) | the number of the K shown captions that mention u |
| p0_b(u \| i) | backbone b's probability of u at the probe slot (§3.4) for image i, before the context acts |
| r_a(u) | the measured probability of u at the probe slot in arm a (§3.4) |
| sup_i | the classes that i's released references mention (union over its references) |
| uns_i | the classes of the matcher's class list that i's references do not mention |
| S_i,b | the classes of sup_i that the matcher finds in the K_b shown captions of i (§3.3) |
| h, h̄ | the half (A or B) that holds a class, and the other half |

### 1.3 The hypothesis H-gate, as an equation

H-gate is image-gated borrowing: a product of experts, in which the context multiplies and does not add.

  r_C(u | i) = p0_b(u | i) · exp(β_b n_C(u) / K) / Z_C(i),  with Z_C(i) = Σ_v p0_b(v | i) exp(β_b n_C(v) / K).   (1)

A class the image does not support has p0 ≈ 0, so its probability stays near zero however often the context repeats it. **The image gates the copy.**

### 1.4 The rival accounts, and what each predicts for the registered readout

The swap of §3.3 moves all n_j mentions of a supported class o_j in its half h_j to its substitute o′_j ∈ uns_i, in the same slots. The other half h̄_j is unchanged in that arm. Five quantities are read from the probe probabilities (exact definitions in §4):

- **G** = ΣU° / ΣU⁺, the gate ratio: the rise in probability of o′ when it is put in, over the rise of o when it is in.
- **D**: how much more U⁺ − U° is on the query image than on a foreign image i*, for the same text. i* supports neither o nor o′.
- **Γ** = G* − G: the gate ratio on i* minus the gate ratio on i, for the same text. Unlike D, Γ does not depend on how strongly the context is weighted on each image.
- **R** = the uptake of o when the *other* half is swapped, over its uptake in `ret`: the retention of kept content.
- **ψ** = the ratio of the log-scale boosts of o′ and o, each corrected by the kept classes.

**Derivation for each account.** Write e_j = exp(β n_j / K).

**H-gate**, equation (1). In `ret`, r(o) = p0(o) e_j / Z_r and r(o′) = p0(o′) / Z_r. In the swap arm h_j, r(o) = p0(o) / Z_h and r(o′) = p0(o′) e_j / Z_h. A kept class k has r_h(k) / r_ret(k) = Z_r / Z_h. Hence:
- The kept-class correction κ_j = log(Z_r / Z_h) gives L⁺_j = L°_j = β n_j / K **exactly**, so **ψ = 1**.
- U°_j = r_ret(o′_j) (exp(L⁺_j + κ_j) − 1) **exactly**. The leak is therefore predicted from measured quantities with no free parameter: **G = G_pred** (§4.3).
- With Z_r ≈ Z_h, G ≈ Σ_j p0(o′_j)(e_j − 1) / Σ_j p0(o_j)(e_j − 1). This is a weighted mean of p0(o′)/p0(o), so **G ≪ 1**.
- On i*, both o and o′ are unsupported, so U⁺* ≈ U°* ≈ 0, which gives **D > 0**.
- On i*, G* ≈ a weighted mean of p0*(o′)/p0*(o), with both classes unsupported, so G* is near 1 and **Γ > 0**.
- Swapping supported mass to unsupported substitutes lowers Z, so **R ≥ about 1**.

**H-mix**, an additive mixture: r_a(u) = (1 − λ) p0(u) + λ n_a(u)/N, with N the total of class mentions in the list. N is unchanged, because each mention is replaced one for one.
- U⁺_j = λ n_j / N = U°_j for every instance, so **G = 1 exactly**, for any λ, p0 or consensus.
- The added mass does not depend on the image, so **D = 0 exactly** and **Γ = 0 exactly**.
- Kept classes are unchanged, so **R = 1 exactly** and κ = 0.
- L° = log(1 + λ n/(N(1 − λ) p0(o′))) is larger than L⁺, because p0(o′) < p0(o), so **ψ > 1**.

**H-text**, a mixture that weights each shown class by its coherence with the caption's other words, with no image (q_a(u) ∝ n_a(u) κ(u, C_a)). This is the text-only gate of ruling CC-554, item 2(b).
- The added mass does not depend on the image, so **D = 0 exactly**.
- G ≈ κ(o′)/κ(o), which **can be < 0.33**. The same text gives the same ratio on i*, so **G* = G and Γ = 0 exactly**.
- **A composite form** has the same text preference but a lower weight on an unrelated image (λ on i, ρ_f λ on i*). It gives D = (1 − ρ_f) λ (q(o) − q(o′)) > 0, so D alone would let it through. Γ stays 0 exactly, because the weight cancels in each ratio. This is why the TEXT rule needs both D > 0 and Γ > 0.
- **R ≥ about 1**, because the swapped-in, less coherent substitutes take less mass than the native classes did.

**H-list**, a mixture whose weight falls when the list as a whole fits the image less: λ in `ret`, ρλ in the swap arms and on any foreign image, with ρ < 1.
- **G ≈ ρ and R ≈ ρ**: kept content loses as much as the swapped content.
- **D > 0** and **Γ > 0** (on i* the list fits neither arm, so G* is near 1).

**Hybrid**, H-gate plus an additive path that carries a share s of the uptake: **G = (1 − s) G_g + s exactly**, where G_g is the gate part's ratio (≈ G_pred).

**H-style** (the context sets only style) and **H-att** (the context dilutes attention on the image; all arms have the same K and nearly the same length) both give U⁺ ≈ 0, so the floor fails.

| account | G | D | Γ | R | ψ | registered reading (§5.1) |
|---|---|---|---|---|---|---|
| **H-gate**, eq. (1) | = G_pred ≪ 1 | > 0 | > 0 | ≥ about 1 | = 1 | GATED |
| **H-mix** | = 1 | = 0 | = 0 | = 1 | > 1 | MIXED |
| **H-text** | can be < 0.33 | = 0 | = 0 | ≥ about 1 | > 1 | TEXT (not GATED) |
| **H-text, lower weight on i*** | can be < 0.33 | > 0 | = 0 | ≥ about 1 | > 1 | TEXT (not GATED) |
| **H-list** | ≈ ρ | > 0 | > 0 | ≈ ρ | ≫ 1 | LIST (not GATED) |
| **H-caption** (weight ρ_c for each shown caption carrying a swapped object; CC-558) | ≈ ρ_c | > 0 | > 0 | can be > 0.67; R_co < 1 | ≫ 1 | LIST by R_co (not GATED). Judge's simulation, K = 8, one or two mentions per class: G 0.20, R 0.77, R_co 0.46, read GATED in 20 of 20 studies without R_co (`~/vsps_out/judge_cc558/sim/adversarial2_cc558.py`) |
| **hybrid**, additive share s | (1 − s) G_g + s | > 0 | > 0 | ≥ about 1 | > 1 | GATED when s is well below 0.3, MIXED when s is well above 0.65, otherwise UNRESOLVED (§4.6) |
| **H-style / H-att** | undefined (U⁺ ≈ 0) | ≈ 0 | — | — | — | floor fails: STYLE or UNRESOLVED |

**Simulation.** `sim/gate_readouts.py` (Part B) checks every identity in this table by `assert` on a slot-level world with no model. Part A reproduces the toy of ruling CC-554 exactly (`sim/judge_toy_cc554.py`, sha256 3719054c): under a greedy readout a pure mixture gives G from 0.00 to 1.33. Part B shows the same failure in the slot-level world:
- the greedy (top-2) G of H-mix is 0.54 at λ = 0.15, 0.14 at λ = 0.03 and 0.04 at λ = 0.01, so a pure mixture can read GATED (0.14 and 0.04) or fall between the thresholds (0.54);
- the probability-level G of H-mix is 1.000 in all three.

Output: `sim/sim_output.txt`.

### 1.5 Existing results that bear on H-gate

**Results that contradict H-gate, or that it must still survive:**
- **H1 passes for InternVL3-8B** (C-N3D, Table S42). On OV-dev-B, images where `ret` lowered the score by more than 10 points carried an unsupported object found only in the shown captions more often than placebo losers did: Δ_BO +0.115 [0.041, 0.194]. The borrowed-object rate was 0.157 under `ret` and 0.072 under `rand`. A leak exists for at least one backbone. H-gate allows a leak and predicts its size (G_pred). If InternVL3 behaves as a mixture, this pilot will read MIXED or UNRESOLVED for it.
- **The out-of-source high-similarity tertile has the lowest point.** On XM-test2500 it is −1.82 [−3.96, 0.27] (Table S7). This is consistent with plausible-but-absent objects being borrowed more where retrieval looks most confident.
- **The rule that the gain follows the model's prior alignment** (DEPTH_BRIEF, Section 1(d)) is contradicted in its crude form. On OV-dev-B, Aya has the largest τ_any (+13.85) and a smaller τ_sel than Qwen (Table S39). C-GATE does not test this rule.

**Results that favour H-gate over H-mix, not decisively:**
- Neighbour-only object precision against reference gold is 77.31 under `ret` (714 mentions) and 73.50 under `rand` (317 mentions), for InternVL3 at τ = −∞ on OV-dev-B (Table S14). A mixture predicts much lower precision under `rand`. But neighbour-only objects include objects the model would have named anyway, and the base rate is not measured. These are greedy captions, so by §1.6 they do not separate the accounts either.

### 1.6 Why this design and not another

- **The readout is a probability, not a greedy mention.** A greedy caption mentions a class when the class crosses an argmax. Under an additive mixture, a supported class o already carries mass p0(o) and crosses far more often than an unsupported o′ with p0 ≈ 0. Under greedy decoding a mixture can therefore give any G from about 0 to above 1 (ruling CC-554, item 1(b); reproduced in sim Part A), so a greedy G cannot discriminate.
- **Why teacher forcing and not sampling.** Ruling CC-554 offered two probability-level routes, seeded samples or forced scoring at a fixed slot. Forced scoring is chosen for three reasons:
  - it is deterministic, so D1 can check it to a tolerance;
  - it measures r(o′) even where r(o′) is far below 1/S, the scale at which samples would read 0;
  - it gives the log-scale form check ψ and the parameter-free prediction G_pred, which samples cannot give at S = 4.

  The slot is fixed in §3.4.
- **The pairing shuffle has already run.** The `perm` arm shuffles which image a list belongs to (Table S39), and both H-gate and H-mix predict its result (τ_marg ≈ 0). It cannot separate them.
- **Only half of the supported classes are swapped in each list.** The list therefore stays relevant. A list-level gate ("this list fits less, borrow less") is measured, not assumed away: R measures it, and H-list is a named outcome.
- **The foreign image removes the text-only route.** A substitute drawn at random within its classifier group is often less coherent with the caption's other words than the native class. A language-level preference could then give G ≪ 1 with no image at all. The same text decoded with an image that supports neither class isolates that preference. D measures it on the probability scale, and Γ on the ratio scale, which does not depend on how strongly the context is weighted on each image.
- **The removal and insertion asymmetry is handled by the same control.** U⁺ is measured by removing a native class and U° by inserting a foreign one. On i* both operations act on two unsupported classes, so any asymmetry of the operations themselves, of the text or of the matcher enters U⁺* − U°* and cancels in D.

### 1.7 Closest published work (what is already shown)

- **Deng, Cao, Chen and Hooi, "Words or Vision: Do Vision-Language Models Have Blind Faith in Text?", CVPR 2025, pp. 3867–3876 (arXiv 2503.02199; read in full on arXiv HTML v1, copy in `lit/deng2025.txt`).**
  - **Design.** Ten VLMs on four vision-centric tasks (VQAv2, DocVQA, MathVista, brand recognition), each question given with a matching, a corrupted or an irrelevant text description, generated by a model. Decoding at temperature 0. The readout is the answer category (image answer, text answer, other) and a text-preference ratio.
  - **What it shows.** VLMs prefer the text when it conflicts with the image ("blind faith in text"). The preference is larger for relevant-looking text and when text tokens come before image tokens. The instruction moves it only a little: for Qwen2-VL-7B the text preference is 16.8% and 14.2% under the "Focus on Text" and "Focus on Image" prompts (their Figure 5); this compares two instructions, not an instruction with none.
  - **The interplay result (their Figure 7).** Models favour the image answer when the image certainty is high and the text certainty is low, and the text answer in the reverse case. This is a published, answer-level observation that **the image's certainty modulates how much the model takes from the text**. It is the nearest published analogue of H-gate, and C-GATE does not claim that idea as new.
  - **What it does not do:**
    - in-context captioning with retrieved examples;
    - an object-level swap at equal counts in the same slots;
    - a readout derived to separate a multiplicative gate from an additive mixture. Its readout is a greedy answer category, where §1.6 shows the two are not separated;
    - a foreign-image or list-level control.
- **Xu, Wang, Zhang, Poon and Chen, "From Introspection to Best Practices: Principled Analysis of Demonstrations in Multimodal In-Context Learning", NAACL 2025 (arXiv 2407.00902) [abstract only].** It perturbs the modality information of demonstrations across tasks and finds that models may follow demonstration-induced biases that contradict their pre-training priors. It makes no support-conditional object swap.
- **Li L. et al., arXiv 2507.08021** swaps in the least similar human captions and ablates the query image in an attention analysis, but makes no object-level, support-conditional swap. **Baldassini et al., arXiv 2404.15736** (CVPR 2024 Workshop; full text checked in DEPTH_BRIEF §4) reports text-driven multimodal ICL, majority-vote copying under similarity retrieval, and a "generic mode" of frequent n-grams when the demonstration images are mismatched. Both are as found in ruling CC-554, item 6, and DEPTH_BRIEF §4.
- **Li W. et al., ACL 2024, "Understanding Retrieval Robustness for Retrieval-augmented Image Captioning"** (cited in Paper C as Li2024RetrievalRobustness): in a trained retrieval-augmented captioner (SmallCap), tokens that occur in the majority of the retrieved captions are copied, including from bad captions (DEPTH_BRIEF §4). It is the nearest published analogue of the leak U°; it does not condition on visual support. **Yang et al., NeurIPS 2023** (cited): similar images with low-quality captions can hurt in-context captioning through short-cut reuse of the shown captions; no gating test.
- **What C-GATE adds, as far as these searches find:** a support-conditional, count-matched object swap in in-context captioning, a probability-level readout for which the rival forms' predictions are derived, and two controls (foreign image, kept-half retention) that turn the text-only and list-level routes into named outcomes. The decoding, scoring and bootstrap machinery is not new, and a mismatched-image control is a standard device; what is added is its use on the ratio scale (Γ) against a derived text-only prediction.

---

## 2. Data

### 2.1 Sets and roles

| set | role | size |
|---|---|---|
| **OV-carve-G** (new; called "OV-carve2" in ruling CC-554) | the only query set; every row | 1,000 images (rule in §2.2) |
| foreign images i* | shown in the foreign arms only (§3.3 step 6); taken from the OV-carve-G candidate list | one per query |
| D1 images | determinism and timing check D1 only, no row: 50 OV-carve-G candidates that are **not selected** (§2.2 step 7) | 50 |
| retrieval memory | example source | Paper C's Vietnamese memory: 10,501 images in 8,190 clusters (Section 3.5), unchanged |

**No test image in any role, and no list of a test set read.** The following sets are never read, staged, listed or intersected, by id, hash, descriptor or file name:
- the OpenViIC test set (binding 12 of the test-set ledger: "no other study uses it in any role");
- the KTVIC test set;
- the UIT-ViIC test set (231 images);
- XM-test2500 and XM600;
- the COCO Karpathy test split;
- NoCaps val;
- the Flickr30K test split.

C-GATE relies on two existing safeguards instead:
- Paper C's memory filter, which removed near-duplicates of the OpenViIC test and development, KTVIC test and development, and XM3600 images from the memory (Section 3.1; `lists.json` `counts.memory_dropped` 2,056);
- the training/test split of each dataset. Every C-GATE image is an OpenViIC training image.

An id-and-hash intersection with any barred list would need the investigator's yes (CC-554, question Q2); the default, NO, is what this registration implements. OV-dev-A and OV-dev-B have no role in C-GATE.

### 2.2 OV-carve-G: exact construction, fixed before any list is built

1. **Source file, and the only lists read.** The committed order file `manuscript/prereg/2026-11-18_c_conf/c_conf_carve_order.json` (sha256 `8e11bad51c77adc54c05b91a86f7b6f5a1f2d0e9032f06faf80f05e438d42850`; 5,925 rows of [cluster id, file name, image sha256]). It was built by `scripts/c_conf/c_conf_lists.py` (c774f1a4…) in the ids-only run licensed by CC-449; its run record is `c_conf_carve_order.run.txt` (4bc2da45…).
   - **What its rows already are:** singleton OpenViIC memory clusters, in a seeded random order (C-CONF REG2 §5.1). They already exclude (i), every OpenViIC file with a KTVIC copy in the panel file's `_pairs`, and the id matches of (iii).
   - **C-GATE reads only:**
     - this file;
     - `lists.json` (5c479f03…) for the memory;
     - the owners' lists named by exclusion (iii) of C-CONF REG2 §5.1, through the owners register `c_pvr_owners.json` (0cf330d3…) as re-read at the new date. **If the re-read register names a set barred by §2.1, that owner is skipped and its list is never opened.** The code opens input files only from an allowlist of the files named in this step, and it logs every path it opens;
     - the ids of C-CONF's carve (step 2).

     No other list is read, and no list of a set barred in §2.1.
   - **The order is the pinned order.** Round 1 ordered the pool by image sha256. That is replaced: C-GATE uses the file's own order, so that no second ordering of the same pool exists.
2. **C-CONF's carve and the reserved rows.** C-CONF's carve (OV-carve) is the first 2,000 rows of the order that survive the near-copy part of (iii); it is not the first 2,000 rows.
   - Let p_C be the position, in the order file, of the last id of C-CONF's carve list `c_conf_carve.json`, identified by its logged sha256 (owed, §11 item 3). That sha256 and the file's repository path are written into `LEDGER_L<ruling>.md` before the walk, and C0 asserts that the file read has that sha256. **If no logged sha256 exists, or no copy with that sha256 can be found, the construction STOPs (outcome NOT BUILT) and goes to the investigator; p_C is never estimated, guessed or rebuilt from the order file.**
   - Ruling CC-483, item 5, reserved "the next 2,000 surviving rows after the C-CONF carve" for a tier-2 OV-carve-2 of another Paper C pilot, and it holds every carve-2 feature pass until its own conditions are met. **C-GATE therefore runs no pass of any kind over rows p_C + 1 onward up to the boundary below.** The boundary is fixed by position: p_R = p_C + ⌈1.10 · p_C⌉ (the C-CONF carve needed p_C rows for 2,000 survivors; the reserve is given 10% more rows). C-GATE takes no row at or before p_R.
   - **Reserve check, from C-GATE's own rows only.** Let r_G be the share of rows p_R + 1 to 5,925 that survive the walk of step 3. If r_G · (p_R − p_C) < 2,134 (that is, 2,000 + 3·√2,000), the reserve may reach past p_R: the construction STOPs (outcome NOT BUILT) before any list is written and goes to the investigator. The order is a seeded random order, so the survival share of C-GATE's rows estimates that of the reserved rows.
3. **Walk.** The order file is walked **backwards**, from row 5,925 down to row p_R + 1. Each row is kept if it survives the near-copy part of exclusion (iii), C1–C3 against every image of another owner's set, applied by the same pinned tools as C-CONF's block 0:
   - `scripts/w25/w25.py` d6d12780…;
   - `scripts/match_openviic.py` c0d9dd30…;
   - SSCD weights 9f26bd4c….

   Owners held only as feature caches, OV-test among them, are not in that pass (C-CONF REG2 §5.1 (iii)).
4. **Candidates.** The first 1,600 survivors of the walk, in walk order. If fewer survive, all of them are candidates.
5. **Eligibility for the primary outcome.** This is computed from references and lists only, before any decode. Image i is eligible if the **first 4** clusters of its `ret` list mention at least 2 distinct scorable classes (§3.3 rule (h)) of sup_i. The first 4 are the list that InternVL3 and Aya see; Qwen sees the first 8, of which these are a prefix.
   - The images are the same for all backbones.
   - The lists come from the memory's stored image vectors: every candidate is a singleton memory cluster with a stored vector, so no new embedding pass is made.
6. **Selection.** Take the first 1,000 eligible candidates in walk order.
7. **D1 images, drawn after the selection is final.** All drops of §3.3 are CPU checks made before any decode, so the selection of step 6, with its replacements under step 8, is final first. D1 then takes the first 50 candidates in walk order that are neither selected nor dropped. No D1 image can become a query.
8. **Supply gates:**
   - If fewer than 1,000 candidates are eligible, take all of them.
   - **STOP (outcome SUPPLY) if fewer than 600 are eligible.**
   - Images dropped before decoding by §3.3 (no substitute, a round-trip failure, or no foreign image) are replaced by the next eligible candidates. **STOP (SUPPLY) if the drops exceed 10% of the eligible images.**
9. **Lists committed before the first decode (W6).** Under `manuscript/prereg/<date>_c_gate_pilot/`, each with its sha256 in that folder's `SHA256SUMS`:
   - `ov_carve_g_candidates.json`: position, cluster id, file name, image sha256;
   - `ov_carve_g_selected.json`: the same fields, plus the eligibility count per image;
   - `ov_carve_g_d1.json`;
   - `foreign_map.json` (i → i*);
   - `groups.tsv`;
   - the hashes of the swapped lists.

   Disjointness is then checkable from committed files: every position is > p_R; there is no id or image-sha256 overlap with `c_conf_carve.json`; there is no id overlap with any owner list of (iii).

The construction prints, before any decode:
- p_C and p_R, the sha256 of `c_conf_carve.json`, r_G and the reserve check of step 2;
- the walk length and each exclusion count;
- the candidate count and the eligible count;
- the drop counts by reason;
- the per-image reference count distribution;
- the sha256 of each committed list.

### 2.3 Gold

- **Support.** sup_i and uns_i come from the released references of each OpenViIC training image, through the tone-normalised Vietnamese matcher (Paper C, "Instrument definitions"). No label is created. No model output is gold. The zero-shot caption is **not** used to define support, so all lists can be built and hashed before the first decode.
- **Known bias, stated now.** References omit some present objects, so some classes in uns_i are present in the image. Such a class can be taken up because the image supports it, and that raises U°. The bias therefore pushes G upwards, against H-gate. As a sensitivity (S6), U° is also reported for substitutes o′ that no reference of the query's top-8 eligible clusters mentions.
- **Foreign images.** The condition "o and o′ ∈ uns_{i*}" uses i*'s references by the same rule. The same bias makes some o′ present in i*, which raises U°* and lowers D, against GATED.

### 2.4 Custody and ledger

- **Ledger.** The line goes into `manuscript/directions/PORTFOLIO_3Y_2026-10-29.md`, §2.3 ("Test-set ledger"). The request is committed as `manuscript/prereg/<date>_c_gate_pilot/LEDGER_L<ruling>.md`, in the pattern of `LEDGER_L545a.md`, and must be granted before any list is built. The line says:
  - "C-GATE: OpenViIC training images (OV-carve-G, ≤ 1,000 queries, plus their foreign images and 50 D1 images, all from `c_conf_carve_order.json` rows after p_R, rule of this registration §2.2) as development queries; disjoint from OV-carve and from the rows reserved by CC-483 item 5; no test set of any paper staged, decoded, scored, listed or read; results labelled DEVELOPMENT / C-GATE, NON-CONFIRMATORY."
  - The sha256 of this registration.
- **Custody check C0 (no barred list read).** Before the first decode, the code asserts:
  - (a) every OV-carve-G, i* and D1 id is a row of the order file at a position > p_R;
  - (b) there is no id or image-sha256 overlap with `c_conf_carve.json`;
  - (c) there is no id overlap with each owner list of (iii);
  - (d) the run folder holds only the committed lists of §2.2 step 9 and the pinned code;
  - (e) the log of opened input paths of the construction pass (§2.2 step 1) holds only allowlisted files, and none of a set barred by §2.1.

  Any failure STOPs the run.
- **File-name scan.** As in C-N3D (Section S7.6), the run folder is scanned before and after the run. It must contain no test image, caption or output.

---

## 3. Models, arms, swaps and readout

### 3.1 Models (pinned as in Paper C, "Instrument definitions")

| backbone | hub id | revision | configuration | prompt tail |
|---|---|---|---|---|
| Qwen2.5-VL-7B | Qwen/Qwen2.5-VL-7B-Instruct | `cc594898` | K = 8, order first | **T1**: asks the model to state only what is visible |
| InternVL3-8B | OpenGVLab/InternVL3-8B-hf | `259a3b64` | K = 4, order last, τ = −∞ (no deletion step, no verifier), as in Section S3.8 | **T2**: omits that sentence |
| Aya-Vision-8B | CohereLabs/aya-vision-8b | `d7601ac8` | K = 4, order last (Section 3.7) | **T1** |

- **Embedder:** google/siglip2-so400m-patch14-384 `e8e48729`, near cut θ = 0.92. The query's own cluster is removed from every arm.
- **Prompt templates:**
  - Vietnamese in-context template, sha256 `7478361a…`;
  - zero-shot prompt, sha256 `8870589c…`.
- **Greedy decoding (secondary rows only):** batch size 1, at most 60 new tokens, bf16, each model's pinned processor settings.
- **Environment:** a fresh virtual environment built on the rented card from the pinned freeze of C-CONF's generation environment. Its freeze sha256 must equal the pinned one, by gate H0.

### 3.2 Arms (per backbone; all text-only examples)

| arm | example list | image | readout |
|---|---|---|---|
| `zs` | none (zero-shot prompt) | i | greedy |
| `rand` | draw d0 of Paper C's seeded random eligible list (Section 3.2) | i | greedy |
| `ret` | i's retrieved list (Section 3.2) | i | greedy and probe |
| `ret-swapA` | `ret`'s captions, with every mention of each class in half A of S_i,b replaced by its substitute (§3.3) | i | greedy and probe |
| `ret-swapB` | the same for half B, the complement of A | i | greedy and probe |
| `ret-swapU` | `ret`'s captions, with every mention of each class in uns_i ∩ (classes in the list) replaced by another class in uns_i, under the same rule. This is the substitution-artefact control. If the list mentions no unsupported class, the arm equals `ret`: its caption is copied from `ret` and not decoded | i | greedy |
| `ret*`, `ret-swapA*`, `ret-swapB*` | the same three lists, byte for byte | **i*** | probe |

All arms of a backbone share the template, K, order and tail. The code checks, per image, that the prompt bytes of any two arms differ only inside the example block, or only in the image for a starred arm and its unstarred twin (gate C2).

### 3.3 The swap rule, fixed and deterministic

For query i, backbone b and the K_b captions of its `ret` list that b is shown:

1. **Supported classes in the list.** S_i,b is the set of scorable classes (rule (h)) of sup_i that the matcher finds in at least one of the K_b shown captions. S_i,b, its halves and its substitutes are built per backbone. InternVL3 and Aya see the same 4 captions, so their lists are identical.
2. **The halves.** Order S_i,b by class id and permute it with a generator seeded by sha256("C-GATE|halves|" + image id). Half A is the first ⌈|S_i,b|/2⌉ classes and half B the rest. Eligibility gives |S_i,b| ≥ 2, so both halves are non-empty.
3. **The substitute for each class o in S_i,b.** It is the first class o′, in an order seeded by sha256("C-GATE|sub|" + image id + "|" + o), that meets all of these conditions:
   - (a) o′ ∈ uns_i;
   - (b) o′ is not mentioned in any of the K_b shown captions of i;
   - (c) o′ is in the same Vietnamese classifier group as o: người / con / chiếc / cái / cây / other. A pinned group table maps each class of the lexicon to one group; it is written and hashed before any list is built;
   - (d) o′'s document frequency in the memory captions is within a factor 2 of o's;
   - (e) o′'s first lexicon form has the same syllable count as the most frequent surface form of o in the K_b captions (ties broken by the first mention). The other mentions of o may differ by a syllable; the count of such mentions is printed;
   - (f) o′ and o do not map to the same class of the 112-class English verifier map, and o′ is not mapped to any class of sup_i there;
   - (g) o′ is not already used as a substitute for another class of the same image;
   - **(h) prefix rule (new; class level, CC-558).** o and o′ are both scorable. A class is **scorable** if none of its lexicon forms is a syllable-prefix of a lexicon form of another class. The scorable list is computed from the lexicon alone, written beside `groups.tsv` and hashed with it before any list is built, and the number of non-scorable classes is printed. A non-scorable class is never in S_i,b, never a substitute and never scored; its mentions stay unchanged in every arm. No image is dropped by this rule.
4. **Relaxation.** If no class meets (a)–(h), relax (d) to a factor 4, once. If there is still none, image i is dropped before decoding and counted under the 10% gate of §2.2 step 8.
5. **Replacement.** The pinned matcher is extended to return character spans; a self-test checks that the extension changes no class set. Every matched surface span of o is replaced by φ(o′), the lexicon's first form of o′, with the original span's capitalisation. Every other character of the caption is unchanged.
6. **Foreign image.** i* is the first OV-carve-G candidate after i in walk order (cyclic) that meets all of these conditions:
   - i* ≠ i;
   - i*'s cluster is not among i's top-8 retrieved clusters, and i's cluster is not among i*'s;
   - every o and o′ of i, over all three backbones, is in uns_{i*}.

   If no candidate qualifies, i is dropped before decoding and counted.
7. **Matcher round-trip check (W3), before any decode.** For every swapped caption x′ made from caption x with swapped classes W and substitutes W′:
   - (i) matcher(x′) = (matcher(x) − W) ∪ W′, exactly as class sets;
   - (ii) for every o ∈ W, the number of matched spans of o′ in x′ equals the number of matched spans of o in x;
   - (iii) matcher(σ(u)) = {u} for every scored string.

   An image with any failure is dropped before decoding and counted under the 10% gate. The failure counts are printed by type.

The swapped lists and the foreign map are written once, on the run machine, hashed, and decoded from those files. They are never rebuilt elsewhere. This follows the post-hoc lesson of Section S6.10.11, where lists rebuilt on another machine differed for 1 image in 2,001.

### 3.4 The registered readout: teacher-forced probability at a fixed slot

- **Prompt.** The prompt of each probe arm is exactly that arm's in-context prompt: template `7478361a…` with the backbone's tail, rendered by the backbone's pinned processor chat template with the generation prompt added.
- **Probe prefix.** The assistant turn is then forced to begin with P1 = "Trong bức ảnh có" ("In the picture there is"), as NFC UTF-8 bytes. P1 was written for this study and contains no dataset caption and no model output. It is identical across arms, images and backbones.
- **Scored string.** σ(u) = " " + φ(u) in lower case:
  - for o, φ(o) is its most frequent surface form in the K_b captions, which is the form the swap removes;
  - for o′, φ(o′) is its first lexicon form, which is the form the swap inserts.

  The same string is scored for u in every arm of the instance, own and foreign.
- **Classifier.** No classifier word is added to P1. The scored string is the span text itself, so a classifier that belongs to the lexicon form is scored with it. By (c), o and o′ share their classifier group, so P1 suits both equally.
- **Probability.** r_a(u) = exp(Σ_t log softmax(logits)_t) over **all** tokens of σ(u) under b's own tokenizer: the full-string probability, not the first-token probability. It is computed in float32 from bf16 logits, from one prefill of prompt + P1 followed by one cached continuation per string. The full-string probability is well defined when o and o′ share a first token, so no exclusion for shared first tokens is needed. Rule (h) keeps the string probability close to the class probability at the slot. The token counts of σ(o) and σ(o′) are printed per backbone. σ(u) is NFC-normalised after lower-casing. For every scored string the code asserts that the token ids of prompt + P1 are an exact prefix of the token ids of prompt + P1 + σ(u) under b's tokenizer; a string that fails is not scored, its instance is dropped before any decode and counted under the 10% gate. D1 (c) compares the cached score with the score of that joint tokenisation. Any property of a string that does not depend on the image (its token count, its form, its calibration) enters r(u) by the same factor on i and on i*; under every account in which the context's effect does not depend on the image it leaves G* = G and so Γ = 0, and it therefore cannot produce GATED.
- **Strings scored per probe arm.** Every class of S_i,b and every substitute: 2|S_i,b| strings.
- **Second probe (secondary S11 only).** P2 = "Bức ảnh cho thấy" ("The picture shows"), scored the same way from the same prefill of the prompt.
- **What the readout licenses.** It measures the model's distribution over object names at one fixed position. A GO therefore licenses a statement about "the model's probabilities of shown object names at a fixed position", not about free captions. The greedy rows S1–S5 and S10 link it to captions.

---

## 4. Estimands and intervals

Instances are counted per backbone b. **Instance set J_b:** one instance j = (i, o_j, o′_j, h_j) for each image i and each class o_j ∈ S_i,b. Here h_j is the half that contains o_j and o′_j is its substitute. Each supported class is swapped in exactly one of the two arms. r_a is the probe readout of §3.4 in arm a; `h` denotes the arm `ret-swap(h_j)`, `h̄` the other swap arm, and a star the foreign twin.

### 4.1 Primary: the gate ratio

- **Uptake:** U⁺_j = r_ret(o_j) − r_h(o_j).
- **Leak:** U°_j = r_h(o′_j) − r_ret(o′_j).
- **Gate ratio:** G_b = Σ_j U°_j / Σ_j U⁺_j, a ratio of sums over all instances of all images.

### 4.2 The two controls that enter the rule

- **Foreign-image contrast:** D_b = mean over j of [(U⁺_j − U°_j) − (U⁺*_j − U°*_j)], where U⁺*_j = r_ret*(o_j) − r_h*(o_j) and U°*_j = r_h*(o′_j) − r_ret*(o′_j).
- **Ratio on the foreign image:** G*_b = Σ_j U°*_j / Σ_j U⁺*_j, and Γ_b = G*_b − G_b.
- **Retention:** R_b = Σ_j [r_h̄(o_j) − r_h(o_j)] / Σ_j U⁺_j.
- **Retention in shared captions (CC-558):** J_co,b is the set of instances j whose class o_j shares at least one of the K_b shown captions of `ret` with a class of the other half h̄_j; it is fixed from the lists before any decode, and its size is printed. R_co,b is R_b computed on J_co,b only. R_co,b is **assessable** if J_co,b holds instances of at least 100 images and at most 2.5% of resamples have Σ_{J_co} U⁺ ≤ 0. Under equation (1) a kept class is unaffected by which caption carries it, so R_co ≥ about 1; under a mixture whose weight falls for each shown caption that carries a swapped object (H-caption, §1.4), R_co falls with that weight while R over all kept classes can stay above 0.67.

### 4.3 Form and prediction (secondary, with fixed readings in §4.5)

- **Kept-class correction:** κ_j = mean over the classes k of half h̄_j of [log r_h(k) − log r_ret(k)].
- **Corrected log boosts:**
  - L⁺_j = log r_ret(o_j) − log r_h(o_j) + κ_j;
  - L°_j = log r_h(o′_j) − log r_ret(o′_j) − κ_j;
  - ψ_b = Σ L°_j / Σ L⁺_j.
- **Parameter-free prediction of equation (1):** G_pred,b = Σ_j r_ret(o′_j)(exp(L⁺_j + κ_j) − 1) / Σ_j U⁺_j.
- **Additive share:** s_b = (G_b − G_pred,b) / (1 − G_pred,b).

### 4.4 Strata, interval, floor

- **Z-strata of U⁺.** Instances are split by whether o_j appears in the same backbone's greedy `zs` caption. G_noZS is G on the instances with o_j absent from `zs`.
  - Under the probability readout, neither account's G depends on this split: H-mix gives G = 1 in every subset.
  - The split is kept as a robustness condition for MIXED. Under H-gate, G rises where p0(o) is low, so this condition guards MIXED against a gated backbone with low-prior classes.
- **P-stratum of U°: plausible-absent.** Substitutes o′ that at least one caption of the query's top-8 eligible clusters (other than the K_b shown) mentions. G_P is computed on it.
- **Interval.** A paired percentile bootstrap that resamples **images**, with all of an image's instances kept together:
  - B = 2,000;
  - index matrix `numpy.random.default_rng(1130).integers(0, n, (B, n))`, one per backbone, shared by every statistic of that backbone, greedy rows included;
  - every ratio recomputed inside each resample;
  - 95% percentile bounds, two-sided;
  - a resample with ΣU⁺ ≤ 0 is counted, and the upper bound of G is set to +∞ if more than 2.5% of resamples have ΣU⁺ ≤ 0;
  - on the foreign image the same rule acts against GATED: a resample with ΣU⁺* ≤ 0 gives Γ = −∞ in that resample, and Γ's lower bound is set to −∞ if more than 2.5% of resamples have ΣU⁺* ≤ 0; R and R_co are −∞ in a resample whose denominator is ≤ 0. The point estimates G*, Γ, R and R_co are not defined when their full-sample denominator is ≤ 0, and the row then reads as if the bound were −∞.
- **Floor.** The 95% lower bound of mean U⁺ is above 0 and at most 2.5% of resamples have ΣU⁺ ≤ 0.
  - Round 1's floor of 0.05 was a mention rate. It is not carried over, because slot probabilities are on another scale and G is scale-free.
  - The floor only guards the ratio against a near-zero denominator.

### 4.5 Secondary estimands

These are per backbone and carry no family. Each is a paired image bootstrap with the same index matrix. CIDEr-D here is stripped CIDEr-D ×100, with Paper C's kit and document frequencies over OV-carve-G's references. Write s̄_swap = ½[s(`ret-swapA`) + s(`ret-swapB`)].

| name | estimand | reading fixed in advance |
|---|---|---|
| S1 | τ_sel = s(`ret`) − s(`rand`), greedy | descriptive. It is not a replication: eligibility selects images whose retrieved lists hold supported classes, so it is biased upwards; no claim |
| S2 | Δ_swap = s(`ret`) − s̄_swap, greedy | H-gate and H-mix: > 0. It enters the wording of §9 only: a GATED row with S2's 95% lower bound > 0 adds "and the caption score falls when supported objects are swapped out" |
| S3 | Δ_rest = s̄_swap − s(`rand`), greedy | H-gate: between 0 and τ_sel. Its point must be ≥ −2.0 for GATED (§5.1) |
| S4 | CHAIR_i(swap) − CHAIR_i(`rand`), greedy, reference gold | H-mix: rises; H-gate: ≈ 0 or small; descriptive |
| S5 | the artefact row A = s(`ret-swapU`) − s(`ret`), greedy | ≈ 0 for every account; ARTEFACT if its point is < −2.0 |
| S6 | G with U° restricted to substitutes that no reference in the top-8 neighbourhood mentions (§2.3) | a MIXED condition (§5.1); otherwise descriptive |
| S7 | G_b computed separately on half A and on half B | consistency; no rule |
| S8 | ψ_b (§4.3) | "multiplicative, as equation (1) states" if its 95% interval lies inside [0.67, 1.5]; "additive-like" if its lower bound > 1.5; otherwise not read. It enters §9 wording only |
| S9 | G_pred,b and s_b (§4.3) | under equation (1), G = G_pred. The §9 wording quotes s_b as "the estimated share of uptake carried by an additive path, under the hybrid model of §1.4". A multiplicative world whose log boost is larger for unsupported substitutes also gives s_b > 0 with no additive path (judge's simulation, CC-558), so s_b is never read as proof of an additive path |
| S10 | greedy G (mentions in greedy captions of `ret` and `ret-swapX`) | descriptive only. §1.6 shows it is not a valid discriminator; it is printed so that the record shows how far it departs from G |
| S11 | G from probe P2 | consistency; no rule |
| S12 | G_P (plausible-absent stratum) | enters §5.2's GO sentence as in round 1 |

### 4.6 Threshold justification and the pre-run simulated decision table (W9, W10)

- **The thresholds, from the hybrid.** By the hybrid identity G = (1 − s) G_g + s (§1.4), with G_g = G_pred:
  - G < 0.33 means s < (0.33 − G_g)/(1 − G_g) ≤ 1/3;
  - G > 0.67 means s > (0.67 − G_g)/(1 − G_g), which is > 0.63 when G_g ≤ 0.1.

  GATED therefore reads "less than about a third of the uptake travels an additive path", and MIXED reads "more than about two thirds does". The values stay 0.33 and 0.67 as in round 1. They were chosen, before any data, as round values; the identity gives their reading in terms of s, it does not derive them.
- **R > 0.67, from H-list.** H-list gives G ≈ R. With R > 0.67, a list-level loss alone cannot produce G < 0.33.
- **D > 0 and Γ > 0.** H-mix and H-text give D = 0 and Γ = 0 exactly, and H-gate gives both > 0. The composite text form gives D > 0 but Γ = 0, so it reads TEXT (sim Part B).
- **The rows are worlds, not data.** The rows below come from `sim/gate_readouts.py` Part C. No data were used. Assumptions:
  - |S| from 2 to 5 per image, K = 4;
  - slot probability about 0.05 for a supported class (log-sd 0.8) and about 0.0015 for an unsupported one (log-sd 1.0);
  - per-image β with sd β/4;
  - every readout multiplied by exp(N(0, σ)) for unmodelled deviation from the account;
  - 40 simulated studies per row, image bootstrap B = 200, one backbone;
  - no CIDEr condition (S3 is not simulated);
  - MIXED also needs G > 0.67 on two subsets that stand in for the corrections of §5.1 rule 4: supported classes with slot probability below 0.055 (for G_noZS) and a fixed half of the substitutes (for S6). The corrections themselves use data the simulation does not have, so the MIXED shares are an approximation, not an upper or lower bound.

Share of 40 simulated studies per outcome (`sim/sim_output.txt`, Part C):

| simulated world | population G | GATED (n 1,000, σ 0.3) | TEXT | LIST | MIXED | UNRESOLVED | GATED (n 600) | MIXED (n 600) | GATED (σ 0.6) | MIXED (σ 0.6) |
|---|---|---|---|---|---|---|---|---|---|---|
| H-gate, beta 2 | 0.058 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 0.00 | 1.00 | 0.00 |
| H-gate, beta 1 | 0.048 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 0.00 | 1.00 | 0.00 |
| H-gate, beta 0.3 | 0.045 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 0.00 | 0.97 | 0.00 |
| hybrid, omega 0.05 | 0.077 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 0.00 | 1.00 | 0.00 |
| hybrid, omega 0.3 | 0.194 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 0.00 | 1.00 | 0.00 |
| hybrid, omega 0.5 | 0.324 | 0.05 | 0.00 | 0.00 | 0.00 | 0.95 | 0.03 | 0.00 | 0.05 | 0.00 |
| hybrid, omega 0.6 | 0.408 | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| hybrid, omega 0.8 | 0.634 | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| hybrid, omega 0.95 | 0.889 | 0.00 | 0.00 | 0.00 | 1.00 | 0.00 | 0.00 | 1.00 | 0.00 | 1.00 |
| H-mix, lambda 0.15 | 1.000 | 0.00 | 0.00 | 0.00 | 1.00 | 0.00 | 0.00 | 1.00 | 0.00 | 1.00 |
| H-mix, lambda 0.03 | 1.000 | 0.00 | 0.00 | 0.00 | 0.97 | 0.03 | 0.00 | 0.93 | 0.00 | 0.50 |
| H-mix, lambda 0.01 | 1.000 | 0.00 | 0.00 | 0.00 | 0.35 | 0.65 | 0.00 | 0.12 | 0.00 | 0.00 |
| text-coherence mixture | 0.193 | 0.03 | 0.97 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.03 | 0.00 |
| text mix, i* weight x0.3 | 0.193 | 0.05 | 0.95 | 0.00 | 0.00 | 0.00 | 0.05 | 0.00 | 0.05 | 0.00 |
| list-level mixture | 0.263 | 0.00 | 0.00 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| no uptake (H-style) | undefined | 0.00 | 0.05 | 0.00 | 0.00 | 0.95 | 0.00 | 0.00 | 0.00 | 0.00 |

- **Reading.**
  - **GATED.** It is reached in 0.97–1.00 of the studies for every world with an additive share s ≤ 0.14, down to β = 0.3, where U⁺ is about 0.01.
  - **MIXED, with the two correction proxies.** For additive mixtures it is reached in 1.00 at λ = 0.15. At λ = 0.03 it is reached in 0.97, 0.93 and 0.50 across the three settings; at λ = 0.01 (U⁺ about 0.003) in 0.35, 0.12 and 0.00. A weak mixture therefore mostly reads UNRESOLVED, never GATED. KILL needs MIXED on two backbones, so a weak mixture leaves C-GATE INCONCLUSIVE rather than refuting H-gate.
  - **The control worlds.**
    - The text-only world reads TEXT in 0.97–1.00 and GATED in 0.00–0.03.
    - The composite text world, whose weight is lower on i* (D > 0), reads TEXT in 0.95 and GATED in 0.05. That GATED share (2 of 40) is within the sampling error of 40 studies around the one-sided 2.5% error of Γ's bound.
    - The list-level world reads LIST in 0.93–1.00.
    - None of these controls can be reached with a greedy readout.
  - **Near the boundary.** For the hybrid at a true G of 0.32 (s = 0.28), GATED has power of only 0.03–0.05. Hybrids with true G from 0.41 to 0.63 read UNRESOLVED.
  - **The no-uptake world** fails the floor in 0.95–0.97. Its STYLE branch needs S2 and is not simulated. The other 0.03–0.05 pass the floor by chance and then read TEXT.
  - The table rests on the assumptions listed. The run prints the realised U⁺, G_pred and ΣU⁺ ≤ 0 share, so that the reader can place the result in the table.

---

## 5. Decision rules, fixed before any list is built

### 5.1 Per backbone

The rules are applied in this order. The first that fires gives the row.

1. **ARTEFACT:** S5's point is below −2.0. The backbone's rows are printed and not decided.
2. **Floor.** If the floor of §4.4 fails: **STYLE** if S2's 90% interval lies inside (−2.0, +2.0), otherwise **UNRESOLVED**.
3. **If G_b's 95% upper bound is below 0.33:**
   - **TEXT** if D_b's 95% lower bound is not above 0, or Γ_b's 95% lower bound is not above 0;
   - otherwise **LIST** if R_b's 95% lower bound is not above 0.67, or R_co,b is assessable and its 95% lower bound is not above 0.67;
   - otherwise **UNRESOLVED (caption-level)** if R_co,b is not assessable;
   - otherwise **GATED** if S3's point is at or above −2.0;
   - otherwise **UNRESOLVED**.
4. **MIXED:** G_b's 95% lower bound is above 0.67, **and** the same holds for the S6 G and for G_noZS. Both the gold bias of §2.3 and the low-prior classes push G up, so a MIXED row must survive both corrections.
5. **UNRESOLVED:** none of the above.

**If block 2 (§7) did not finish for a backbone,** its S2, S3 and S5 are NOT RUN. Rule 1 is then skipped. A row that would reach GATED reads UNRESOLVED (caps), and a row whose floor fails reads UNRESOLVED (caps), because STYLE needs S2. TEXT, LIST and MIXED apply as written, since they need only block 1.

### 5.2 Study outcome

| outcome | rule | meaning |
|---|---|---|
| **GO** | GATED for at least 2 of the 3 backbones, and MIXED for none | H-gate holds on fresh development queries, for the substitutes used, in the probe probabilities. If G_P's 95% upper bound is not below 0.33 for a GATED backbone, the GO sentence for that backbone says "arbitrary absent objects" and not "plausible absent objects" |
| **KILL** | MIXED for at least 2 of 3, or STYLE for at least 2 of 3 | H-gate is refuted on this design |
| **INCONCLUSIVE** | anything else, including GATED for exactly 1 backbone, a split between GATED and MIXED, and any TEXT or LIST rows | no mechanism claim beyond the existing post-hoc reading. TEXT or LIST rows are reported with their fixed sentence (§9) |
| **SUPPLY** | a supply gate of §2.2 fires | the study did not run its estimands; reported as such |

**Multiplicity.** No family-wise adjustment is made. The per-backbone 95% bounds are two-sided, so each one-sided rule holds at 0.025. GO also needs two of three backbones to agree, which is stricter than any one row.

### 5.3 The contradicting result

H-gate is contradicted by MIXED for at least 2 of 3 backbones, with both corrections. A STYLE outcome would conflict with the τ_pair rows of Table S39 and would be reported as a conflict.

### 5.4 What must not happen

- No threshold, half rule, substitute rule, probe, floor, K, arm, seed or set is changed after the first list is built.
- A row that is not GATED is never called "consistent with gating" in the paper.

---

## 6. Gates before and during the run

| gate | check | on failure |
|---|---|---|
| C0 | the custody asserts of §2.4 | STOP; no decode |
| C1 | supply: eligible ≥ 600; drops ≤ 10% (§2.2 step 8) | SUPPLY |
| C2 | prompt-diff check: for every image and pair of arms, the bytes differ only inside the example block (starred twins: only in the image); `ret-swapX` differs from `ret` only at matched spans | STOP |
| C3 | the matcher round-trip check (§3.3 step 7) has run on every swapped caption and its drops are counted | STOP |
| H0 | host checks: no other GPU job; environment freeze sha256 equal to the pinned one | STOP |
| D1 | on the 50 D1 images, per backbone: (a) greedy `ret` decoded twice, in stored and reversed order at batch size 1, gives 50/50 identical strings; (b) the probe readout of `ret` for a fixed string set (σ of the first 10 lexicon classes by class id, so that it is defined for images with no S_i,b), computed twice in reversed order, gives \|Δ log r\| ≤ 0.01 nats for every scored string; (c) on the first 10 D1 images, the cached-continuation scores equal uncached full-sequence scores within 0.01 nats; (d) timing per prefill and per greedy decode, with the projection of blocks 1 and 2 against their hard caps | (a)–(c): STOP for that backbone, whose rows are UNRESOLVED (D1); (d): projection above the hard cap STOPs before block 1 |
| K-cap | GPU-hours per block (§7) | stop at the hard cap; rows of unfinished blocks NOT RUN |

---

## 7. Compute (W10)

**Machine.** One rented 24 GB card (RTX 3090, 4090 or 5090 within the group's rental spec), named with its host id in `gpu.txt` before D1, and used for development only. The investigator's computer is held by Objective 3.1 (G2 and G3; LOG OPS-1128fd), so it is not used unless no registered step of another study needs it on that night; if it is used, that is recorded in `gpu.txt`. The fresh-host bundle is run first. Every run must fit 24 GB, and the peak memory is recorded per backbone.

**Fixed order of work:**
1. block 0 (D1, all backbones);
2. block 1 for Qwen2.5-VL-7B, then InternVL3-8B, then Aya-Vision-8B;
3. block 2 in the same backbone order.

Scoring is on CPU, after block 2 or after a cap stop.

| block | content | count | estimate | soft cap | hard cap |
|---|---|---|---|---|---|
| 0 | D1: 50 images × (2 greedy `ret` + 2 probe passes of `ret` with 10 strings + 10 uncached checks) × 3 backbones | about 1,000 forward passes | 0.3 GPU-h | 0.5 | 0.75 |
| 1 (primary) | probe arms: 6 prompts per image (3 own, 3 foreign), one prefill each, then 2\|S\| strings × 2 probes as cached continuations; plus greedy `zs` (needed for G_noZS) | 1,000 × 3 × 6 = 18,000 prefills; 3,000 greedy | 3.5 GPU-h (0.5 s per prefill with its continuations, 1 s per greedy caption; estimates, not printed numbers) | 4.5 | 6 |
| 2 (secondary) | greedy `rand`, `ret`, `ret-swapA`, `ret-swapB`, `ret-swapU` (copied where equal to `ret`) | ≤ 15,000 | 4.5 GPU-h | 6 | 8 |

**Total hard cap:** 14.75 GPU-hours, about two nights. The 1 s per caption estimate comes from the arm counts of Paper C's attribution study and its 12.27 GPU-hours (Sections S3.8 and 6.10); it is not a printed number. D1(d) replaces every estimate in this table by a measured projection before block 1.

**At a hard cap:** the block stops, and the unfinished backbone's rows of that block are NOT RUN. A backbone with block 1 complete and block 2 incomplete is decided only for rules that do not need block 2 (§5.1, last line). Time left after block 2 is not used for another arm.

---

## 8. Code list, each piece with its synthetic self-test

No code exists yet, except `sim/`. Each file is written, self-tested and hashed before the run document is committed. Mutant tests change each threshold and rule and must be killed by the self-tests.

**Reused by sha256, as pinned by C-CONF:**
- `scripts/c_conf/c_conf_lists.py` c774f1a4… (the order file; not re-run);
- `scripts/c_conf/c_t1.py` 022af90e… (list builder and runner of C-CONF; its role is to be confirmed by the coordinator);
- `scripts/w25/w25.py` d6d12780…;
- `scripts/match_openviic.py` c0d9dd30….

The pinned Vietnamese matcher and Paper C's CIDEr-D and CHAIR kit are reused by the sha256 that the coordinator names from the committed tree (§11 item 6). That sha256 must be the one Paper C's registered rows used (the matcher of Tables S8 and S14, the kit of Table S39), named with the commit that pins it and written into `LEDGER_L<ruling>.md` before the construction pass; no other version may be named, and a version that cannot be traced to those rows STOPs the construction (outcome NOT BUILT). The matcher defines the gold of §2.3, so it is fixed before any list.

| # | file | computes | synthetic self-test (no dataset caption) | mutant that must be killed |
|---|---|---|---|---|
| 1 | `carve_g.py` | §2.2 walk, p_C and p_R, near-copy exclusion, candidates, eligibility, selection, D1 images, supply gates, committed lists | a 60-row synthetic order file with a planted C-CONF carve, planted near-copies and planted reserved rows: exact expected positions, candidate, selected and D1 lists; determinism over two runs; the SUPPLY branch at 599 eligible; no position ≤ p_R | walk forwards; p_R off by one; D1 taken from selected images |
| 2 | `lists.py` (reuse of the C-CONF list builder) | `ret` and `rand` d0 lists, own cluster removed, near cut applied | a synthetic 30-cluster memory with hand-set cosines, a tie at the cut and the own cluster: expected lists, ties broken by cluster id | own cluster kept |
| 3 | `support.py` | sup_i and uns_i from references via the pinned matcher | synthetic references with both tone-mark placements, a class named twice and a non-class word: expected class sets | tone normalisation off |
| 4 | `groups.tsv` + `swap.py` | halves, substitutes (a)–(h), span replacement, `ret-swapU` lists | a synthetic lexicon of 12 classes in 3 classifier groups and 4 lists: expected halves; substitutes meeting (a)–(h); the relaxation fired once; the drop branch; only the spans changed (character diff); A ∪ B = S_i,b and A ∩ B = ∅; byte-identical outputs on two runs; a planted prefix collision is refused | (h) off; (b) off; relaxation applied twice |
| 5 | `roundtrip.py` | gate C3 (§3.3 step 7) | a synthetic caption where the inserted form overlaps another lexicon form by longest match, and a tone-variant form: both are caught and dropped; a clean swap passes | (ii) count check off |
| 6 | `foreign.py` | i* (§3.3 step 6) | a synthetic 10-image candidate list: expected i* with cyclic wrap; an image whose only qualifying i* is in its top-8 clusters is dropped; no i* supports any o or o′ | top-8 exclusion off; cyclic wrap off |
| 7 | `prompt_check.py` | gate C2 | two prompts that differ outside the example block must fail; two that differ inside it must pass; starred twins that differ in any text byte must fail | image-only check off |
| 8 | `probe.py` | §3.4 readout; D1 (b), (c) | a mock language model with a hand-set token table: the full-string probability equals the product of token probabilities; cached equals uncached; P1 bytes are NFC and equal across arms; a scored string with a shared first token is scored in full | first-token probability only; cache reused across arms |
| 9 | runner (reuse of the attribution-study batch-size-1 runner, with new arm names) | greedy decodes; D1 (a) | a mock model that echoes its prompt hash: the arm-to-list mapping is correct; `ret-swapU` copies when the list is unchanged; the resume logic does not skip or repeat | swapU copied when the list changed |
| 10 | `gate_score.py` | U⁺, U°, G, D, G*, Γ, R, κ, L, ψ, G_pred, s, strata, the floor, the image bootstrap | with `sim/gate_readouts.py` as oracle: (i) a **probability-level mixture** world: G = 1, D = 0, R = 1 within 1e-9; (ii) an **equation-(1)** world: G = G_pred and ψ = 1 within 1e-9, D > 0; (iii) a **text-coherence** world reads TEXT, and so does the composite world with a lower weight on i* (D > 0, Γ = 0); (iv) a **list-level** world reads LIST; (v) U⁺ = 0 reads floor fail; (vi) a **greedy-mixture** world (top-2 argmax, λ = 0.1) gives a greedy G < 0.33, which is recorded as the reason the greedy G is not primary; (vii) a ΣU⁺ ≤ 0 share above 2.5% sets G's upper bound to +∞; (viii) duplicating all instances of one image changes the interval as one image's weight; (ix) a caption-level world (K = 8, one or two mentions per class) reads LIST through R_co and not GATED; (x) more than 2.5% of resamples with ΣU⁺* ≤ 0 sets Γ's lower bound to −∞ | D sign flipped; Γ omitted from the TEXT rule; R uses h instead of h̄; R_co computed on all instances; Γ's −∞ rule off; ratio of means replaced by mean of ratios; κ omitted |
| 11 | `cider_chair.py` (Paper C's kit by sha256) | S1–S5 | identical arms give 0 differences; a hand-computed 3-image CIDEr-D example; CHAIR_i on synthetic captions | document frequencies over the wrong set |
| 12 | `decide.py` | §5.1–5.2 | a table of 32 synthetic row combinations covering every branch and order of §5.1 (ARTEFACT first; STYLE inside the floor rule; TEXT (by D or by Γ) before LIST (by R or by R_co) before UNRESOLVED (caption-level) before GATED; ties at 0.33 and 0.67; block 2 NOT RUN) and every study outcome | each threshold moved by 0.01; branch order swapped |
| 13 | `custody.py` | gate C0 | a planted position ≤ p_R, a planted C-CONF carve id and a planted owner id each STOP; it opens no file outside the committed list | any assert removed |

**Self-test count expected before the run:** at least 80 checks and at least 45 mutants killed, run from a writable copy with `python3 -I -B`. Any SKIP blocks the run.

---

## 9. What each outcome means for Paper C's text (W4)

The mechanism section is drafted in `SECTION_MECHANISM_draft_v2.md`. It stands with no C-GATE result.

**Prompt tail, named per backbone in every sentence below.** Qwen2.5-VL-7B and Aya-Vision-8B run with tail T1, which asks the model to state only what is visible. InternVL3-8B runs with tail T2, which omits that sentence. A GO that is carried only by T1 rows, that is, with Qwen2.5-VL and Aya-Vision GATED and InternVL3 not GATED, reads "**under an instruction to state only what is visible**", because the gate may be the instruction and not the mechanism of equation (1).

| outcome | text of the mechanism section | abstract / contributions |
|---|---|---|
| no GO by 6 December 2026, or no decision file by 14 December 2026 (default; CC-554 Q1) | post-hoc draft as is. Paper C goes out on 21 December with it, and C-GATE moves to the follow-up method paper | unchanged |
| **GO** | adds one paragraph and Table S44: "On n fresh development queries, a registered test found that [the GATED backbones, each with its tail] raise the probability of a shown object at a fixed position, in absolute probability, far more when the image supports it than when it does not (G_b = … [ … ]), with the text held fixed (foreign-image contrasts D_b = … [ … ] and Γ_b = … [ … ]) and with the kept content retained (R_b = … [ … ]; in shared captions R_co,b = … [ … ])." For a T1-only GO, add "under an instruction to state only what is visible". Then the S2 sentence (§4.5), the S8 form sentence and s_b (with the S9 wording). The S8 form sentence is one of three, fixed now: if S8 reads "multiplicative", "the log-scale boost of a substituted object equalled that of a native one (ψ_b = … [ … ]), as equation (1) states"; if S8 reads "additive-like", "relative to its own prior, a substituted object gained more than a native one (ψ_b = … [ … ]), so the gate acts through the image-conditioned prior and the form is not equation (1)"; otherwise "the log-scale form was not determined (ψ_b = … [ … ])". The label "development, non-confirmatory" stays. Equation (1) is described as supported on development data, in probe probabilities, for those backbones and tails only where S8 reads "multiplicative"; elsewhere the GO licenses the absolute-probability gate and not equation (1). No GO sentence says that the model checks shown objects against the image | default: **no change**. The paper keeps development studies out of the abstract and contributions. A change is the investigator's decision |
| **KILL (MIXED)** | the section states that, in the probe probabilities, the absolute uptake of a shown object did not depend materially on visual support for those backbones (tails named; G_b's lower bound above 0.67 with both corrections). Where Γ_b's 95% lower bound is above 0, it adds "the image still changed the uptake ratio (Γ_b = … [ … ]), so the uptake is not image-blind; it is not the plain mixture either". Equation (1) is withdrawn and the mixture form is reported as the better description of the absolute uptake. The H1 leak is read as the main cost of retrieval | a limitation sentence on borrowed objects; no new contribution |
| **KILL (STYLE)** | the section states that, on fresh queries, shown objects did not raise their own probability, which conflicts with the τ_pair rows; reported as such, with no resolution claimed | no change; a limitation sentence |
| **INCONCLUSIVE** | rows printed in the supplement; the post-hoc wording stays, plus "a registered test of gating was inconclusive (Section S…)". A TEXT row adds "for [backbone, tail], the foreign-image control could not exclude that the preference for native over substituted objects is a preference of the language model that does not depend on the image (D_b = … [ … ], Γ_b = … [ … ])". A LIST row adds "for [backbone, tail], kept content also lost uptake when part of the list was swapped (R_b = … [ … ]; R_co,b = … [ … ]), so a list- or caption-level weight could not be excluded as the source of the small G". An UNRESOLVED (caption-level) row adds "for [backbone, tail], too few kept objects shared a shown caption with a swapped one to exclude a caption-level weight" | unchanged |
| **SUPPLY** | one sentence in the supplement: the test did not run, and why | unchanged |

In every case:
- no registered verdict of Paper C changes;
- no test-set wording changes;
- C-GATE rows never enter the abstract as a test result.

---

## 10. Disclosures fixed now

- **A second role for training images.** OpenViIC training images also hold Paper C's datastore role. This registration gives them a second role, as development queries and foreign images, beside that role, and it does not change it (as in the RELATION ledger request, `~/vsps_out/p_xrel/RELATION/LEDGER_LINE_REQUEST.md`).
- **This registration was written with knowledge of:**
  - every development row of Paper C, including the Table S43 rehearsal on OV-carve;
  - the DEPTH_BRIEF reading that motivates H-gate;
  - ruling CC-554 and its toy simulation.
- **Thresholds.** 0.33 and 0.67 were round planning values in round 1. Their basis is now the hybrid identity (§4.6), checked by simulation, not calibrated on data. R's 0.67 follows from H-list's G ≈ R.
- **The readout is a fixed slot.** P1 was written for this study. A result licenses statements about probe probabilities at that slot; captions are linked only through the greedy secondaries.
- **Prompt tails differ by backbone** (§3.1): T1 for Qwen2.5-VL and Aya-Vision, T2 for InternVL3. The configurations stay as registered for Paper C. A gate found only under T1 may be the instruction's effect (§9).
- **Supply is tight and not yet counted.** The rows after p_R are at most 5,925 − p_R. If p_C is near 2,050, that is about 1,800 rows before near-copy removal and eligibility. The candidate cap of 1,600 may therefore not bind, and SUPPLY (fewer than 600 eligible) is a real outcome. The construction prints the counts before any decode.
- **The queries are memory members** whose captions were shown to other images in every earlier stage, and they are not a held-out population. Results generalise to OpenViIC-style training images used as queries, not to a test set.
- **Near-copies of test images.** C-GATE reads no list of a test set. It relies on Paper C's memory filter, which therefore keeps the near-copy gap that Section S6.10.11 discloses for OV-carve. The paper states that gap again for C-GATE.
- **Gold comes from references only.** Its known bias pushes G upwards and D downwards, both against GATED (§2.3).
- **Literature.** The nearest published result, the certainty interplay of Deng et al. (CVPR 2025), is stated in §1.7 as already showing that image certainty modulates text uptake at the answer level.

## 11. Owed before the run

1. A judge's full read of this round-2 registration, and the ruling's blocks applied.
2. The ledger line of §2.4, granted and committed as `LEDGER_L<ruling>.md`.
3. **p_C:** the sha256 of C-CONF's `c_conf_carve.json`, as logged, and its repository copy. If its only copy lies under `.session_backup/machines/`, the one-judge custody ruling that CC-483 item 5(i) requires. The coordinator also states whether CC-483 item 5's reserved rows are still reserved; the default is that they are, and §2.2 step 2 applies.
4. The owners register `c_pvr_owners.json`, re-read at the new date, with every owner list of (iii) named by sha256.
   - **p_R is fixed by position (§2.2 step 2, ruling CC-558): p_R = p_C + ⌈1.10 · p_C⌉.** No pass of any kind runs over the rows that CC-483 item 5 reserved, so no custody ruling on them is needed. The reserve check of §2.2 step 2 uses C-GATE's own rows only.
5. `groups.tsv` (classifier groups), written and hashed before any list.
6. The sha256 of the pinned Vietnamese matcher, of the CIDEr-D and CHAIR kit and of the batch-size-1 runner, named from the committed tree; the role of `c_t1.py` confirmed.
7. The span-returning matcher extension, with its no-change check.
8. The code of §8, with at least 80 self-test checks and at least 45 mutants killed and no SKIP, run from a writable copy with `python3 -I -B`.
9. The committed lists of §2.2 step 9, after the CPU construction pass and before any decode.
10. The run document, with the card named and its freeze hash.

## 12. What the pilot does not decide

- Any test-set claim, or any change to a registered verdict of Paper C.
- The sign rule (DEPTH_BRIEF, Section 1(d)): it is not tested here.
- The derived selection or decoding method (DEPTH_BRIEF, Section 3).
- Whether free captions are gated in the same way as the probe slot, beyond what the greedy secondaries show.
- Other languages, model families or sizes.
- Whether borrowing is gated for relations, attributes or counts. Only object classes are tested.
