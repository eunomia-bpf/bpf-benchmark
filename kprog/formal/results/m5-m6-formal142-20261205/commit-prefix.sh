#!/bin/bash
set -e
cd /workspaces/repository
for item in guardprefix:Arm64MemcpyTransferGuardPrefix sourceaddress:Arm64MemcpyTransferSourceAddress sourceprefix:Arm64MemcpyTransferSourcePrefix; do
 short=${item%%:*}
 module=${item#*:}
 bash /workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh formal142 /workspaces/kprog-raw/formal142/$short-message.txt kprog/formal/KProgFormal/ClightRefinement/$module.lean > /workspaces/kprog-raw/formal142/$short-commit.log 2>&1 < /dev/null || exit $?
done
