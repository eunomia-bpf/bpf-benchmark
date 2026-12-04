#!/bin/bash
set -e
R=/workspaces/kprog-raw/xcensus14
exec 9>"$R/receipt.lock"
flock -x 9
D=kprog/results/verify-census-x86/20261203T2250Z
mkdir -p /workspaces/repository/$D
cp -a "$R/receipt/." /workspaces/repository/$D/
printf '%s\n' 'Record x86 census refresh continuation and pending first loads' > "$R/commit-message.txt"
mapfile -t paths < <(cd /workspaces/repository && git ls-files --cached --others --exclude-standard -- "$D")
bash /workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh xcensus15 "$R/commit-message.txt" "${paths[@]}"
