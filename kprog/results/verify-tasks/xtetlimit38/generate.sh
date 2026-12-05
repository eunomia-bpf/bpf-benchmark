#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xtetlimit38 || exit 2
date -u +%FT%TZ > /workspaces/kprog-raw/xtetlimit38/generation.start
git rev-parse HEAD > /workspaces/kprog-raw/xtetlimit38/source-commit.txt
(ulimit -v 6291456; taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/xtetlimit38/requests.tsv /workspaces/kprog-raw/xtetlimit38/gen /var/tmp/kprog-tmp/xtetlimit38 1 < /dev/null)
status=$?
echo "$status" > /workspaces/kprog-raw/xtetlimit38/generation.exit
date -u +%FT%TZ > /workspaces/kprog-raw/xtetlimit38/generation.end
exit "$status"
