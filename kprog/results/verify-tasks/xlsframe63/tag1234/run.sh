#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xlsframe63
(ulimit -v 6291456; taskset -c 8-11 python3 /workspaces/kprog-raw/xlsframe63/tag1234/generate.py)
rc=$?
if [ "$rc" = 0 ]; then
 python3 /workspaces/kprog-raw/xlsframe63/tag1234/load.py
 rc=$?
fi
printf '%s\n' "$rc" > /workspaces/kprog-raw/xlsframe63/tag1234/run.exit
