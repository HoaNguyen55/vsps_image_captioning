#!/usr/bin/env bash
# TH T1-only self-tests + mutants. Synthetic fixtures only.
#   PY = a python with numpy (the O31 venv python; laptop: the venv run_tests.sh of the o31 tree names)
#   O31_TREE = the committed o31 tree (SHA256SUMS 952c9362...), VSPS_REPO = the repo snapshot it sha-checks.
set -euo pipefail
cd "$(dirname "$0")"
: "${PY:?set PY}" "${O31_TREE:?set O31_TREE}" "${VSPS_REPO:?set VSPS_REPO}"
export O31_TREE VSPS_REPO
sha256sum -c SHA256SUMS --quiet
(cd "$O31_TREE" && sha256sum -c SHA256SUMS --quiet && sha256sum -c PROTECTED_071c8dc.sha256 --quiet)
"$PY" -I -B test_th.py
"$PY" -I -B th_mutants.py
