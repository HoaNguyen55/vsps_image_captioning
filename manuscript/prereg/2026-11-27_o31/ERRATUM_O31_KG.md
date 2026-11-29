# ERRATUM O31-KG to PREREG_DRAFT_O31_v3.md (5b33480b) and ERRATUM_O31_5.md (ababc533): the KTVIC gold of the registered rows, and the stop rule K1 when the S0-to-S1 recall gap is not positive

Written by ruling CC-538 (2026-11-29). It is committed before the t0 of G3's launch.json and before any G3 output exists.
It changes no hypothesis, threshold, margin, seed, set, grid, gate, estimand, statistic, family, cap or stop rule. It fixes two readings that the committed texts leave open, and it adds the disclosures that these readings need.

[COORDINATOR: state at commit, by record: G2 running (13 of 38 shards at 2026-11-29T06:33:47Z); P1 not run; no G3 folder, launch.json or output on the test computer or the laptop (read at 2026-11-29T06:47:57Z); ERRATUM_O31_8 (ruling CC-535) is committed in the same commit as this erratum; the scorer that reads these two readings has not run on any study file.]

## KG-1. The KTVIC gold of the registered rows and of K1

**Committed words.** PREREG §3.3 l.59: KTVIC test gold "caption-derived (5 refs, 113-noun CHAIR-vi lexicon)". PREREG §5 l.118-120: one gold per caption for the four counts, from which R, h, CHAIR_i, CHAIR_s, precision and F1 are computed. ERRATUM_O31_5 l.29: R_sup is a mean "over the 113-noun CHAIR-vi lexicon". ERRATUM_O31_5 l.57 and l.107: "the 113 nouns of the CHAIR-vi lexicon on reference-derived gold", "KTVIC rows use the 113-noun CHAIR-vi lexicon on references". ERRATUM_O31_5 l.106: K1 and every registered row keep the gold the registration gives them. ERRATUM_O31_6 l.141 and ERRATUM_O31_7 l.62 repeat the lexicon wording. No committed registration text names hypernyms.

**Readings considered.**
- (a) The plain union: the gold of an image is the union of the lexicon nouns that `rescap.chair.objects_in` finds in its references, and a caption's mentions are the lexicon nouns that `objects_in` finds in the caption.
- (b) The CHAIR-vi hypernym gold: `rescap.chair._gold_objects` (each reference noun mapped by `canonical` and closed upward under the hypernym table), with mentions mapped by `canonical`.

**Adopted: (a).**

**Registered text.** `For every row that PREREG_DRAFT_O31_v3 registers on KTVIC test 558 (the §5 rows, the §6.4 goals and the KTVIC rows of the §8 ablations, A-1 included), and for the KTVIC half of the stop rule K1, the gold of image i is G_i = the union, over the five references r of image i, of set(rescap.chair.objects_in(r)), and the mentions of a caption are M = set(rescap.chair.objects_in(caption)). Neither side is mapped by canonical and neither side receives hypernyms. The four counts of §5 and every quantity computed from them (R, h, CHAIR_i, CHAIR_s, precision, F1, ρ and D) use this one gold. The added KTVIC rows whose own text names the 113-noun lexicon on references (ERRATUM_O31_5 l.107, ERRATUM_O31_6 l.141, ERRATUM_O31_7 l.62) use the same gold and the same mentions. It is the gold of K0's funnel (scripts/o31/src/o31/gate.py, after scripts/recall_funnel.py 6313f1b2) and the exact-match gold of the R and P of FAIR's object table (scripts/object_prf.py).`

**Why (a).**
1. ERRATUM_O31_5 l.29 uses the same words as §3.3 and l.107 for K0's R_sup. The committed K0 code computes R_sup on the plain union of `objects_in` (gate.py l.3, l.35-36). In this registration, the words therefore name reading (a).
2. §5 defines one gold per caption for all four counts. Under (b) the denominator Σ|G| holds the hypernyms of every named noun. `objects_in` merges an adjacent hypernym into the specific noun ("người" followed by "phụ nữ" gives "phụ nữ"), so a caption that names the specific noun does not match the hypernym in the gold unless it also names the hypernym elsewhere. Recall under (b) therefore counts specificity against a caption. No committed text defines a recall of this kind.
3. A-1 (PREREG §8 l.184) regresses student R and h on the supervision R_sup and h_sup. Those are on the plain gold (ERRATUM_O31_5 l.216). ERRATUM_O31_5 l.219 forbids a ratio or slope across gold types, and under (a) the KTVIC side of A-1 stays on one gold. This is a supporting reason, not a decisive one: E-B3 uses its own macro R, and A-1's UIT-ViIC rows already cross gold types as l.219 states.

**Not decided by FAIR comparability.** FAIR's KTVIC numbers come from two scorers. Object recall 57.1 and 37.1, and so the goal 47.1, come from `scripts/object_prf.py`: plain union, exact match, mean over images. Hallucinated objects per caption 4.26 and 1.57 come from `rescap.chair.chair` through `scripts/abs_halluc.py`: hypernym gold. Neither reading reproduces both. §5's R is a ratio of sums, which neither FAIR scorer uses.

**Disclosures (registered text).**
- (i) `Under the KTVIC gold of ERRATUM_O31_KG KG-1, a mention that is false under rescap.chair.chair is false here too; the reverse does not hold (a vaguer noun, or one of the eight lexicon nouns that canonical maps to another noun, can be false here and correct under rescap.chair.chair). On the same caption, h here is therefore at least as large as the hallucinated-objects-per-caption value of FAIR's scorer. The §6.4 h goal (h_S2 ≤ 2.24, from FAIR's 1.57 and 4.26) is read on this h, the stricter of the two.`
- (ii) `Wherever an O31 KTVIC value of R or h stands beside a FAIR KTVIC value or a §6.4 goal, the paper states in one sentence that FAIR's recall (57.1, 37.1) is a mean over images on the plain lexicon gold, that FAIR's hallucinated objects per caption (4.26, 1.57) uses the CHAIR-vi hypernym gold, and that O31's R is a ratio of sums and O31's h uses the plain lexicon gold. Under ERRATUM_O31_KG KG-1, no O31 KTVIC value is called equal to, below or above a FAIR KTVIC value without this sentence.`
- (iii) `Before this pin, the ruling judge saw FAIR's published KTVIC values and one planning line with earlier development values (precision, recall, hallucinated objects per caption) of earlier systems on KTVIC test 558. The judge saw no O31 output. The reading follows the committed words, not those values.`

**Rows that share this gold (all on reading (a)):**
- the §5 KTVIC rows of S0, S1, S2 and the OP_mid student (G3), of the ablations A-2 to A-4 (G4) and of S3 (A-5);
- the §6.4 development goals;
- the KTVIC rows of A-1;
- the tier-1 KTVIC rows of E-B1 and E-B2, for their gold (for E-B1's mentions see "Not decided here" below);
- the KTVIC rows of O1 (ERRATUM_O31_6 l.141);
- the tier-1 KTVIC rows of ERRATUM_O31_7 l.62;
- the KTVIC half of K1.

**Unchanged:**
- K0 and the transfer ratio of E-B3, which already use the plain union (ERRATUM_O31_5 l.216-217; E-B3 keeps its macro R);
- every UIT-ViIC, tier-2 and tier-3 row, whose gold is COCO-2014 instances, or instances ∪ references where §3.3 registers that (ERRATUM_O31_1 E11; ERRATUM_O31_5 G-2).

**Not decided here.** ERRATUM_O31_5 E-B1 (a) (l.136) counts distinct COCO-80 classes, and E-B1 (b) (l.142) extracts the mentions of a cut caption with `extract.mentions` and `coco80_vi.json`, while l.144 applies the same j\* to the KTVIC test 558 rows. This erratum fixes the KTVIC gold only. It does not decide which extractor E-B1's KTVIC rows use for their mentions, and those rows are not computed before that point is ruled.

**Effect of reading (b), for the record.** Under (b), the KTVIC rows of the students would leave the gold of K0 and of E-B3. Their R would count hypernyms in its denominator, and h would forgive vaguer nouns and the eight canonical synonyms.

## KG-2. K1 on a set where R_S0 − R_S1 ≤ 0

**Committed words.** PREREG §9 l.196: K1 fires on "ρ < 0.30 on both KTVIC test and UIT-ViIC 231, **or** D's point estimate > 0 on both". ρ = (R_S2 − R_S1) / (R_S0 − R_S1) (§6.1 l.136). Where R_S0 − R_S1 ≤ 0, ρ is not a recovery of a recall loss: it is undefined at 0, and its sign is reversed below 0.

**Readings considered.**
- On such a set the ρ clause counts as met.
- On such a set the ρ clause counts as not met, so the ρ branch of K1 cannot fire.
- K1 is left open.

**Adopted: the ρ clause counts as met.**

**Why.**
- The committed convention for an undefined ratio puts it on the side against the claim. An undefined replicate "counts on the null side of every one-sided p-value" (ERRATUM_O31_1 E9, l.63). A replicate with R_S0 − R_S1 ≤ 0 is undefined for ρ (ERRATUM_O31_5 l.449).
- ERRATUM_O31_7 (l.24) resolved undefined triggers by the reading under which the rule fires at least as often. The adopted reading fires K1 at least as often as either other reading, so it cannot make K1 easier to pass.
- A set on which S1 lost no recall gives no evidence of recall recovery. K1 is a stop for the absence of that evidence.
- Leaving K1 open would need a decision after the G3 output exists, which the registration forbids.

**Registered text.** `In the stop rule K1 (PREREG §9), the ρ clause is evaluated on each set from the seed-42 point estimates. On a set where R_S0 − R_S1 ≤ 0, or where any of R_S0, R_S1 and R_S2 is undefined, ρ is undefined and the clause "ρ < 0.30" counts as met on that set. On a set where R_S0 − R_S1 > 0, ρ is computed as registered and compared with 0.30. K1 fires iff the clause is met on both sets, or D's point estimate is > 0 on both sets; otherwise K1 does not fire. The K1 record names each set on which ρ was undefined, with its R_S0 − R_S1, and, when K1 fires, which clause or clauses fired it. Nothing here changes H1, whose NOT_IDENTIFIED rule (R_S0 − R_S1 < 2.0, §6.1) applies at tier 2 and tier 3 as registered, or K1 on a set with 0 < R_S0 − R_S1 < 2.0, where ρ is computed as registered.`
