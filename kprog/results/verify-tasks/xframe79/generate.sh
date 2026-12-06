#!/bin/bash
mkdir -p /var/tmp/kprog-tmp/xframe79/generate
(ulimit -v 6291456; taskset -c 8-19 python3 /workspaces/kprog-raw/xframe79/generate.py)
status=$?
printf '%s\n' "$status" > /workspaces/kprog-raw/xframe79/generation.exit
date -u +%FT%TZ > /workspaces/kprog-raw/xframe79/generation.finished
if [ "$status" = 0 ]; then
python3 /workspaces/kprog-raw/xframe79/after-generation.py
printf '%s\n' "$?" > /workspaces/kprog-raw/xframe79/measurement.exit
fi
