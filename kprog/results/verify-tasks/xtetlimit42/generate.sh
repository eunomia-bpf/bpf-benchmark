#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xtetlimit42 || exit 2
git rev-parse HEAD > /workspaces/kprog-raw/xtetlimit42/source-commit.txt
(ulimit -v 6291456; taskset -c 8-19 python3 /workspaces/kprog-raw/xtetlimit42/generate.py < /dev/null)
echo $? > /workspaces/kprog-raw/xtetlimit42/generation.exit
