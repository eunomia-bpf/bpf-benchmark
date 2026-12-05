#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xtetlimit15 || exit 2
(ulimit -v 6291456; taskset -c 8-19 python3 /workspaces/kprog-raw/xtetlimit15/generate.py < /dev/null)
printf '%s\n' "$?" > /workspaces/kprog-raw/xtetlimit15/gen.exit
