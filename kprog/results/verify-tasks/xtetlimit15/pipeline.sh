#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xtetlimit15 || exit 2
bash /workspaces/kprog-raw/xtetlimit15/generate.sh
rc=$(cat /workspaces/kprog-raw/xtetlimit15/gen.exit)
if [ "$rc" = 0 ]; then python3 /workspaces/kprog-raw/xtetlimit15/load.py < /dev/null; rc=$?; fi
printf '%s\n' "$rc" > /workspaces/kprog-raw/xtetlimit15/pipeline.exit
