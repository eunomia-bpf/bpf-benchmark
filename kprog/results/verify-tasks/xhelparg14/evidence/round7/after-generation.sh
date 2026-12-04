#!/bin/bash
set -eu
R=/workspaces/kprog-raw/xhelparg14
while [ ! -e "$R/round7/generation.done" ]; do sleep 5; done
GEN_DIR="$R/round7/gen" python3 "$R/compare.py" "$R/all-requests.tsv" round7 < /dev/null
python3 "$R/round7/preflight.py" < /dev/null
date -u > "$R/round7/preflight.done"
