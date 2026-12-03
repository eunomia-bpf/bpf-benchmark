#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xcensus7
ulimit -v 6291456
taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/xcensus7/requests.tsv /workspaces/kprog-raw/xcensus7/gen /var/tmp/kprog-tmp/xcensus7 6
rc=$?
echo "$rc" > /workspaces/kprog-raw/xcensus7/generation.rc
