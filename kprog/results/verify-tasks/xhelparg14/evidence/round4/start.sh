#!/bin/bash
set -eu
R=/workspaces/kprog-raw/xhelparg14
W=/var/tmp/kprog-worktrees/kprog-xhelparg14
cd "$W"
(ulimit -v 6000000; taskset -c 8-19 python3 kprog/verify/gen.py "$R/core.tsv" "$R/round4/gen" /var/tmp/kprog-tmp/xhelparg14/round4 2) > "$R/round4/generation.log" 2>&1
GEN_DIR="$R/round4/gen" python3 "$R/compare.py" "$R/core.tsv" round4 < /dev/null
REQ="$R/round4-changed.tsv" MEM=3G VCPUS=2 CPUS=8-19 bash "$W/kprog/verify/run_guest.sh" 1 "$R/round4/gen" "$R/round4/verdicts" > "$R/round4/guest.log" 2>&1
date -u > "$R/round4/done"
