#!/bin/bash
mkdir -p /var/tmp/kprog-tmp/xframe84/generate
(ulimit -v 6291456; timeout 3600s taskset -c 19 python3 /workspaces/kprog-raw/xframe84/generate.py)
status=$?
printf '%s\n' "$status" > /workspaces/kprog-raw/xframe84/generation.exit
date -u +%FT%TZ > /workspaces/kprog-raw/xframe84/generation.finished
if [ "$status" = 0 ]; then
python3 /workspaces/kprog-raw/xframe84/after-generation.py
printf '%s\n' "$?" > /workspaces/kprog-raw/xframe84/generated-measurement.exit
fi
