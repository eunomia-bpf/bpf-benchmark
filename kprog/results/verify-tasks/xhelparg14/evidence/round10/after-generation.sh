#!/bin/bash
set -eu
R=/workspaces/kprog-raw/xhelparg14
while [ ! -e "$R/round10/generation.done" ]; do sleep 5; done
GEN_DIR="$R/round10/gen" python3 "$R/compare.py" "$R/round10/requests.tsv" round10 < /dev/null
python3 "$R/round10/preflight.py" < /dev/null
date -u > "$R/round10/preflight.done"
