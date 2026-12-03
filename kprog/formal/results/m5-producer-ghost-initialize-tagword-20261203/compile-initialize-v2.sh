#!/bin/bash
set -e
D=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal39
python3 "$D/run.py" initialize-v2 /workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean -o /var/tmp/kprog-tmp/formal39/lean/KProgFormal/ClightRefinement/X86ProducerGhostInitialize.olean KProgFormal/ClightRefinement/X86ProducerGhostInitialize.lean < /dev/null
