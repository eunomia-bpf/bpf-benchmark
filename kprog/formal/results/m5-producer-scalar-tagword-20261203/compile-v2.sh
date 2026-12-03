#!/bin/bash
set -eu
D=/workspaces/repository/kprog/formal/results/m5-producer-scalar-tagword-20261203
L=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean
O=/var/tmp/kprog-tmp/formal48/lean/KProgFormal/ClightRefinement
for M in X86ProducerScalarSource X86ProducerScalarStore X86ProducerScalarValue X86ProducerScalarExecute X86ProducerScalarStage X86ProducerScalarChain X86ProducerScalarInitialize X86ProducerScalarPrefix; do
 if [ -L "$O/$M.olean" ]; then unlink "$O/$M.olean"; fi
 python3 "$D/run.py" "$M-v2" "$L" -j2 -o "$O/$M.olean" "KProgFormal/ClightRefinement/$M.lean" < /dev/null
done
