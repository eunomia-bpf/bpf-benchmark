#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-formal72 || exit 2
ulimit -v 6291456
taskset -c 16-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/formal72/requests-all.tsv /workspaces/kprog-raw/formal72/after /var/tmp/kprog-tmp/formal72/after 2
rc=$?; echo $rc > /workspaces/kprog-raw/formal72/after.exit
