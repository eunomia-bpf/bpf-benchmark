#!/bin/bash
set -eu
R=/workspaces/kprog-raw/xhelparg14
W=/var/tmp/kprog-worktrees/kprog-xhelparg14
cd "$W"
(ulimit -v 6000000; taskset -c 8-19 python3 kprog/verify/gen.py "$R/base/requests.tsv" "$R/base/gen" /var/tmp/kprog-tmp/xhelparg14/base 1) > "$R/base/generation.log" 2>&1
GEN_DIR="$R/base/gen" python3 "$R/compare.py" "$R/base/requests.tsv" base < /dev/null
if [ -s "$R/base-changed.tsv" ]; then
 REQ="$R/base-changed.tsv" MEM=3G VCPUS=2 CPUS=8-19 bash "$W/kprog/verify/run_guest.sh" 1 "$R/base/gen" "$R/base/verdicts" > "$R/base/guest.log" 2>&1
fi
date -u > "$R/base/done"
