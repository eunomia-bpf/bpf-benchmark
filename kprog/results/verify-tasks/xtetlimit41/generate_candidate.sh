#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xtetlimit41 || exit 2
git rev-parse HEAD > /workspaces/kprog-raw/xtetlimit41/source-commit.txt
(ulimit -v 6291456; taskset -c 8-19 python3 /workspaces/kprog-raw/xtetlimit41/generate_candidate.py < /dev/null)
echo $? > /workspaces/kprog-raw/xtetlimit41/candidate.exit
