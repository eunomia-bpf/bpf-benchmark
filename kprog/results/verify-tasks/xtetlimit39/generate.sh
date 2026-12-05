#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xtetlimit39 || exit 2
date -u +%FT%TZ > /workspaces/kprog-raw/xtetlimit39/generation.start
git rev-parse HEAD > /workspaces/kprog-raw/xtetlimit39/source-commit.txt
(ulimit -v 6291456; taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/xtetlimit39/requests.tsv /workspaces/kprog-raw/xtetlimit39/gen /var/tmp/kprog-tmp/xtetlimit39 1 < /dev/null)
status=$?
echo "$status" > /workspaces/kprog-raw/xtetlimit39/generation.exit
date -u +%FT%TZ > /workspaces/kprog-raw/xtetlimit39/generation.end
exit "$status"
