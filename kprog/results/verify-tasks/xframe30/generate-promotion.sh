#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xframe29 || exit 1
ulimit -v 6000000
taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/xframe29/pilots.tsv /workspaces/kprog-raw/xframe30/gen /var/tmp/kprog-tmp/xframe30 2 < /dev/null
printf '%s\n' "$?" > /workspaces/kprog-raw/xframe30/generate.exit
