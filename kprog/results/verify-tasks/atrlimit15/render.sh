#!/bin/bash
ulimit -v 4194304
cd /var/tmp/kprog-worktrees/kprog-atrlimit15
PYTHONDONTWRITEBYTECODE=1 taskset -c 8-19 python3 /workspaces/kprog-raw/atrlimit15/render.py < /dev/null
rc=$?
echo "$rc" > /workspaces/kprog-raw/atrlimit15/render.rc
exit "$rc"
