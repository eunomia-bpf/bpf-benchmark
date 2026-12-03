#!/bin/bash
set -e
D=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal31
LEAN=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean
for M in X86ProducerHeaderAddress X86ProducerHeaderTarget; do
 python3 "$D/run.py" "$M-v2" "$LEAN" -o "/var/tmp/kprog-tmp/formal31/lean/KProgFormal/ClightRefinement/$M.olean" "KProgFormal/ClightRefinement/$M.lean" < /dev/null
done
