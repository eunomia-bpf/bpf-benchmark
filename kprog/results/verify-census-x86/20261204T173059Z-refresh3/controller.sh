#!/bin/bash
set -eu
R=/workspaces/kprog-raw/xcensus22
while true; do
 python3 "$R/materialize.py" < /dev/null
 python3 "$R/prepare.py" < /dev/null
 python3 "$R/load.py" < /dev/null
 if [ -e "$R/generation.rc" ]; then break; fi
 sleep 25
done
date -u +%FT%TZ > "$R/controller-end.txt"
