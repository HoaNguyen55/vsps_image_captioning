# Ledger lines L-542a and L-542b (CC-542 W4), entered 2026-11-29T12:03:11Z

Preconditions met: VinText terms read and recorded (VINTEXT_TERMS_2026-11-29.md, commit 9e062f6); the near-duplicate check against the ViTextVQA dev images run before these lines (VINTEXT_NEARDUP_VS_VITEXTVQA_DEV.tsv 358c84a8).

Check: difference hash (8 x 9 greyscale, 64 bits) of every VinText train and validation image (1,200 + 300; the official archive sha256 6469e51c..., folders train_images and test_image; the unseen test folder was never extracted) against every ViTextVQA dev image used by the pilot (1,520); a pair counts at Hamming distance <= 4. Result: 129 pairs, one to one (129 VinText images, 129 dev images), 111 at distance 0, 16 at 1, 1 at 2, 1 at 3; 97 from VinText train, 32 from VinText validation. So ViTextVQA dev contains VinText images.

- L-542a: VinText train (1,200 images) minus the 97 images listed in the check = 1,103 images: development data (training of MARK-PROBE's probe), role DEV-TRAIN, owner: tone pilot.
- L-542b: VinText validation (300 images) minus the 32 images listed = 268 images: development data (probe selection), role DEV-VAL, owner: tone pilot.
- The exclusion is fixed before any model output, by image identity only, and is disclosed with its count.
- VinText test (the unseen test folder) is used by no study in any role; ViTextVQA's provenance means its test split may also hold VinText test images: any later one-look use of ViTextVQA test must first run the same check against VinText test and report the overlap.
