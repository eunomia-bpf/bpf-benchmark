#!/bin/bash
set -eu
R=/workspaces/kprog-raw/xhelparg14
W=/var/tmp/kprog-worktrees/kprog-xhelparg14
while [ ! -e "$R/generation.done" ]; do sleep 5; done
python3 "$R/compare.py" "$R/core.tsv" core < /dev/null
sha256sum /workspaces/kprog-raw/verify-separate-20261201/bin/verify-b /workspaces/repository/kprog/verify/{verify_guest.py,run_guest.sh,verify_b.cpp} > "$R/load-tools-before.sha256"
git -C "$W" log -1 --format=%H -- kprog/verify > "$R/verify-commit.txt"
if [ -s "$R/core-changed.tsv" ]; then
REQ="$R/core-changed.tsv" MEM=3G VCPUS=2 CPUS=8-19 bash "$W/kprog/verify/run_guest.sh" 1 "$R/gen" "$R/verdicts" > "$R/guest.log" 2>&1
fi
sha256sum /workspaces/kprog-raw/verify-separate-20261201/bin/verify-b /workspaces/repository/kprog/verify/{verify_guest.py,run_guest.sh,verify_b.cpp} > "$R/load-tools-after.sha256"
date -u > "$R/load.done"
