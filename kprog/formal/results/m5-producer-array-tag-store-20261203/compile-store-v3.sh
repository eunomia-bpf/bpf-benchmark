#!/bin/bash
set -eu
D=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal44
python3 "$D/run.py" store-v3 /workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean -j2 -o /var/tmp/kprog-tmp/formal44/lean/KProgFormal/ClightRefinement/X86ProducerGprStore.olean KProgFormal/ClightRefinement/X86ProducerGprStore.lean < /dev/null
