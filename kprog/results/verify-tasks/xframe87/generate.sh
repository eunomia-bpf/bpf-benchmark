#!/bin/bash
mkdir -p /var/tmp/kprog-tmp/xframe87/generate
(ulimit -v 6291456; timeout 1800s taskset -c 16 python3 /workspaces/kprog-raw/xframe87/generate.py)
status=$?
printf '%s\n' "$status" > /workspaces/kprog-raw/xframe87/generation.exit
date -u +%FT%TZ > /workspaces/kprog-raw/xframe87/generation.finished
if [ "$status" = 0 ]; then
python3 /workspaces/kprog-raw/xframe87/after-generation.py
printf '%s\n' "$?" > /workspaces/kprog-raw/xframe87/generated-measurement.exit
fi
