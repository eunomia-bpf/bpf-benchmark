#!/bin/bash
set -eu
R=/workspaces/kprog-raw/xcensus19
while [ ! -e "$R/generation-all-end.txt" ]; do
 python3 "$R/prepare.py" < /dev/null
 python3 "$R/retain.py" < /dev/null
 sleep 30
done
python3 "$R/prepare.py" < /dev/null
python3 "$R/retain.py" < /dev/null
python3 "$R/load.py" < /dev/null
date -u +%FT%TZ > "$R/controller-end.txt"
