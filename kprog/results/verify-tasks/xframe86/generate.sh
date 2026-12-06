#!/bin/bash
mkdir -p /var/tmp/kprog-tmp/xframe86/generate
(ulimit -v 6291456; timeout 3600s taskset -c 16 python3 /workspaces/kprog-raw/xframe86/generate.py)
status=$?
printf '%s\n' "$status" > /workspaces/kprog-raw/xframe86/generation.exit
date -u +%FT%TZ > /workspaces/kprog-raw/xframe86/generation.finished
if [ "$status" = 0 ]; then
python3 /workspaces/kprog-raw/xframe86/after-generation.py
printf '%s\n' "$?" > /workspaces/kprog-raw/xframe86/generated-measurement.exit
fi
