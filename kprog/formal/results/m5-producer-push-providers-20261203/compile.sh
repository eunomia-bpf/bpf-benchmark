#!/bin/bash
set -eu
D=/workspaces/repository/kprog/formal/results/m5-producer-push-providers-20261203
L=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean
for M in X86ProducerPushTemporaries X86ProducerPushOperand; do
  python3 "$D/run.py" "$M-current" "$L" -j2 -o "/var/tmp/kprog-tmp/formal58/lean/KProgFormal/ClightRefinement/$M.olean" "KProgFormal/ClightRefinement/$M.lean" < /dev/null
done
