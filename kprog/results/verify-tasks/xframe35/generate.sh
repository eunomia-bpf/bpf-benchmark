#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xframe35 || exit 1
ulimit -v 6000000
taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/xframe31/pilots.tsv /workspaces/kprog-raw/xframe35/gen /var/tmp/kprog-tmp/xframe35 2 < /dev/null
status=$?
printf '%s\n' "$status" > /workspaces/kprog-raw/xframe35/generate.exit
exit "$status"
