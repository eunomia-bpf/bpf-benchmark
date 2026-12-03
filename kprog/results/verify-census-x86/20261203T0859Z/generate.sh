#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xcensus10
ulimit -v 6291456
taskset -c 8-19 python3 -u kprog/verify/gen.py /workspaces/kprog-raw/xcensus10/requests.tsv /workspaces/kprog-raw/xcensus10/gen /var/tmp/kprog-tmp/xcensus10 6
rc=$?
echo "$rc" > /workspaces/kprog-raw/xcensus10/generation.rc
