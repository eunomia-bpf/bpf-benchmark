#!/bin/bash
set -eu
R=/workspaces/kprog-raw/xcensus21
while [ ! -e "$R/generation.rc" ]; do sleep 15; done
python3 "$R/prepare.py" < /dev/null
python3 "$R/retain.py" < /dev/null
python3 "$R/load.py" < /dev/null
date -u +%FT%TZ > "$R/controller-end.txt"
