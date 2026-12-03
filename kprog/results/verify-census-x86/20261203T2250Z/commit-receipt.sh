#!/bin/bash
set -e
R=/workspaces/kprog-raw/xcensus14
exec 9>"$R/receipt.lock"
flock -x 9
D=kprog/results/verify-census-x86/20261203T2250Z
mkdir -p /workspaces/repository/$D
cp -a "$R/receipt/." /workspaces/repository/$D/
printf '%s\n' 'Record first loads and continuation of the x86 census refresh' > "$R/commit-message.txt"
mapfile -t paths < <(cd /workspaces/repository && printf '%s\n' "$D"/*)
bash /workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh xcensus14 "$R/commit-message.txt" "${paths[@]}"
