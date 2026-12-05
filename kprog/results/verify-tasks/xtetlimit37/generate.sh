#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xtetlimit37 || exit 2
date -u +%FT%TZ > /workspaces/kprog-raw/xtetlimit37/generation.start
git rev-parse HEAD > /workspaces/kprog-raw/xtetlimit37/source-commit.txt
(ulimit -v 6291456; taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/xtetlimit34/reuse/requests.tsv /workspaces/kprog-raw/xtetlimit37/gen /var/tmp/kprog-tmp/xtetlimit37 1 < /dev/null)
status=$?
echo "$status" > /workspaces/kprog-raw/xtetlimit37/generation.exit
date -u +%FT%TZ > /workspaces/kprog-raw/xtetlimit37/generation.end
exit "$status"
