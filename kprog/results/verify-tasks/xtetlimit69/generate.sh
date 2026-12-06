#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xtetlimit69 || exit 2
git rev-parse HEAD > /workspaces/kprog-raw/xtetlimit69/source-commit.txt
date -u +%FT%TZ > /workspaces/kprog-raw/xtetlimit69/generation-start.utc
(ulimit -v 6291456; taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/xtetlimit69/requests.tsv /workspaces/kprog-raw/xtetlimit69/gen /var/tmp/kprog-tmp/xtetlimit69/generate 1 < /dev/null)
echo $? > /workspaces/kprog-raw/xtetlimit69/generation.exit
date -u +%FT%TZ > /workspaces/kprog-raw/xtetlimit69/generation-end.utc
