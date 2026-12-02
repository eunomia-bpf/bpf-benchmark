#!/bin/bash
set -euo pipefail
cd /workspaces/repository
: "${R:?raw directory required}"
mkdir -p "$R/verdicts"
git log -1 --format=%H -- kprog/verify > "$R/load-verify-commit.txt"
echo affected-load > "$R/phase"
REQ="$R/affected.tsv" INNER=/workspaces/kprog-raw/verify-baseline-20261202/inner CPUS=8-15 VCPUS=2 MEM=3G sh kprog/verify/run_guest.sh 2 "$R/gen" "$R/verdicts" > "$R/guest.log" 2>&1 < /dev/null
echo affected-complete > "$R/phase"
