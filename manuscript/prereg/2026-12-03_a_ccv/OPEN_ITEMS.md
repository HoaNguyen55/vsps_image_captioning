# Open items: registration A-CCV (`2026-12-03_a_ccv`), 2026-12-03 (ruling CC-614)

The design's items O-1 to O-6 are ruled in PREREG Part I (R.3, R.5, R.8, R.10, R.11; Part II Section 13). Each item below carries a recommendation and the default that applies if no answer comes. Code, synthetic self-tests and the registration text are reversible and proceed.

## For the investigator

**Q-614a. May 9,000 restval images become Paper A development images? (R.4)** COCO Karpathy restval is listed as B4's unspent set in the 3-year portfolio (feature cache only; B4 has no registration). A-T3 (2,020 ids), MT4 (T2-2000) and VSPS-J M0 have already taken restval images, and B4 drops them. The CCV study would add 9,000; about 10,000 restval ids outside val2017 and outside every listed use would remain. No relation gold is read.
*Recommendation:* yes; B4, if ever registered, drops the CCV list as it drops M0's ids.
*Default:* yes. The walk does not start before the coordinator has put this question to him in the next report; a "no" before the walk stops this registration at G-list.

**Q-614b. Where are the 72,000 sampled captions kept after scoring? (R.11)**
*Recommendation:* on his PC disk when the PC is a host; otherwise on the laptop's ext4 home outside the repository (mode 600), with the tar sha256 in the run record; no upload.
*Default:* as recommended. A Drive copy (PI-1115w) only with his yes.

**Q-614c. Should a VALIDATED result ever become a numbered contribution? (R.10)**
*Recommendation:* no; it stays among the results, worded "validated on a known null for sampled captions".
*Default:* no.

## For team-lead

**G-1. G1 ruling.** Code under `scripts/a_ccv/` (`build_list.py`, `decode_ccv.py`, `score_ccv.py`, `test_ccv.py`, `SHA256SUMS`) and the T1–T18 records, one judge. T16 (b) runs on the laptop, ids only.
**G-2. List commit.** The walk record and the CCV list, one-judge read, before any decode (R.3.4).
**G-3. Hosts at licence time.** The investigator's PC if on and free; else two rentals at the PI-1126b spec; the host bundle and the laptop dry run of every host mode before renting (PI-1109g, PI-1115r).
**G-4. Ledger line.** After the list commit: one OPS line naming the CCV list, its sha256 and R.4.
**G-5. Custody slips to record.** The design author opened `c_pvr_owners.json` (owner entries and list-to-owner map, no id printed; DESIGN Section 0); CC-614 Section "What I checked" records the judge's own slips. Nothing from either is used in this registration.
