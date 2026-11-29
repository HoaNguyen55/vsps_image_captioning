## Amendment A-551 (ruling CC-551, 2026-11-29, before any output of a scored job)

Amends PILOT_PREREG_TONE.md (sha256 284c6449202090f34ea3edfbdcdb132b4ce69a5d2c78f9b86b436ec260a873c5), which is
not changed; where the two differ, this amendment binds.

J0 of night 1 stopped at its own grid check (2026-11-29T16:58:56Z, 0.155 GPU-h): at F0 settings the loaded
InternVL3-8B processor gave 13 patches on the 3468 x 4624 image, where section 3 registers one 448 x 448 tile.
Reason, read from the pinned transformers 4.57.6 source: InternVLProcessor applies crop_to_patches True at call time
by its own defaults, over the snapshot's false; the B-N1 registry passes no call kwargs. The stored L1-a I8 pass
(l1a_internvl3_8b_img.preds.json) was therefore tiled (up to 12 tiles plus a thumbnail), not one tile; the words
"as at L1-a" in section 3 are wrong. The registered I8 setting is kept and enforced instead:

1. Every I8 decode at F0 settings passes crop_to_patches false at call time (one 448 x 448 tile). H1 passes
   crop_to_patches true and max_patches 12. D-HALF on I8 stays 224 x 224, then the same one-tile processor.
2. I8's first pass F0 is a fresh pass F0' on M_TONE (job J4', batch 2, L1-a's slices, same machine), run in night 1
   right after J0 and before the plan, whatever J0's I8 determinism check gives (that check becomes descriptive:
   a one-tile re-decode against the tiled file). If J4' of I8 stops (cap, out of memory, failed smoke), I8's arms
   are NOT_ASSESSABLE by the registered rules. The stored L1-a I8 pass is not used in any I8 role; it is reported as
   a tiled pass.
3. Every I8 quantity that section 1, 3, 5, 6 or 7 took from the stored I8 answers is computed from F0' by the same
   rule and reported: the floor EM (57.9% above), the eligible count (3,863), the 6.2 read population (3,248), the
   H1 item count (about 2,820), the downscaled-only ceiling (4.93) and T-F5's I8 range (0.74-2.76), which becomes
   that ceiling x 0.15 to that ceiling x 0.56 (the registered pi x phi bounds). Size-only numbers (S0g's 72.9%,
   T-F4's 1,240 questions, the information factor) are unchanged: they already describe one tile.
4. The step-0 counts Q14 c-share 0.219, S0c 0.066, S0d 7.22 and the I8 first-pass EM 57.9% describe the tiled L1-a
   pass and are reported as such; they motivate the line and decide nothing.
5. Outcome reading (ii) of section 1 reads "a pixel-budget effect of downscaled (Q7, Q3) and single-tile (I8, F0')
   inputs".
6. A one-tile I8 has not been observed: if F0' falls below the 20% floor or is not evaluable on D-HALF, the
   registered rules apply unchanged (I8 leaves the decision; KILL-F with fewer than 2 evaluable backbones is
   NEEDS-PI, never GO).
7. Nothing else changes: hypotheses, thresholds, margins, the 0.6 cut, seeds, sets, gates, caps and the drop order
   are as registered; the night order changes only by item 2. J0 is re-run in a fresh output folder, with the
   0.155 GPU-h of the stopped attempt counted against J0's cap and the night's 12.0 h.
