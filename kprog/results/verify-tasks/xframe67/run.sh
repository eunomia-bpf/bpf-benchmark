#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xframe67 || exit 1
date -u +%FT%TZ > /workspaces/kprog-raw/xframe67/started
(ulimit -v 6291456; exec taskset -c 8-19 python3 /workspaces/kprog-raw/xframe67/generate.py) < /dev/null
rc=$?
printf '%s\n' "$rc" > /workspaces/kprog-raw/xframe67/generation.exit
date -u +%FT%TZ > /workspaces/kprog-raw/xframe67/finished
exit "$rc"
