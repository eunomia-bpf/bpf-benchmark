#!/bin/bash
set -eu
R=/workspaces/kprog-raw/xhelparg14
while [ ! -e "$R/generation.done" ]; do sleep 5; done
cd /var/tmp/kprog-worktrees/kprog-xhelparg14
ulimit -v 6000000
taskset -c 8-19 python3 kprog/verify/gen.py "$R/rest.tsv" "$R/gen" /var/tmp/kprog-tmp/xhelparg14/gen 2
date -u > "$R/rest-generation.done"
