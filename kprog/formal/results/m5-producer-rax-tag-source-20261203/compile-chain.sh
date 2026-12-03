#!/bin/bash
set -e
D=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal42
L=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean
O=/var/tmp/kprog-tmp/formal42/lean/KProgFormal/ClightRefinement
for N in X86ProducerGprLayout X86ProducerGprAddress X86ProducerGprStore X86ProducerRaxReturn; do
 python3 "$D/run.py" "$N-v2" "$L" -j2 -o "$O/$N.olean" "KProgFormal/ClightRefinement/$N.lean" < /dev/null
done
