#!/bin/bash
set -eu
R=/workspaces/kprog-raw/xhelparg14
W=/var/tmp/kprog-worktrees/kprog-xhelparg14
cd "$W"
(ulimit -v 6000000; taskset -c 8-19 python3 kprog/verify/gen.py "$R/core.tsv" "$R/round3/gen" /var/tmp/kprog-tmp/xhelparg14/round3 2) > "$R/round3/generation.log" 2>&1
GEN_DIR="$R/round3/gen" python3 "$R/compare.py" "$R/core.tsv" round3 < /dev/null
REQ="$R/round3-changed.tsv" MEM=3G VCPUS=2 CPUS=8-19 bash "$W/kprog/verify/run_guest.sh" 1 "$R/round3/gen" "$R/round3/verdicts" > "$R/round3/guest.log" 2>&1
date -u > "$R/round3/done"
