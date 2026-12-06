#!/bin/bash
set -eu
cd /var/tmp/kprog-worktrees/kprog-xpair9
(ulimit -v 6291456; taskset -c 8-19 python3 /workspaces/kprog-raw/xpair9/generate.py < /dev/null)
