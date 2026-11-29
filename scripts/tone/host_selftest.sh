#!/usr/bin/env bash
# Tone pilot host self-test on M_TONE, before J0 (CPU only; loads no model).
#   bash tone/host_selftest.sh <venv python> <stage> <repo checkout> <run manifest> <absolute temporary folder>
set -euo pipefail
PY=$1 STAGE=$2 REPO=$3 MAN=$4
export TMPDIR=$5 HF_HUB_OFFLINE=1 TONE_STAGE=$2 VSPS_REPO=$3
HERE=$(cd "$(dirname "$0")" && pwd)
fail() { echo "HOST SELFTEST FAIL: $*"; exit 1; }
(cd "$HERE" && sha256sum -c --quiet SHA256SUMS) || fail "package SHA256SUMS"
[ "$("$PY" -m pip freeze | sha256sum | cut -c1-64)" = 685ffe2a0100ce2489cccd77313d366fb1dce4455871a9d82f65aa139fa85784 ] \
  || fail "pip freeze differs from venv-lb (H_LB 685ffe2a = requirements.txt)"
"$PY" -m pip check > /dev/null || fail "pip check"
[ -z "${HF_TOKEN:-}" ] || fail "HF_TOKEN is set (the token enters by stdin for the fetch step only)"
[ ! -e "${HF_HOME:-$HOME/.cache/huggingface}/token" ] || fail "a stored HF token file exists on this host"
N=$(nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits | wc -l)
M=$(nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits | head -1 | tr -d ' ')
[ "$N" = 1 ] && [ "$M" -ge 23000 ] || fail "need exactly one GPU with >= 24 GB (found $N, ${M} MiB)"
[ -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ] || fail "a process already uses the GPU (W5)"
"$PY" -I -B -c "import torch; assert torch.cuda.is_available(); print('GPU', torch.cuda.get_device_name(0), 'CUDA', torch.version.cuda)"
(cd "$STAGE" && sha256sum -c --quiet SHA256SUMS) || fail "staged inputs SHA256SUMS"
[ "$(sha256sum "$REPO/scripts/lb/decode_hf_vlm.py" | cut -c1-64)" = e2de18811e2ffeb61ed72cb2399d41123e9a8f6ccd73a5ec35f778dcbe2f5ac4 ] \
  || fail "decoder pin e2de1881"
[ "$(sha256sum "$REPO/manuscript/prereg/2026-10-19_b_n1_vi_leaderboard.json" | cut -c1-64)" = \
  9ff02dc259258de1add426abd02131f2122e3476a81f9a076066ed6d74906134 ] || fail "B-N1 registry pin 9ff02dc2"
"$PY" -I -B - "$STAGE" <<'PYEOF' || fail "staged images"
import hashlib, json, sys
from pathlib import Path
s = Path(sys.argv[1])
want = json.loads((s / "prereg_l1a/l1a_lists.json").read_text())["dev"]["image_sha256"]
have = {p.name for p in (s / "images").iterdir()}
bad = [f for f, h in want.items() if f not in have or hashlib.sha256((s / "images" / f).read_bytes()).hexdigest() != h]
if bad or have != set(want):
    raise SystemExit(f"{len(bad)} image(s) missing or changed; {len(have - set(want))} extra")
print("staged images", len(want), "ok")
PYEOF
"$PY" -I -B "$HERE/test_tone.py" > "$TMPDIR/tone_tests.txt" || fail "self-tests ($TMPDIR/tone_tests.txt)"
"$PY" -I -B "$HERE/mutants.py" > "$TMPDIR/tone_mutants.txt" || fail "mutants ($TMPDIR/tone_mutants.txt)"
"$PY" -I -B "$HERE/run.py" anchors --stage "$STAGE" || fail "anchors"
"$PY" -I -B "$HERE/run.py" jobs check-manifest --manifest "$MAN" || fail "run manifest slots"
tail -1 "$TMPDIR/tone_tests.txt"; tail -1 "$TMPDIR/tone_mutants.txt"
echo "HOST SELFTEST OK"
