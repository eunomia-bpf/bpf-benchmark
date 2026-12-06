#!/bin/bash
mkdir -p /var/tmp/kprog-tmp/xframe85/generate
(ulimit -v 6291456; timeout 3600s taskset -c 19 python3 /workspaces/kprog-raw/xframe85/generate.py)
status=$?
printf '%s\n' "$status" > /workspaces/kprog-raw/xframe85/generation.exit
date -u +%FT%TZ > /workspaces/kprog-raw/xframe85/generation.finished
if [ "$status" = 0 ]; then
python3 /workspaces/kprog-raw/xframe85/after-generation.py
printf '%s\n' "$?" > /workspaces/kprog-raw/xframe85/generated-measurement.exit
fi
