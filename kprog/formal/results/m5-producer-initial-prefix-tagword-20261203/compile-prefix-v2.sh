#!/bin/bash
set -e
D=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal40
python3 "$D/run.py" initial-prefix-v2 /workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean -o /var/tmp/kprog-tmp/formal40/lean/KProgFormal/ClightRefinement/X86ProducerInitialPrefix.olean KProgFormal/ClightRefinement/X86ProducerInitialPrefix.lean < /dev/null
