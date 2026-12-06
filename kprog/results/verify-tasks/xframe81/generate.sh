#!/bin/bash
mkdir -p /var/tmp/kprog-tmp/xframe81/generate
(ulimit -v 6291456; taskset -c 8-19 python3 /workspaces/kprog-raw/xframe81/generate.py)
status=$?
printf '%s\n' "$status" > /workspaces/kprog-raw/xframe81/generation.exit
date -u +%FT%TZ > /workspaces/kprog-raw/xframe81/generation.finished
if [ "$status" = 0 ]; then
python3 /workspaces/kprog-raw/xframe81/after-generation.py
printf '%s\n' "$?" > /workspaces/kprog-raw/xframe81/measurement.exit
fi
