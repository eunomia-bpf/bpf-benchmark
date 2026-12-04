#!/bin/bash
R=/workspaces/kprog-raw/copyhelper/round6
while [ ! -f "$R/generate.rc" ]; do sleep 15; done
ulimit -v 6291456
cd /var/tmp/kprog-worktrees/kprog-copyhelper6
taskset -c 8-19 python3 kprog/verify/gen.py "$R/x86-pending.tsv" "$R/gen-x86" /var/tmp/kprog-tmp/copyhelper6-x86 2 < /dev/null
echo $? > "$R/generate-x86.rc"
