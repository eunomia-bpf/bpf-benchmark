#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xlsframe66
(ulimit -v 6291456; taskset -c 8-11 python3 /workspaces/kprog-raw/xlsframe66/generate.py)
rc=$?
if [ "$rc" = 0 ]; then
 python3 /workspaces/kprog-raw/xlsframe59/frames.py /workspaces/kprog-raw/xlsframe66/word-tag.bpf.o > /workspaces/kprog-raw/xlsframe66/frames.json
 python3 /workspaces/kprog-raw/xlsframe66/load.py
 rc=$?
fi
printf '%s\n' "$rc" > /workspaces/kprog-raw/xlsframe66/run.exit
