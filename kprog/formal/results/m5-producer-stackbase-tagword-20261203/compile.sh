#!/bin/bash
set -eu
D=/workspaces/repository/kprog/formal/results/m5-producer-stackbase-tagword-20261203
L=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean
O=/var/tmp/kprog-tmp/formal49/lean/KProgFormal/ClightRefinement
for M in X86ProducerStackBaseSource X86ProducerStackBasePrefix; do
 if [ -L "$O/$M.olean" ]; then unlink "$O/$M.olean"; fi
 python3 "$D/run.py" "$M" "$L" -j2 -o "$O/$M.olean" "KProgFormal/ClightRefinement/$M.lean" < /dev/null
done
