#!/bin/bash
set -eu
R=/workspaces/kprog-raw/xhelparg14
while [ ! -e "$R/round9/generation.done" ]; do sleep 5; done
GEN_DIR="$R/round9/gen" python3 "$R/compare.py" "$R/all-requests.tsv" round9 < /dev/null
python3 "$R/round9/preflight.py" < /dev/null
date -u > "$R/round9/preflight.done"
