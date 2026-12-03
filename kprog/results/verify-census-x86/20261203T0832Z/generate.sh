#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xcensus8
taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/xcensus8/requests.tsv /workspaces/kprog-raw/xcensus8/gen /var/tmp/kprog-tmp/xcensus8 6
rc=$?
echo "$rc" > /workspaces/kprog-raw/xcensus8/generation.rc
