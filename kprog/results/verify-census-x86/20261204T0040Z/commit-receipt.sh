#!/bin/bash
set -e
R=/workspaces/kprog-raw/xcensus16
exec 9>"$R/receipt.lock"
flock -x 9
D=kprog/results/verify-census-x86/20261204T0040Z
mkdir -p /workspaces/repository/$D
cp -a "$R/receipt/." /workspaces/repository/$D/
printf '%s\n' 'Record x86 request census with retained accepted provenance and first loads' > "$R/commit-message.txt"
mapfile -t paths < <(cd /workspaces/repository && git ls-files --cached --others --exclude-standard -- "$D")
bash /workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh xcensus16 "$R/commit-message.txt" "${paths[@]}"
