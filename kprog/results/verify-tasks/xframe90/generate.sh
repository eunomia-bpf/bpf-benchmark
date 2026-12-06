#!/bin/bash
mkdir -p /var/tmp/kprog-tmp/xframe90/generate
(ulimit -v 6291456; timeout 1800s taskset -c 19 python3 /workspaces/kprog-raw/xframe90/generate.py)
status=$?
printf '%s\n' "$status" > /workspaces/kprog-raw/xframe90/generation.exit
date -u +%FT%TZ > /workspaces/kprog-raw/xframe90/generation.finished
if [ "$status" = 0 ]; then
python3 /workspaces/kprog-raw/xframe90/after-generation.py
printf '%s\n' "$?" > /workspaces/kprog-raw/xframe90/generated-measurement.exit
fi
