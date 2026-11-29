#!/usr/bin/env bash
# Tone pilot: synthetic self-tests, mutants and the anchor check on the staged files.
#   PY=<python with numpy, pillow, torch, transformers> TONE_STAGE=<staged folder> VSPS_REPO=<repo checkout>
#   TMPDIR=<absolute temporary folder> bash tone/run_tests.sh
set -euo pipefail
cd "$(dirname "$0")"
: "${PY:?}" "${TONE_STAGE:?}" "${VSPS_REPO:?}" "${TMPDIR:?}"
export HF_HUB_OFFLINE=1 TONE_STAGE VSPS_REPO TMPDIR
sha256sum -c --quiet SHA256SUMS
"$PY" -I -B test_tone.py
"$PY" -I -B mutants.py
"$PY" -I -B run.py anchors --stage "$TONE_STAGE"
