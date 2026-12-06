#!/bin/bash
python3 /workspaces/kprog-raw/xframe103/load.py
rc=$?
printf '%s\n' "$rc" > /workspaces/kprog-raw/xframe103/load.exit
date -u +%FT%TZ > /workspaces/kprog-raw/xframe103/load.finished
exit "$rc"
