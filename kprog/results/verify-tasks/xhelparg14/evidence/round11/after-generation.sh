#!/bin/bash
set -eu
R=/workspaces/kprog-raw/xhelparg14
while [ ! -e "$R/round11/generation.done" ]; do sleep 5; done
GEN_DIR="$R/round11/gen" python3 "$R/compare.py" "$R/round11/requests.tsv" round11 < /dev/null
python3 "$R/round11/preflight.py" < /dev/null
date -u > "$R/round11/preflight.done"
