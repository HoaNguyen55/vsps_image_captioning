"""CC-545 W3 simulation: the coverage-only nulls of check 5 through score.row and decide.decide, many seeds.

    HF_HUB_OFFLINE=1 python3 -I -B tests/sim_cov_null.py SEEDS B > SIM_COV_NULL.txt

Each null repeats the Vietnamese mentions with an arm-specific propensity and the same hallucinated-to-real repeat
ratio in both arms (no cross-lingual advantage). Both decision rows get the same simulated row (as in the judge's
work/cov_null.py). For each null, image count and seed: the round-2 outcome, and the outcome of the round-1 rule (raw
c_H(vp) in K1 and G-b), obtained by putting the raw statistics in the adjusted slots of the same row.
"""
import os
import sys
import types
from collections import Counter
from pathlib import Path

for _name in ("torch", "transformers", "accelerate"):
    sys.modules[_name] = types.ModuleType(_name)
os.environ["HF_HUB_OFFLINE"] = "1"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from xling import decide, score  # noqa: E402
from test_xling import CHECK5_NULLS, null_mats  # noqa: E402


def raw_rule(r):
    pt = dict(r["point"], c_H_vp_adj=r["point"]["c_H_vp"], d_lang_adj=r["point"]["d_lang"], d_lang_min=r["point"]["d_lang"])
    return {"point": pt, "ci95": dict(r["ci95"], d_lang_adj=r["ci95"]["d_lang"], d_lang_min=r["ci95"]["d_lang"])}  # CC-547 B16


def main(seeds: int, b: int) -> int:
    print(f"seeds per cell {seeds}; bootstrap B {b}; base seed 20261128; K = 80 classes")
    bad = 0
    for k, q in enumerate(CHECK5_NULLS):
        for n in (2000, 3000):
            new, old, k1 = Counter(), Counter(), 0
            for s in range(seeds):
                r = score.row(null_mats(20261128 + 1000 * k + s, n, *q), b=b)
                d = decide.decide({"status": "SCORED", "rows": {"all": r, "filtered": r}})
                new[d["outcome"]] += 1
                k1 += any(x.startswith("K1") for x in d["kill_conditions"]["all"])
                rr = raw_rule(r)
                old[decide.decide({"status": "SCORED", "rows": {"all": rr, "filtered": rr}})["outcome"]] += 1
            bad += new["GO"]
            print(f"null qRen,qHen,qRvp,qHvp={q} images={n}: round 2 {dict(sorted(new.items()))} (K1 fired {k1}); "
                  f"round-1 rule {dict(sorted(old.items()))}")
    print(f"round-2 GO under the coverage-only nulls: {bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(int(sys.argv[1]), int(sys.argv[2])))
