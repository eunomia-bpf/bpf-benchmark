#!/bin/bash
mkdir -p /var/tmp/kprog-tmp/xframe108/generate
(ulimit -v 6291456; taskset -c 8-19 python3 /workspaces/kprog-raw/xframe108/generate.py)
status=$?
printf '%s\n' "$status" > /workspaces/kprog-raw/xframe108/generation.exit
date -u +%FT%TZ > /workspaces/kprog-raw/xframe108/generation.finished
