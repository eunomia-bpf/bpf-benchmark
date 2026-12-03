#!/bin/bash
set -e
D=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal38
python3 "$D/run.py" store-v2 /workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean -o /var/tmp/kprog-tmp/formal38/lean/KProgFormal/ClightRefinement/X86ProducerGhostStore.olean KProgFormal/ClightRefinement/X86ProducerGhostStore.lean < /dev/null
