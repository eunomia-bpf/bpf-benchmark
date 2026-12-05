#!/bin/bash
mkdir -p /var/tmp/kprog-tmp/xframe70/generate
(ulimit -v 6291456; taskset -c 8-19 python3 /workspaces/kprog-raw/xframe70/generate.py)
status=$?
printf '%s\n' "$status" > /workspaces/kprog-raw/xframe70/generation.exit
date -u +%FT%TZ > /workspaces/kprog-raw/xframe70/generation.finished
exit "$status"
