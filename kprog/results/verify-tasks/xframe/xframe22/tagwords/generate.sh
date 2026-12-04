#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xframe || exit 1
ulimit -v 3900000
taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/xframe21/pilots.tsv /workspaces/kprog-raw/xframe21/gen /var/tmp/kprog-tmp/xframe21 1 < /dev/null
echo $? > /workspaces/kprog-raw/xframe21/generate.exit
