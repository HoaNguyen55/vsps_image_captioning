# T1_RESULT_NOTE: the registered read of T1, family TH (O31, Objective 3.1)

Written 2026-11-30 (stamps from date -u) by the judge of ruling CC-562, whose reader read th_t1.json once, at 2026-11-30T08:40:12Z, after part A of CC-562 (PART_A.txt, sha256 054941af12d432e1449891b6ac02c3da31ca57edb2a678dcdf4b0cd389609331) had been fixed. The reader read_t1.py (bd46012f) ran on the laptop, ext4, `python3 -I -B`, no ssh, no model; every fail-closed check passed (no MISMATCH). Disclosure: at 08:42Z the judge opened the file a second time for one field-limited check that printed only the largest word count of a class name (3), for the n-gram risk of the commit set; no number was viewed and nothing in this note comes from that open. This note gives numbers and labels only.

## 1. Labels (CC-562 A4)

- **A registered development test of a transfer account (family TH, KTVIC, development role).** T1 is a secondary, theory-testing quantity in family TH (ERRATUM_O31_TH). TH sits outside every registered family, gate and stop rule. It is controlled within TH only, it is not a test of the paper's hypotheses, and it confirms nothing.
- The data are in-sample KTVIC train: 3,752 records after 17 exclusions. The gold is caption gold: the classes of the 113-noun lexicon that the reference captions name.
- ψ is a stage ratio on caption-derived gold of KTVIC training records. It is not a retention, not a verifier accuracy, and not a measure on Vietnamese propositions (never-write row 18).
- ERRATUM_O31_TH was committed at 793b716 (2026-11-29T23:52:12Z), before P1 launched (2026-11-30T05:44Z). T1 therefore carries no fallback label.
- **Order disclosure:** the K0 result curve was read before the T1 code was written (CC-560 N2). The coder did not open the result note.
- The S1 row is descriptive only and uncorrected: its inputs existed before the erratum (TH-1 Disclosure).
- T2 and T3 are NOT ASSESSABLE (K0 FAIL, no G3 decode). They enter family TH with p = 1.

## 2. What T1 tests

TH-1 attaches T1 to Prop. 1 (1b) of the depth brief. At the trained operating point OP\*, the share of present-and-proposed classes that pass the verifier should be lower in the rare stratum than in the frequent stratum.

- For arm a and stratum g: ψ_a,g = Σ_i |V_ai ∩ G_i ∩ L_g| / Σ_i |P_ai ∩ G_i ∩ L_g|, where P is the pool at stage `all_props`, V is the set at stage `supported`, and G is the caption gold.
- The statistic is Δψ_a = ψ_a,freq − ψ_a,rare. The primary arm is S2 at OP\* (grid index 8, Vintern only, τ_acc 0.70, τ_rej 0.30). S1 is descriptive.
- The interval is a percentile 95 % bootstrap over records, with B = 10,000 and seed 20261130. The margin is 0.
- The reading is SUPPORTED iff the lower bound > 0, and REFUTED iff the upper bound < 0.

## 3. Result

**T1 (a = S2, OP\*): REFUTED.** The whole 95 % interval of Δψ_S2 lies below 0. At OP\*, the rare stratum's stage ratio is *higher* than the frequent stratum's. The prediction was a lower rare ratio, so this is the opposite sign, not a null.

| arm | role | stratum | classes | gold class occurrences | Σ\|V∩G\| | Σ\|P∩G\| | ψ |
|---|---|---|---|---|---|---|---|
| S2 (OP\*) | primary | frequent | 8 | 6,368 | 4,346 | 4,902 | 88.66 % |
| S2 (OP\*) | primary | mid | 17 | 4,095 | 2,192 | 2,513 | 87.23 % |
| S2 (OP\*) | primary | rare | 81 | 2,733 | 1,183 | 1,296 | 91.28 % |
| S1 | descriptive | frequent | 8 | 6,368 | 3,542 | 5,152 | 68.75 % |
| S1 | descriptive | mid | 17 | 4,095 | 1,638 | 2,513 | 65.18 % |
| S1 | descriptive | rare | 81 | 2,733 | 963 | 1,296 | 74.31 % |

| arm | Δψ = ψ_freq − ψ_rare | 95 % interval | undefined replicates | one-sided p (null Δψ ≤ 0) | Holm within TH |
|---|---|---|---|---|---|
| S2 (primary) | −2.62 pp | [−4.33, −0.86] pp | 0 of 10,000 | 0.9985 | 1.0 |
| S1 (descriptive) | −5.56 pp | [−8.22, −2.87] pp | 0 of 10,000 | – (descriptive, no p) | – |

- **Family TH:** T1 has p = 0.9985 and a Holm-adjusted p of 1.0 (= min(1, 3p)). T2 and T3 are NOT ASSESSABLE, with p = 1.
- **How to read the p:** the registered p tests the predicted direction only (null Δψ ≤ 0). It is near 1 because the data lie on the other side. The REFUTED reading rests on the registered interval rule alone. No reverse-direction p is computed, and REFUTED is not a family-controlled rejection of anything.
- **T1 floor:** Σ|P ∩ G ∩ L_rare| at S2 = 1,296, which is at least 200, so T1 is assessable. Both arms passed the reproduction check: the rebuilt store sha equals k0.json's sha and the sft.jsonl's sha.
- **Strata:** 106 classes have n_c ≥ 1. The strata come from training gold only, with edges at cumulative shares 0.50 and 0.80. The frequent stratum holds 48.3 % of the 13,196 gold class occurrences, and frequent plus mid hold 79.3 %. Class names are in th_t1.json and are not printed here.
- The full doubles are in t1_table.tsv.

## 4. Checks made before the read (CC-562 A2, all passed)

- **Shas:** the file sha is f9bf53f3…fd5e. The sidecar sha is 43c25fa6…, and its text was checked too.
- **Content:** no host, path or account string. The key set equals the writer's. The four fixed strings and the constants equal the committed driver's.
- **Gate identities:** k0 22517b19, 3,752 records and 17 exclusions, exclude 44bc8d25, the three table shas, the S1 store 965edc1c and the OP\* store aa7dc4fa with op [0.70, 0.30, Vintern].
- **Code:** the run-code tree SUMS is 952c9362. All 28 code_closure entries equal the same files in P1's staged tars (code e4727a32, repo bed10d1d). This was CC-561's stated falsifier, and it did not fire.
- **Arithmetic identities:** ψ = num/den exactly, and Δψ = ψ_freq − ψ_rare exactly. The floor and undefined-replicate rules hold. The reading follows from the interval and margin 0, and it equals the operator's status line. The p lies on the (1 + B) lattice and agrees with hi < 0. Holm was recomputed. The strata edges and order were rechecked from n_c.
- **records_sha256sum_sha256** c9ab77b71bb412ac308e5c9d4a58044c2773fdae09cdec58a597dcc24ad8ead7 has no laptop reference. It is reported, not verified.

## 5. What it means for the theory that motivated it (inside the licence)

- The directional prediction attached to Prop. 1 (1b) did not hold at OP\* on KTVIC train caption gold. Among present classes that the pool proposed, the rare stratum passed the verifier at a higher rate than the frequent stratum. This is the registered reading REFUTED.
- An account consistent with this reading (row 48): on this gold, at OP\*, the verifier stage does not SUPPORT a smaller share of present-and-proposed rare classes than of present-and-proposed frequent classes; the predicted rare-stratum deficit at this stage is not observed.
- The survival-ratio account (Prop. 2c′, the step at θ) and the plug-in and pull accounts (2b, 2c′) are **not tested**. T2 and T3 are NOT ASSESSABLE, and T1 says nothing about them in either direction.
- **The S1 row** (descriptive, uncorrected) has the same sign.
- Only the frequent stratum's pool differs between the arms (5,152 at S1 against 4,902 at S2). This agrees with TH-0's registered statement that person_uncap is applied per arm, after the statuses. No account of why is claimed.

## 6. What this does NOT show

- It does not show that the verifier favours rare names in general, or on any other grid point, family set, budget rule, gold or dataset. The result is one operating point, OP\*, of one registered grid, on in-sample KTVIC train caption gold.
- It is not a verifier accuracy, a retention or a precision. Caption gold is incomplete: a class that is present but not named in any reference is not in G. Gold incompleteness may differ by stratum, and that is not tested.
- Nothing about why is shown: verifier confidence, gold incompleteness and the person uncap are each untested.
- It says nothing about a student. No student was trained (K0 FAIL), and the registered claim of O31 was not tested.
- It says nothing about the survival ratio A_c, the step at θ, plug-in, or pull (T2 and T3 NOT ASSESSABLE).
- It is not support for, or evidence against, any registered hypothesis, verdict or gate (row 44), and it does not change the K0 FAIL.

## 7. Sha chain

| object | sha256 |
|---|---|
| th_t1.json (pulled, mode 444) | f9bf53f3990b83a5f6e4c184b49f4d3213ef3c2f26243b26bf06f00f7233fd5e |
| th_t1.json.sha256 (sidecar) | 43c25fa6909f20a5665f97034e407793d18293f93426695c3075f379d5044f3c |
| k0.json (input, identity) | 22517b190da56c6674678ea1c80e2776e2099e2d75d444fc215a3ab61edc506f |
| ERRATUM_O31_TH (commit 793b716) | f601a64e (as committed) |
| code scripts/o31_th (commit f5c1da9), SHA256SUMS | bb760cceeb479c30c7fa087e967d53abccf2937ab80acc75b3a81a93f9891d30 |
| read_t1.py | bd46012fb170dd624c652030dda91b0be51c5682b089b7fbdae336035b030c6a |
| closure_ref.tsv | 92fa6cdd16ccd87598b624e9b296ba6bdca43382a58826b5ff1535616de8054a |
| t1_table.tsv | 15d097401934e0f21da0506bba2d05b2b5564f5a98aa524d46aa5cdcaec72a8a |
| PART_A.txt (CC-562 part A, fixed before the open) | 054941af12d432e1449891b6ac02c3da31ca57edb2a678dcdf4b0cd389609331 |
| ruling CC-560 / CC-561 | ad3091e3 / 84c8efd4 |

The host run took place on 2026-11-30 from 08:30:07Z to 08:33:28Z, exited 0, and printed "T1 REFUTED". The host self-test passed 27 of 27 tests, and 52 of 52 mutants were killed. T1 adds no GPU-hour.
