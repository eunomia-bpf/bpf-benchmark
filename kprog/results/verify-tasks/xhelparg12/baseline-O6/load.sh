#!/bin/bash
set -eu
R=/workspaces/kprog-raw/xhelparg12/baseline-O6
W=/var/tmp/kprog-worktrees/kprog-xhelparg12
git -C "$W" log -1 --format=%H -- kprog/verify > "$R/verify-commit.txt"
REQ="$R/requests.tsv" INNER=/workspaces/kprog-raw/verify-baseline-20261202/inner MEM=16G VCPUS=2 CPUS=8-19 bash "$W/kprog/verify/run_guest.sh" 1 /workspaces/kprog-raw/xhelparg8/round21/gen "$R/verdicts" > "$R/guest.log" 2>&1
date -u +%FT%TZ > "$R/done"
