#!/bin/bash
set -e
D=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal34
LEAN=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean
python3 "$D/run.py" X86ProducerHeaderInitialize-v1 "$LEAN" -o /var/tmp/kprog-tmp/formal34/lean/KProgFormal/ClightRefinement/X86ProducerHeaderInitialize.olean KProgFormal/ClightRefinement/X86ProducerHeaderInitialize.lean < /dev/null
