#!/bin/bash
set -u
D=/workspaces/repository/kprog/formal/results/m5-producer-body-tagword-20261203
L=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean
mkdir -p /var/tmp/kprog-tmp/formal56/diagnostic
for name in X86ProducerHeaderReady X86ProducerSubResources; do
 python3 "$D/run.py" "$name-boundary" "$L" -j2 -o "/var/tmp/kprog-tmp/formal56/diagnostic/$name.olean" "KProgFormal/ClightRefinement/$name.lean" < /dev/null
done
