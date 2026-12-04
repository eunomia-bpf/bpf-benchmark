#!/bin/bash
ulimit -v 6291456
cd /var/tmp/kprog-worktrees/kprog-copyhelper
taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/copyhelper/x86-requests.tsv /workspaces/kprog-raw/copyhelper/gen-x86 /var/tmp/kprog-tmp/copyhelper-x86 1 < /dev/null
printf '%s\n' "$?" > /workspaces/kprog-raw/copyhelper/generate-x86.rc
