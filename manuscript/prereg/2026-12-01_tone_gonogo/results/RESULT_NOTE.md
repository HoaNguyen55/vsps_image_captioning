# TONE GO/NO-GO: result (registration 2e4568e, REG_GONOGO.md 96c9af8e; ruling CC-571; result read CC-589)

**Terminal state: DECIDED. Outcome: CLOSE.** The registered licence text, word for word (`run/decision.json`):

> The line closes. One descriptive sentence may be reported: on these synthetic stimuli, regrouping Qwen2.5-VL-7B's merger input by one patch row changes its net six-way tone accuracy by less than 0.05 (99% interval) at x-heights 8, 10 and 12 px. Nothing about real text, other sizes or other models.

It does not license (REG section 1): "grouping never matters"; anything about real text.

This is a development measurement on synthetic rendered stimuli, with one model (Qwen2.5-VL-7B-Instruct at revision cc594898). No dataset, no test set and no label was used.

| x-height (px) | A natural | A regrouped | A control | R [99% interval] | C [99% interval] | flip rate, regrouped | flip rate, control | state |
|---|---|---|---|---|---|---|---|---|
| 8 | 0.6806 | 0.6597 | 0.6798 | −0.0208 [−0.0347, −0.0077] | −0.0008 [−0.0077, +0.0054] | 0.0409 | 0.0131 | NULL_SIZE |
| 10 | 0.7670 | 0.7438 | 0.7685 | −0.0231 [−0.0386, −0.0085] | +0.0015 [−0.0054, +0.0093] | 0.0370 | 0.0100 | NULL_SIZE |
| 12 | 0.8472 | 0.8279 | 0.8465 | −0.0193 [−0.0363, −0.0039] | −0.0008 [−0.0062, +0.0046] | 0.0363 | 0.0054 | NULL_SIZE |

Each size has 1,296 images per condition. R is the accuracy under regrouping minus the natural accuracy, and C is the accuracy under the control minus the natural accuracy. The intervals are 99% percentile intervals of the family bootstrap (72 families, B = 10,000, seed 20261206). The registered margins are ±0.05 for R and 0.02 for C. The flip rates are descriptive and gate nothing. At x-height 12 the ink direction is mixed, so a net R near 0 can hide offsetting changes (REG section 2).

**The run.** One start (2026-12-01T14:45:44Z, prior state null, no resume), ended DONE at 18:34:54Z. meta.json a9ffa73f equals the sha logged at the start. Scoring mode "full", chosen by the registered smoke rule (cached against full score difference 0.1378 > 0.05 nats, no arg-max different). Wall time 3.82 h (smoke projection 3.80 h, stop line 5.70 h). `decide.py` 1cf2c967 ran once, at 18:35:21Z.

**The files.** `run/shards.jsonl` holds the 72 shard files of the run: line i (from 0), without its line feed, is shard_i.json byte for byte, and its sha256 is in `RECORD_SHA256.txt`, which lists every file of the returned folder. `recompute.py` (independent of `decide.py`; its input is the unpacked run folder) and its output `RECOMPUTE.json` belong to the result read CC-589.
