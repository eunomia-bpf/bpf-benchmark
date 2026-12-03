#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-formal72 || exit 1
ulimit -v 6291456
taskset -c 16-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/formal72/requests-extra.tsv /workspaces/kprog-raw/formal72/before /var/tmp/kprog-tmp/formal72/before-extra 2
rc=$?; echo $rc > /workspaces/kprog-raw/formal72/before-extra.exit
