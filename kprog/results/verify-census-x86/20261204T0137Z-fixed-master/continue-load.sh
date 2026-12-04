#!/bin/bash
set -eu
R=/workspaces/kprog-raw/xcensus18
python3 "$R/load.py" < /dev/null
date -u +%FT%TZ > "$R/controller-end.txt"
