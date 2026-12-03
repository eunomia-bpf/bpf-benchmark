#!/bin/bash
set -e
D=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal30
LEAN=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean
for M in X86ProducerHeaderSource X86ProducerHeaderLocals; do
 python3 "$D/run.py" "$M" "$LEAN" -o "/var/tmp/kprog-tmp/formal30/lean/KProgFormal/ClightRefinement/$M.olean" "KProgFormal/ClightRefinement/$M.lean" < /dev/null
done
