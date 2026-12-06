#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xtetlimit59 || exit 2
git rev-parse HEAD > /workspaces/kprog-raw/xtetlimit59/source-commit.txt
date -u +%FT%TZ > /workspaces/kprog-raw/xtetlimit59/generation-start.utc
(ulimit -v 6291456; taskset -c 8-19 python3 /workspaces/kprog-raw/xtetlimit59/generate.py < /dev/null)
echo $? > /workspaces/kprog-raw/xtetlimit59/generation.exit
date -u +%FT%TZ > /workspaces/kprog-raw/xtetlimit59/generation-end.utc
