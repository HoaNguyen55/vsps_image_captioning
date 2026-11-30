# K0_RESULT_NOTE: the registered read of gate K0 (O31, Objective 3.1)

Written 2026-11-30T07:06:22Z to 07:20Z (stamps from date -u) by the single result reader, under ruling CC-560 ruling 2 (CONDITIONAL GO 88, IRREVERSIBLE); W1 closed by the coordinator (LOG OPS-1128gd) before the run. The reader ran once, on the laptop, ext4, `python3 -I -B`, no ssh, no model, at 2026-11-30T07:06Z; every fail-closed check of ruling 2 (c) held (no MISMATCH). Development record; not a claim; never a headline.

## 1. Labels (CC-560 ruling 2 (g))

- **K0, a registered pre-SFT design gate: FAIL by the registered rule R_sup(OP\*) >= 47.1.**
- The gate is in-sample on KTVIC train (3,752 records after 17 exclusions), on caption gold, at stage `sft_caption`. R_sup is a per-image mean of object recall and P_sup a ratio of sums (object precision), both in percentage points (ERRATUM_O31_4 E4-1). The mean is over the n = 3,681 images whose caption gold holds at least one lexicon object (gate.py: images with empty gold are skipped).
- K0 is not a claim and never a headline (PREREG §4.5; K6).
- **N6 disclosure:** the grid was written after the E1b sweep had been seen (PREREG §4.3). That sweep is on the pre-neutralization `supported` stage, not K0's `sft_caption` stage.
- Every one of the 30 points is shown below; infeasible points are marked; no infeasible point is called a pass or an operating point.
- Nothing here generalises beyond this grid (5 τ_acc × 3 τ_rej), these two family sets (Vintern only; Vintern + InternVL3), this budget rule (B_i = clip(⌈1.5 × n_SUPP_entities(i)⌉, 5, 15)) and this gold (KTVIC train caption references, 113-object lexicon).
- **ERRATUM_O31_7 E7-7:** the registered claim of PREREG §1 was not tested. Cause: the K0 FAIL (no S2 student was trained; G3 and everything after it are NOT RUN by rule, CC-560 ruling 1).

## 2. Sha chain (CC-560 ruling 2 (f))

| Object | sha256 |
|---|---|
| P1's k0.json (input, checked first by the reader) | 22517b190da56c6674678ea1c80e2776e2099e2d75d444fc215a3ab61edc506f |
| B64 check record (OPS-1128fz) | d742a2deef8aa8d6040050768270cfce40812968f8033a2fae36b0c1c5072660 |
| B90 P1 pull record (OPS-1128fz) | aaf5afd9a0d643eccbaf6cf7db61c6c818634f9cdb6e8c31d34847539092c8f7 |
| ERRATUM_O31_TH at commit 793b716 (committed before P1 launched) | f601a64e (as recorded in the commit; not recomputed by the reader) |
| read_k0.py (reader; W1, OPS-1128gd) | c36b7b2b82df3d844624d72a64e06d20ecca7dc37f1f7235e1452ba773f35d38 |
| k0_curve.tsv (written by the reader) | 0fe51a5316d6ddde0fda45838d0afa60cbe0db8df8edb3ae749975c9ae873c06 |
| k0_read.json (working file, outside the commit set) | a9f00d49152161c0971215c9927cdde15d65804782628a40b90044ec19419f5f |
| ruling CC-560 | ad3091e361be1557b60e6b6424f5d2d45464412912132d4a946921ec2f8a3c83 |

Inputs recorded inside k0.json (shas only): exclude list 44bc8d258f0a0448c8b73bbe0fad4870ad3adb53d02990ac089d0447ff96b17b; Vintern tables ffd2791721912683964145cc6954d1ada471495cb9ba9898eb928a073fb32cc8 and 1c04090e3f17f0c3e3edcde8e3c8e3d92850f251b0367988249f0efa9e6574b8; InternVL3 table e3ba5b0df1e2ab6f115c8065d5a8ca830b16abc2c2f893e08348021c2388acda.

## 3. The result against the registered thresholds

Numbers are rounded to two decimals here; k0_curve.tsv holds the IEEE-754 doubles the reader compared.

- **S1 store (OP_strict, FAIR's recorded verdicts, B = 9):** R_sup 40.10, P_sup 40.31 (7,282 rows, mean budget 9.0).
- **P_floor** = P_sup(S1) − 2.0 = **38.31**. 12 of the 30 points meet it (grid indices 6 to 14, Vintern only at τ_acc 0.70 to 0.90; and 27 to 29, Vintern + InternVL3 at τ_acc 0.90). The other 18 points are infeasible.
- **OP\*** (highest R_sup among the feasible points; ties to higher P_sup, then earlier grid point): grid index 8, Vintern only, τ_acc 0.70, τ_rej 0.30; **R_sup 46.25**, P_sup 38.54 (7,386 rows, mean budget 8.14).
- **Registered bar:** R_sup(OP\*) >= 47.1. **R_sup(OP\*) = 46.25 < 47.1: K0 FAILs.** The shortfall 47.1 − R_sup(OP\*) is **0.85** percentage points.
- **OP_mid** (nearest R_sup to the midpoint (R_sup(S1) + R_sup(OP\*)) / 2 = 43.18, over all 30 points): grid index 19, Vintern + InternVL3, τ_acc 0.60, τ_rej 0.20; R_sup 43.16, P_sup 36.55 (7,014 rows, mean budget 9.97). OP_mid is below P_floor; by ERRATUM_O31_1 E7 it is chosen over all 30 points whether or not they meet the floor. It is a registered dose-response point, not an operating point that passes anything.
- **Edge flag (ERRATUM_O31_4 E4-5): OP\* is at the edge of the grid** (τ_rej(OP\*) = 0.30, the largest τ_rej of the grid). Limitation: the best point may lie outside the grid. Under SC1 of CC-560 no point outside the grid is computed or proposed under this registration.
- **What the curve shows against the registered thresholds, stated plainly:** no point of the grid meets both R_sup >= 47.1 and P_sup >= P_floor. Two points have R_sup near or above 47.1: grid index 2 (R_sup 47.45, P_sup 37.26) and grid index 5 (R_sup 47.08, P_sup 38.05). Both are below P_floor, so under the registered rule neither is an operating point and neither is a pass.
- **E-B7 PR-0 (N1):** omitted. It is arithmetic about H2, and H2 never runs after the K0 FAIL.

## 4. All 30 points and the S1 row

| row | grid index | τ_acc | τ_rej | families | R_sup | P_sup | n | feasible (P_sup ≥ P_floor) | role | rows | mean budget | sft_sha256 (first 8) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S1 | - | - | - | - | 40.10 | 40.31 | 3681 | - | S1 (OP_strict, P_floor reference) | 7282 | 9.000 | 965edc1c |
| p00 | 0 | 0.50 | 0.10 | Vintern only | 43.44 | 37.15 | 3681 | **no (INFEASIBLE)** | - | - | - | f4928cc3 |
| p01 | 1 | 0.50 | 0.20 | Vintern only | 46.50 | 37.18 | 3681 | **no (INFEASIBLE)** | - | - | - | 02ef10bb |
| p02 | 2 | 0.50 | 0.30 | Vintern only | 47.45 | 37.26 | 3681 | **no (INFEASIBLE)** | - | - | - | 7768b2fa |
| p03 | 3 | 0.60 | 0.10 | Vintern only | 43.31 | 37.98 | 3681 | **no (INFEASIBLE)** | - | - | - | 86a91ab8 |
| p04 | 4 | 0.60 | 0.20 | Vintern only | 46.11 | 37.99 | 3681 | **no (INFEASIBLE)** | - | - | - | 4f4ca1a7 |
| p05 | 5 | 0.60 | 0.30 | Vintern only | 47.08 | 38.05 | 3681 | **no (INFEASIBLE)** | - | - | - | 1bcd0381 |
| p06 | 6 | 0.70 | 0.10 | Vintern only | 42.66 | 38.47 | 3681 | yes | - | - | - | df6255d5 |
| p07 | 7 | 0.70 | 0.20 | Vintern only | 45.49 | 38.53 | 3681 | yes | - | - | - | d53737be |
| p08 | 8 | 0.70 | 0.30 | Vintern only | 46.25 | 38.54 | 3681 | yes | OP* | 7386 | 8.144 | aa7dc4fa |
| p09 | 9 | 0.80 | 0.10 | Vintern only | 41.30 | 39.69 | 3681 | yes | - | - | - | 24dae73a |
| p10 | 10 | 0.80 | 0.20 | Vintern only | 43.79 | 39.71 | 3681 | yes | - | - | - | 74f783a0 |
| p11 | 11 | 0.80 | 0.30 | Vintern only | 44.49 | 39.75 | 3681 | yes | - | - | - | c4106ad2 |
| p12 | 12 | 0.90 | 0.10 | Vintern only | 39.56 | 41.26 | 3681 | yes | - | - | - | d7c54e48 |
| p13 | 13 | 0.90 | 0.20 | Vintern only | 41.45 | 41.32 | 3681 | yes | - | - | - | d6e7808a |
| p14 | 14 | 0.90 | 0.30 | Vintern only | 41.97 | 41.29 | 3681 | yes | - | - | - | dbce5c38 |
| p15 | 15 | 0.50 | 0.10 | Vintern + InternVL3 | 36.41 | 36.01 | 3681 | **no (INFEASIBLE)** | - | - | - | 0ee2baa6 |
| p16 | 16 | 0.50 | 0.20 | Vintern + InternVL3 | 43.29 | 36.13 | 3681 | **no (INFEASIBLE)** | - | - | - | b1baad43 |
| p17 | 17 | 0.50 | 0.30 | Vintern + InternVL3 | 46.87 | 36.22 | 3681 | **no (INFEASIBLE)** | - | - | - | 8e661d03 |
| p18 | 18 | 0.60 | 0.10 | Vintern + InternVL3 | 36.55 | 36.48 | 3681 | **no (INFEASIBLE)** | - | - | - | e0d13762 |
| p19 | 19 | 0.60 | 0.20 | Vintern + InternVL3 | 43.16 | 36.55 | 3681 | **no (INFEASIBLE)** | OP_mid | 7014 | 9.975 | 43d96ab6 |
| p20 | 20 | 0.60 | 0.30 | Vintern + InternVL3 | 46.74 | 36.67 | 3681 | **no (INFEASIBLE)** | - | - | - | c439f224 |
| p21 | 21 | 0.70 | 0.10 | Vintern + InternVL3 | 36.86 | 37.00 | 3681 | **no (INFEASIBLE)** | - | - | - | a9ed1c83 |
| p22 | 22 | 0.70 | 0.20 | Vintern + InternVL3 | 43.21 | 36.91 | 3681 | **no (INFEASIBLE)** | - | - | - | 9e6761e0 |
| p23 | 23 | 0.70 | 0.30 | Vintern + InternVL3 | 46.66 | 37.02 | 3681 | **no (INFEASIBLE)** | - | - | - | a3db26bb |
| p24 | 24 | 0.80 | 0.10 | Vintern + InternVL3 | 37.09 | 37.47 | 3681 | **no (INFEASIBLE)** | - | - | - | f62a0104 |
| p25 | 25 | 0.80 | 0.20 | Vintern + InternVL3 | 43.13 | 37.46 | 3681 | **no (INFEASIBLE)** | - | - | - | 82f3a897 |
| p26 | 26 | 0.80 | 0.30 | Vintern + InternVL3 | 46.32 | 37.48 | 3681 | **no (INFEASIBLE)** | - | - | - | 6560b47a |
| p27 | 27 | 0.90 | 0.10 | Vintern + InternVL3 | 37.59 | 38.55 | 3681 | yes | - | - | - | a0a3e3f7 |
| p28 | 28 | 0.90 | 0.20 | Vintern + InternVL3 | 42.92 | 38.35 | 3681 | yes | - | - | - | d241c026 |
| p29 | 29 | 0.90 | 0.30 | Vintern + InternVL3 | 45.88 | 38.36 | 3681 | yes | - | - | - | f6e25c96 |

`rows` and `mean budget` are reported for S1, OP\* and OP_mid only (PREREG §2, store size of each arm; CC-560 2 (d)). n is the number of images with non-empty caption gold. Full shas are in k0_curve.tsv.

## 5. Figure specification (CC-560 ruling 2 (h); drawn later from k0_curve.tsv only)

- x = P_sup, y = R_sup, both in percentage points.
- The 30 grid points; marker shape by family set (Vintern only: one shape; Vintern + InternVL3: another); infeasible points drawn hollow, feasible points filled.
- S1 marked separately (its own marker and label "S1 (OP_strict)").
- A vertical line at P_floor (38.31) labelled "P_floor = P_sup(S1) − 2.0".
- A horizontal line at 47.1 labelled "K0 bar (registered)".
- OP\* and OP_mid circled and labelled.
- No fitted curve, no connecting lines, no shading of a "pass" region.
- Caption carries: "K0, a registered pre-SFT design gate: FAIL by the registered rule R_sup(OP*) >= 47.1. In-sample on KTVIC train, caption gold; not a claim. The grid was written after the E1b sweep had been seen."

## 6. What this note does not say, and what follows

- It does not say that a verifier cannot raise supervision recall, or that 47.1 is unreachable; it reports one registered grid, two family sets, one budget rule and one gold.
- No new operating point, grid, threshold, family, budget constant or P_floor variant is computed or proposed (SC1). Stores, records and probe tables were not opened; the fields states, uncap and elapsed_s were not read or reported (CC-560 2 (e)).
- Next, by CC-560: the stop record K0_STOP_2026-11-30.md and the K0 log line are committed through the gatekeeper before or with this note (W3); this note and k0_curve.tsv are committed after the n-gram scan; TH's T1 runs only after its own code ruling and commit, on the test computer, CPU only (SC2). The T1 coder should not open this note before its code ruling (N2), and the T1 output discloses that this curve was read before the T1 code was written.
- The investigator's choice under Q5 is open; CC-560's recommendation is option A (close O31 at the gate and report; D2 not run).
