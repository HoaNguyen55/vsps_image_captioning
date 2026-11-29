#!/bin/bash
# Offline self-test and own mutants (synthetic fakes only). Usage: bash run_tests.sh PYTHON TMPDIR
set -eu
cd "$(dirname "$0")"
export HF_HUB_OFFLINE=1 XLING_TMP="$2" REL_TMP="$2"
"$1" -I -B tests/test_relation.py
"$1" -I -B mutants.py "$2"
