#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xframe32 || exit 1
ulimit -v 6000000
taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/xframe31/xframe32/pilots.tsv /workspaces/kprog-raw/xframe31/xframe32/gen /var/tmp/kprog-tmp/xframe32 2 < /dev/null
status=$?
printf '%s\n' "$status" > /workspaces/kprog-raw/xframe31/xframe32/generate.exit
[ "$status" = 0 ] || exit "$status"
exec python3 /workspaces/kprog-raw/xframe31/xframe32/load-pilots.py
