#!/usr/bin/env python3
"""A-CONF development pilot on the K2 captions (prereg A_CONFIRM_PREREG_DRAFT_2026-11-19_v3.md §1.4; run doc
A_CONFIRM_PILOT_RUN_DOC_2026-11-19_v2.md). It picks the primary truncation T* (T1 or T2) or STOP by the rule fixed in
the prereg (CC-463 J3 B3), on development data only, and sets nothing else.

Orientation (prereg §2): X = T(seed-1 caption), B = seed-2 caption, X+ = a_conf_trunc.plant(X). Statistics come from
scripts/lvlm/score_k2_n9.py (load_e1, per_image_ext, pair_arrays, stats, summarize), imported unchanged by file path
after a sha256 check, with the E1 CHAIR matcher and gold it loads (e1_chair_count.load_gt). Bootstrap: 5,000 paired
resamples, numpy default_rng(0).integers(0, n, (5000, n)), the same rows for every statistic and both truncations.
Rule (on unrounded values): PRIMARY = T1 if its M ratio <= 0.92 and raw >= +1.0; else T2 if T2 meets both; else STOP.
Then STOP if the 95% interval of mcp under the chosen truncation excludes 0 (no fall-through to the other truncation).
Record only: planning sigma = max(23.0, 1.25 x sigma_mcp of the chosen truncation) and the prereg §7.8 admission chance
at n_test 60,000, carve 8,000, b = 0 and 0.30.

Usage (rented host, CPU; numpy in the venv of the run doc):
  python -I -B scripts/a_conf/a_conf_pilot.py --selftest [--root W]          exit 0 pass, 3 a failed check
  python -I -B scripts/a_conf/a_conf_pilot.py --root W --out W/out/a_conf_pilot.json
The output file is written once (a second run is refused); no caption, class list or per-image row is written or printed.
"""
import argparse
import hashlib
import importlib.util
import json
import math
import platform
import random
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve()
CODE = {  # path under the work root -> sha256
    'scripts/lvlm/score_k2_n9.py': 'b0f270c4db2758d0171970f9fd708c034081b3c8399d5b03855d75a1a8818aa6',
    'scripts/lvlm/e1_chair_count.py': '1e59ff12100b4d489f92b88045ef99bee1f8c36045e449c37e282504653213b4',
    'data/coco_probe/chair_synonyms.txt': 'b685537b36fe21b791c87151b96a991ceb582edff19f3da204dcc7a7905502f2',
    'manuscript/prereg/2026-10-18_n9_count_matched_leaderboard.json':
        '2b232bd3a9e6663a35f3a33da6a1a3f2b9e7530dec44a1d84b08521df0cb6381',
    'inputs/annotations_trainval2014.zip': '031296bbc80c45a1d1f76bf9a90ead27e94e99ec629208449507a4917a3bf009',
    'scripts/a_conf/a_conf_trunc.py': '60f51a91f5e59677dd304b3eeb964c8e8a3fd8507106f2ffffe016f20e012386',
}
RUNS = {  # K2 caption runs: seed 1 is C1 (shortened), seed 2 is C2 (comparator)
    'inputs/k2/k2_seed1.json': '2485ef58b865a7f824b2821f78dad6603a3418cee6f6e5f878e6587ab7716535',
    'inputs/k2/k2_seed2.json': 'ac320fe84f62bca22c6d3a9e319a1380a6e1dda618e87d0abd559f2980e17977',
}
N_K2 = 495
N_BOOT, BOOT_SEED = 5000, 0
M_RATIO_MAX, RAW_MIN = 0.92, 1.0
ORDER = ('T1', 'T2')
SIGMA_FLOOR, SIGMA_ALLOW = 23.0, 1.25
N_TEST_PLAN, N_CARVE, MARGIN, Z_SUM = 60000, 8000, 1.0, 3.699   # 3.699 = 1.645 + 2.054 (prereg §7.8)
LABEL = 'development record (K2 captions), post hoc to K2'
STATS = ('raw', 'mcp', 'sent', 'rand', 'gap', 'plant', 'trf')
SLOT_KEYS = {'n_img', 'pilot_script_sha256', 'trunc_sha256', 'primary_truncation', 'planning_sigma', 'admit_b0',
             'admit_b30'} | {f'{t}.{k}' for t in ('T1', 'T2') for k in (
                 'm_ratio', 'share_lowered', 'raw', 'raw_ci95', 'mcp', 'mcp_ci95', 'gap', 'plant', 'sigma_mcp')}
CLASSES = ('dog', 'cat', 'car', 'truck', 'boat', 'bird', 'horse', 'sheep', 'cow', 'train', 'bench', 'umbrella',
           'bottle', 'cup', 'bowl', 'banana', 'apple', 'pizza', 'cake', 'clock', 'vase', 'book', 'laptop', 'kite')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def check_pins(root, pins):
    bad = [rel for rel, want in pins.items() if not (root / rel).is_file() or sha(root / rel) != want]
    if bad:
        raise SystemExit('FAULT: missing or not the pinned sha256: ' + ', '.join(bad))


def load_by_path(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def modules(root):
    check_pins(root, CODE)
    sk = load_by_path(root / 'scripts/lvlm/score_k2_n9.py', 'score_k2_n9')
    tr = load_by_path(root / 'scripts/a_conf/a_conf_trunc.py', 'a_conf_trunc')
    sk.load_e1(root / 'inputs/annotations_trainval2014.zip')
    return sk, tr


def boot(n, n_boot):
    return np.random.default_rng(BOOT_SEED).integers(0, n, (n_boot, n))


def score(sk, tr, trunc, c1, c2, gt, ids, draws):
    first, second = c1, c2
    F = {i: sk.per_image_ext(first[i], gt[i]) for i in ids}
    X = {i: sk.per_image_ext(trunc(first[i]), gt[i]) for i in ids}
    B = {i: sk.per_image_ext(second[i], gt[i]) for i in ids}
    Xp = {i: tr.plant(X[i], gt[i]) for i in ids}
    a, ap = sk.pair_arrays(B, X, ids), sk.pair_arrays(B, Xp, ids)

    def one(s):
        o, op = sk.stats(a, s), sk.stats(ap, s)
        return {'raw': o['raw'], 'mcp': o['mcp_pref'], 'sent': o['mcp_sent'], 'rand': o['mcp_rand'],
                'gap': o['mcp_rand'] - o['mcp_pref'], 'plant': op['mcp_pref'] - o['mcp_pref'], 'trf': o['trf']}

    full = one(np.arange(len(ids)))
    reps = [one(s) for s in draws]
    mcp = np.array([r['mcp'] for r in reps], float)
    lo, hi = np.percentile(mcp, [2.5, 97.5])
    exact = dict(full, m_ratio=float(a['mX'].sum() / a['mB'].sum()),
                 share_lowered=float(np.mean([len(X[i]['u']) < len(F[i]['u']) for i in ids])),
                 n_not_prefix=int(sum(X[i]['u'] != F[i]['u'][:len(X[i]['u'])] for i in ids)),
                 mcp_lo=float(lo), mcp_hi=float(hi), sigma_mcp=float(np.std(mcp) * math.sqrt(len(ids))))
    return exact, {k: sk.summarize(full, reps, k) for k in STATS}


def decide(res):
    """res[T] = {'m_ratio', 'raw', 'mcp_lo', 'mcp_hi'}, unrounded. Returns (primary, stop_reason, chosen)."""
    pick = next((t for t in ORDER if res[t]['m_ratio'] <= M_RATIO_MAX and res[t]['raw'] >= RAW_MIN), None)
    if pick is None:
        return 'STOP', 'no truncation meets the M ratio and raw rule', None
    lo, hi = res[pick]['mcp_lo'], res[pick]['mcp_hi']
    if lo > 0 or hi < 0:
        return 'STOP', f'control biased on dev: the 95% interval of mcp under {pick} excludes 0', pick
    return pick, None, pick


def planning_sigma(sigma_mcp):
    return max(SIGMA_FLOOR, SIGMA_ALLOW * sigma_mcp)


def phi(x):
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def admission(sigma, b):
    """Prereg §7.8 normal approximation: P(|carve mcp| <= T), T = 1 - 3.699 sigma / sqrt(n_test), se = sigma / sqrt(8000)."""
    t = MARGIN - Z_SUM * sigma / math.sqrt(N_TEST_PLAN)
    se = sigma / math.sqrt(N_CARVE)
    return phi((t - b) / se) - phi((-t - b) / se)


def num(x, nd=3):
    return None if x is None or math.isnan(float(x)) else round(float(x), nd)


def slot_of(n, exact, summ, primary, plan, script_sha):
    """The PILOT SLOT values of prereg §1.4, by key (the coordinator adds the json path, its sha256 and the LOG id)."""
    slot = {'n_img': n, 'pilot_script_sha256': script_sha, 'trunc_sha256': CODE['scripts/a_conf/a_conf_trunc.py'],
            'primary_truncation': primary, 'planning_sigma': num(plan, 2),
            'admit_b0': None if plan is None else num(admission(plan, 0.0), 2),
            'admit_b30': None if plan is None else num(admission(plan, 0.30), 2)}
    for t in ('T1', 'T2'):
        e, s = exact[t], summ[t]
        slot.update({f'{t}.m_ratio': num(e['m_ratio']), f'{t}.share_lowered': num(e['share_lowered']),
                     f'{t}.raw': s['raw']['est'], f'{t}.raw_ci95': '{}, {}'.format(*s['raw']['ci95']),
                     f'{t}.mcp': s['mcp']['est'], f'{t}.mcp_ci95': '{}, {}'.format(*s['mcp']['ci95']),
                     f'{t}.gap': s['gap']['est'], f'{t}.plant': s['plant']['est'],
                     f'{t}.sigma_mcp': num(e['sigma_mcp'])})
    return slot


def write_once(path, rec):
    text = json.dumps(rec, indent=1, allow_nan=False) + '\n'
    try:
        with open(path, 'x') as f:
            f.write(text)
    except FileExistsError:
        raise SystemExit(f'FAULT: {path} exists; a second pilot run is refused') from None


def captions(path):
    return {p['image_id']: p['caption'] for p in json.loads(Path(path).read_text())['preds']}


def run(root, out_path):
    if out_path.exists():
        raise SystemExit(f'FAULT: {out_path} exists; a second pilot run is refused')
    check_pins(root, RUNS)
    sk, tr = modules(root)
    c1, c2 = (captions(root / rel) for rel in RUNS)
    gt, found = sk.e1.load_gt(set(c1) | set(c2))
    ids = sorted(set(c1) & set(c2) & found)
    if len(ids) != N_K2:
        raise SystemExit(f'FAULT: {len(ids)} images in both runs and the gold, not {N_K2}')
    draws = boot(len(ids), N_BOOT)
    exact, summ = {}, {}
    for t, fn in (('T1', tr.t1), ('T2', tr.t2)):
        exact[t], summ[t] = score(sk, tr, fn, c1, c2, gt, ids, draws)
    primary, reason, chosen = decide(exact)
    plan = None if chosen is None else planning_sigma(exact[chosen]['sigma_mcp'])
    script_sha = sha(HERE)
    rec = {'schema': 'vsps.a_conf.pilot.v1', 'label': LABEL,
           'registration': 'A_CONFIRM_PREREG_DRAFT_2026-11-19_v3.md §1.4 (rule of CC-463 J3 B3)',
           'script_sha256': script_sha, 'inputs_sha256': {**CODE, **RUNS},
           'python': platform.python_version(), 'numpy': np.__version__,
           'n_img': len(ids), 'n_boot': N_BOOT, 'boot_seed': BOOT_SEED,
           'orientation': 'X = T(seed-1 caption), B = seed-2 caption (K2 labels reversed)',
           'rule': {'m_ratio_max': M_RATIO_MAX, 'raw_min': RAW_MIN, 'order': list(ORDER),
                    'stop_if_mcp_ci95_excludes_0': True},
           'per_truncation': {t: {'summary': summ[t], 'm_ratio': num(exact[t]['m_ratio'], 4),
                                  'share_lowered': num(exact[t]['share_lowered'], 4),
                                  'n_not_prefix': exact[t]['n_not_prefix'], 'sigma_mcp': num(exact[t]['sigma_mcp']),
                                  'rule_inputs': {k: exact[t][k] for k in ('m_ratio', 'raw', 'mcp_lo', 'mcp_hi')}}
                              for t in exact},
           'primary_truncation': primary, 'stop_reason': reason, 'chosen_before_ci_check': chosen,
           'planning_sigma': num(plan, 2), 'record_only': ['planning_sigma', 'admit_b0', 'admit_b30'],
           'slot': slot_of(len(ids), exact, summ, primary, plan, script_sha)}
    rec['admit_b0'], rec['admit_b30'] = rec['slot']['admit_b0'], rec['slot']['admit_b30']
    write_once(out_path, rec)
    print(json.dumps(rec['slot'], indent=1))
    print(f'primary_truncation {primary}' + (f' ({reason})' if reason else ''))
    return 0


# ------------------------------------------------ selftest (synthetic rows only; no caption file is read)
def check(name, cond):
    if not cond:
        raise AssertionError(name)


def close(x, y, tol=1e-9):
    return abs(x - y) < tol


def synth_caption(rng, gold):
    """Exchangeable draw with salience ordering: position j names a gold class with probability 0.95 - 0.1 j."""
    g = rng.sample(sorted(gold), len(gold))
    ng = rng.sample(sorted(set(CLASSES) - gold), len(CLASSES) - len(gold))
    sizes = [rng.randint(1, 2) for _ in range(rng.randint(1, 4))]
    seq = [(g if rng.random() < 0.95 - 0.1 * j else ng).pop() for j in range(sum(sizes))]
    out, j = [], 0
    for k in sizes:
        out.append('A ' + ' and a '.join(seq[j:j + k]) + '.')
        j += k
    return ' '.join(out)


def synth(n, seed):
    rng = random.Random(seed)
    gt, c1, c2 = {}, {}, {}
    for i in range(n):
        gt[i] = set(rng.sample(CLASSES, 8))
        c1[i], c2[i] = synth_caption(rng, gt[i]), synth_caption(rng, gt[i])
    return gt, c1, c2


def selftest(root):
    sk, tr = modules(root)

    r = {'m_ratio': 0.80, 'raw': 3.0, 'mcp_lo': -0.5, 'mcp_hi': 0.5}
    check('rule_T1_at_both_bounds', decide({'T1': {'m_ratio': 0.92, 'raw': 1.0, 'mcp_lo': -0.5, 'mcp_hi': 0.5},
                                            'T2': r}) == ('T1', None, 'T1'))
    check('rule_T1_fails_m_ratio_T2_passes', decide({'T1': dict(r, m_ratio=0.93, raw=5.0), 'T2': r})[0] == 'T2')
    check('rule_T1_fails_raw_T2_passes', decide({'T1': dict(r, raw=0.99), 'T2': r})[0] == 'T2')
    both = decide({'T1': dict(r, m_ratio=0.95), 'T2': dict(r, raw=0.9)})
    check('rule_both_fail_stop', both == ('STOP', 'no truncation meets the M ratio and raw rule', None))
    biased = decide({'T1': dict(r, mcp_lo=0.01, mcp_hi=2.0), 'T2': r})
    check('rule_T1_ci_above_0_stop_no_fall_through', biased[0] == 'STOP' and biased[2] == 'T1')
    check('rule_T1_ci_below_0_stop', decide({'T1': dict(r, mcp_lo=-2.0, mcp_hi=-0.01), 'T2': r})[0] == 'STOP')
    check('rule_ci_lower_endpoint_0_covers', decide({'T1': dict(r, mcp_lo=0.0, mcp_hi=1.0), 'T2': r})[0] == 'T1')
    check('rule_ci_upper_endpoint_0_covers', decide({'T1': dict(r, mcp_lo=-1.0, mcp_hi=0.0), 'T2': r})[0] == 'T1')

    check('planning_sigma_floor', planning_sigma(10.0) == 23.0 and planning_sigma(20.0) == 25.0)
    for sig, b, want in ((23.0, 0.0, 0.989), (23.0, 0.30, 0.915), (28.7, 0.0, 0.923), (28.7, 0.30, 0.794)):
        check(f'admission_prereg_7_8_sigma{sig}_b{b}', close(admission(sig, b), want, 0.006))
    check('boot_seed_0', np.array_equal(boot(7, 4), np.random.default_rng(0).integers(0, 7, (4, 7))))

    gt = {1: {'dog', 'cat'}}
    c1, c2 = {1: 'A dog and a car. A bird.'}, {1: 'A cat. A truck and a boat.'}
    exact, summ = {}, {}
    for t, fn in (('T1', tr.t1), ('T2', tr.t2)):
        exact[t], summ[t] = score(sk, tr, fn, c1, c2, gt, [1], boot(1, 3))
        e = exact[t]
        check(f'hand_{t}_raw', close(e['raw'], 100 * (1 / 2 - 1 / 3)))
        check(f'hand_{t}_mcp', close(e['mcp'], 0.0))
        check(f'hand_{t}_sent', close(e['sent'], 0.0))
        check(f'hand_{t}_rand_gap', close(e['rand'], 100 * (1 - 2 / 3) / 2) and close(e['gap'], 100 * (1 - 2 / 3) / 2))
        check(f'hand_{t}_plant', close(e['plant'], 50.0))
        check(f'hand_{t}_m_ratio_share', close(e['m_ratio'], 2 / 3) and e['share_lowered'] == 1.0
              and e['n_not_prefix'] == 0)
    slot = slot_of(1, exact, summ, 'T1', planning_sigma(exact['T1']['sigma_mcp']), 'x')
    check('slot_keys_equal_prereg_placeholders', set(slot) == SLOT_KEYS and len(SLOT_KEYS) == 25)
    check('slot_values', slot['T1.raw'] == 16.667 and slot['T1.plant'] == 50.0 and slot['T1.raw_ci95'] == '16.667, 16.667')

    n = 40000
    gt, c1, c2 = synth(n, 20261119)
    e, _ = score(sk, tr, tr.t1, c1, c2, gt, list(range(n)), boot(n, 20))
    check('null_raw_rises', e['raw'] > 2.0)
    check('null_mcp_near_0', abs(e['mcp']) < 1.0)
    check('null_rand_above_mcp', e['gap'] > 0.0)
    check('null_plant_detected', e['plant'] > 1.0)
    check('null_share_lowered', close(e['share_lowered'], 0.75, 0.02) and close(e['m_ratio'], 0.70, 0.03))
    check('null_prefix', e['n_not_prefix'] == 0)

    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / 'x.json'
        write_once(p, {'a': 1})
        try:
            write_once(p, {'a': 2})
            refused = False
        except SystemExit:
            refused = True
        check('refuse_overwrite', refused and json.loads(p.read_text()) == {'a': 1})
    print('a_conf_pilot selftest ok')
    return 0


def main(argv):
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('--root', type=Path, default=HERE.parents[2])
    p.add_argument('--out', type=Path)
    p.add_argument('--selftest', action='store_true')
    a = p.parse_args(argv)
    root = a.root.resolve()
    if a.selftest:
        try:
            return selftest(root)
        except AssertionError as e:
            print(f'SELFTEST FAIL {e}')
            return 3
    if a.out is None:
        p.error('--out is required')
    return run(root, a.out)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
