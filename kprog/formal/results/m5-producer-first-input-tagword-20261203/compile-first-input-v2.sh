#!/bin/bash
set -e
D=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal41
L=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean
O=/var/tmp/kprog-tmp/formal41/lean/KProgFormal/ClightRefinement
python3 "$D/run.py" first-input-v2 "$L" -j2 -o "$O/X86ProducerFirstInput.olean" KProgFormal/ClightRefinement/X86ProducerFirstInput.lean < /dev/null
python3 "$D/run.py" first-input-prefix-v2 "$L" -j2 -o "$O/X86ProducerFirstInputPrefix.olean" KProgFormal/ClightRefinement/X86ProducerFirstInputPrefix.lean < /dev/null
