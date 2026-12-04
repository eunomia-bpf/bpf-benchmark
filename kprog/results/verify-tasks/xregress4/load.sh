#!/bin/bash
set -eu
D=$1
cd /var/tmp/kprog-worktrees/kprog-xregress4
python3 /workspaces/kprog-raw/xregress4/prepare.py "$D" < /dev/null
if [ -s "$D/load.tsv" ]; then
 git rev-parse HEAD > "$D/verify-head-before.txt"
 git rev-parse HEAD:kprog/verify > "$D/verify-tree-before.txt"
 sha256sum /workspaces/kprog-raw/verify-separate-20261201/bin/verify-b /workspaces/repository/kprog/verify/verify_guest.py kprog/verify/run_guest.sh > "$D/verify-hashes-before.txt"
 REQ="$D/load.tsv" INNER="$D/inner" CPUS=8-11 VCPUS=4 MEM=16G bash kprog/verify/run_guest.sh 2 "$D/gen" "$D/verdicts"
 sha256sum /workspaces/kprog-raw/verify-separate-20261201/bin/verify-b /workspaces/repository/kprog/verify/verify_guest.py kprog/verify/run_guest.sh > "$D/verify-hashes-after.txt"
 python3 /workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py "$D"/verdicts/*.log.gz > "$D/vlog.tsv"
 python3 /workspaces/kprog-raw/xregress4/index-after.py "$D" < /dev/null
fi
date -u > "$D/load.done"
