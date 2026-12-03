#!/bin/bash
set -eu
D=/workspaces/repository/kprog/formal/results/m5-producer-entry-tagword-20261203
L=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean
O=/var/tmp/kprog-tmp/formal51/lean/KProgFormal/ClightRefinement
for M in X86ProducerHeaderBound X86ProducerContextSetup; do
 python3 "$D/run.py" "$M" "$L" -j2 -o "$O/$M.olean" "KProgFormal/ClightRefinement/$M.lean" < /dev/null
done
