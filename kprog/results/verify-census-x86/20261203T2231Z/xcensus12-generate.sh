#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xcensus12
ulimit -v 4194304
taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/xcensus12/requests.tsv /workspaces/kprog-raw/xcensus12/gen /var/tmp/kprog-tmp/xcensus12 2
echo $? > /workspaces/kprog-raw/xcensus12/generation.rc
