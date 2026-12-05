#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xtetlimit40 || exit 2
date -u +%FT%TZ > /workspaces/kprog-raw/xtetlimit40/generation.start
git rev-parse HEAD > /workspaces/kprog-raw/xtetlimit40/source-commit.txt
(ulimit -v 6291456; taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/xtetlimit40/requests.tsv /workspaces/kprog-raw/xtetlimit40/gen /var/tmp/kprog-tmp/xtetlimit40 1 < /dev/null)
status=$?
echo "$status" > /workspaces/kprog-raw/xtetlimit40/generation.exit
date -u +%FT%TZ > /workspaces/kprog-raw/xtetlimit40/generation.end
exit "$status"
