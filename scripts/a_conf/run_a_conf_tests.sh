#!/usr/bin/env bash
# Host self-tests and mutants of scripts/a_conf (run doc A_CONFIRM_PILOT_RUN_DOC_2026-11-19_v2.md §4 step 3).
# Rented host only (PI-1111j); never on the laptop. Pattern of scripts/a_cert/a_cert_kappa_mutants.py.
# Usage: bash scripts/a_conf/run_a_conf_tests.sh W PY REC
#   W   work root (layout of the run repo), PY = venv python with numpy, REC = records folder (must not exist).
# The unmutated files run first and must pass. Each mutant replaces one target string (it must occur exactly once)
# and runs that file's own --selftest, executed with __file__ = the original path (so the pilot still loads the pinned,
# unmutated a_conf_trunc.py). KILLED = exit 3 (a named check failed); SURVIVED = exit 0; any other exit is ERROR (a crash
# is never a kill). Exit 0 only if both self-tests pass and every mutant is KILLED.
set -u
W=$(cd "${1:?work root}" && pwd) || exit 1
PY=${2:?venv python}
REC=${3:?records folder}
test -e "$REC" && { echo "FAULT: $REC exists"; exit 1; }
mkdir -p "$REC/mut" || exit 1
cd "$W" || exit 1
sha256sum -c scripts/a_conf/SHA256SUMS > "$REC/sums_check.txt" 2>&1 || { echo "FAULT: SHA256SUMS"; exit 1; }
{ "$PY" --version; "$PY" -I -c 'import numpy; print("numpy", numpy.__version__)'; } > "$REC/env.txt" 2>&1
env OMP_NUM_THREADS=1 nice -n 19 "$PY" -I -B - "$W" "$REC" <<'EOF' 2>&1 | tee "$REC/tests.log"
import hashlib, json, subprocess, sys
from pathlib import Path

W, REC = Path(sys.argv[1]), Path(sys.argv[2])
A = W / 'scripts/a_conf'
LOADER = ("import sys; src, orig = sys.argv[1:3]; sys.argv = [orig, '--selftest']; "
          "ns = {'__name__': '__main__', '__file__': orig}; "
          "exec(compile(open(src, encoding='utf-8').read(), orig, 'exec'), ns)")
TR, PI = 'a_conf_trunc.py', 'a_conf_pilot.py'
M = {  # name: (file, target, replacement)
    'T01_t2_keeps_floor_half': (TR, 's[math.ceil(len(s) / 2)]', 's[len(s) // 2]'),
    'T02_t1_keeps_last_piece': (TR, 'caption[:s[-1]].strip() if len(s) >= 2 else caption',
                                'caption.strip() if len(s) >= 2 else caption'),
    'T03_splitter_without_bang': (TR, 'PIECE = re.compile(r"[^.!?]+")', 'PIECE = re.compile(r"[^.?]+")'),
    'T04_plant_alphabetical_last': (TR, "out['u'][j] = unused[0]", "out['u'][j] = unused[-1]"),
    'T05_plant_tp_not_set': (TR, "out['tp'][j] = True", "out['tp'][j] = out['tp'][j]"),
    'T06_plant_groups_not_set': (TR, 'grp[j - flat] = True', 'grp[j - flat] = grp[j - flat]'),
    'T07_plant_last_wrong_class': (TR, 'j = wrong[0]', 'j = wrong[-1]'),
    'T08_plant_edits_input': (TR, "tp=list(row['tp'])", "tp=row['tp']"),
    'P01_m_ratio_bound_095': (PI, 'M_RATIO_MAX, RAW_MIN = 0.92, 1.0', 'M_RATIO_MAX, RAW_MIN = 0.95, 1.0'),
    'P02_raw_bound_strict': (PI, "res[t]['raw'] >= RAW_MIN", "res[t]['raw'] > RAW_MIN"),
    'P03_T2_before_T1': (PI, "ORDER = ('T1', 'T2')", "ORDER = ('T2', 'T1')"),
    'P04_plant_off': (PI, 'Xp = {i: tr.plant(X[i], gt[i]) for i in ids}', 'Xp = X'),
    'P05_orientation_swapped': (PI, 'first, second = c1, c2', 'first, second = c2, c1'),
    'P06_boot_seed_1': (PI, 'N_BOOT, BOOT_SEED = 5000, 0', 'N_BOOT, BOOT_SEED = 5000, 1'),
    'P07_ci_stop_removed': (PI, 'if lo > 0 or hi < 0:', 'if False:'),
    'P08_ci_falls_through_to_T2': (
        PI, "return 'STOP', f'control biased on dev: the 95% interval of mcp under {pick} excludes 0', pick",
        "return ('T2' if pick == 'T1' else 'STOP'), 'fall-through', pick"),
    'P09_ci_endpoint_0_excludes': (PI, 'if lo > 0 or hi < 0:', 'if lo >= 0 or hi <= 0:'),
    'P10_gap_sign': (PI, "'gap': o['mcp_rand'] - o['mcp_pref']", "'gap': o['mcp_pref'] - o['mcp_rand']"),
    'P11_m_ratio_inverted': (PI, "a['mX'].sum() / a['mB'].sum()", "a['mB'].sum() / a['mX'].sum()"),
    'P12_overwrite_allowed': (PI, "open(path, 'x')", "open(path, 'w')"),
    'P13_share_counts_equal': (PI, "len(X[i]['u']) < len(F[i]['u'])", "len(X[i]['u']) <= len(F[i]['u'])"),
    'P14_admission_one_z': (PI, 'Z_SUM = 60000, 8000, 1.0, 3.699', 'Z_SUM = 60000, 8000, 1.0, 1.645'),
    'P15_sigma_allowance_1': (PI, 'SIGMA_FLOOR, SIGMA_ALLOW = 23.0, 1.25', 'SIGMA_FLOOR, SIGMA_ALLOW = 23.0, 1.0'),
}


def run(src, orig, tag):
    r = subprocess.run([sys.executable, '-I', '-B', '-c', LOADER, str(src), str(orig)], capture_output=True, text=True)
    log = r.stdout + r.stderr
    (REC / 'mut' / f'{tag}.log').write_text(log)
    last = log.strip().splitlines()[-1] if log.strip() else ''
    return r.returncode, log, last


ok = True
base = {}
for f in (TR, PI):
    rc, log, last = run(A / f, A / f, f'unmutated_{f}')
    base[f] = {'rc': rc, 'last_line': last}
    print(f'SELFTEST {f}: rc {rc} | {last}')
    ok &= rc == 0 and 'selftest ok' in log
if not ok:
    sys.exit('FAULT: an unmutated self-test did not pass; no mutant run')

res = {}
for name, (f, old, new) in M.items():
    text = (A / f).read_text(encoding='utf-8')
    if text.count(old) != 1:
        res[name] = {'file': f, 'status': f'BAD_TARGET ({text.count(old)})'}
        print(f'BAD_TARGET {name}')
        continue
    src = REC / 'mut' / f'{name}.py'
    src.write_text(text.replace(old, new), encoding='utf-8')
    rc, log, last = run(src, A / f, name)
    status = 'KILLED' if rc == 3 else 'SURVIVED' if rc == 0 else 'ERROR'
    res[name] = {'file': f, 'status': status, 'rc': rc, 'last_line': last}
    print(f'{status:8s} {name}: {last}')

killed = sum(v['status'] == 'KILLED' for v in res.values())
summary = {'sources_sha256': {f: hashlib.sha256((A / f).read_bytes()).hexdigest() for f in (TR, PI)},
           'unmutated': base, 'n': len(M), 'killed': killed, 'mutants': res}
(REC / 'mutants_result.json').write_text(json.dumps(summary, indent=1) + '\n')
print(f'{killed}/{len(M)} killed')
sys.exit(0 if killed == len(M) else 1)
EOF
rc=${PIPESTATUS[0]}
echo "tests rc $rc $(date -u +%FT%TZ)" >> "$REC/tests.log"
(cd "$REC" && find . -type f ! -name SHA256SUMS | sort | xargs sha256sum > SHA256SUMS)
exit "$rc"
