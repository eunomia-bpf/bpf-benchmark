#!/bin/bash
set -e
D=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal36
python3 "$D/run.py" X86ProducerHeaderComplete-v1 /workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean -o /var/tmp/kprog-tmp/formal36/lean/KProgFormal/ClightRefinement/X86ProducerHeaderComplete.olean KProgFormal/ClightRefinement/X86ProducerHeaderComplete.lean < /dev/null
