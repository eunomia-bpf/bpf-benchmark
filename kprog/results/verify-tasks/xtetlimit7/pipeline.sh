#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xtetlimit7 || exit 2
bash /workspaces/kprog-raw/xtetlimit7/generate.sh
rc=$(cat /workspaces/kprog-raw/xtetlimit7/gen.exit)
if [ "$rc" = 0 ]; then python3 /workspaces/kprog-raw/xtetlimit7/load.py < /dev/null; rc=$?; fi
printf '%s\n' "$rc" > /workspaces/kprog-raw/xtetlimit7/pipeline.exit
