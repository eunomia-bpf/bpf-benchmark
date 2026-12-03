#!/bin/bash
set -eu
D=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal45
L=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean
python3 "$D/run.py" store-v2 "$L" -j2 -o /var/tmp/kprog-tmp/formal45/lean/KProgFormal/ClightRefinement/X86ProducerGprStore.olean KProgFormal/ClightRefinement/X86ProducerGprStore.lean < /dev/null
python3 "$D/run.py" rax "$L" -j2 -o /var/tmp/kprog-tmp/formal45/lean/KProgFormal/ClightRefinement/X86ProducerRaxReturn.olean KProgFormal/ClightRefinement/X86ProducerRaxReturn.lean < /dev/null
