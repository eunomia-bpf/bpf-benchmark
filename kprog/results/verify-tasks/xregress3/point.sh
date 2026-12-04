#!/bin/bash
set -eu
ulimit -v 6000000
cd /var/tmp/kprog-worktrees/kprog-xregress3
D=/workspaces/kprog-raw/xregress3/$1
mkdir -p "$D"
git rev-parse HEAD > "$D/head.txt"
git diff HEAD > "$D/source.patch"
taskset -c 8-19 python3 /workspaces/kprog-raw/xregress3/generate.py "$D" < /dev/null
date -u > "$D/done"
