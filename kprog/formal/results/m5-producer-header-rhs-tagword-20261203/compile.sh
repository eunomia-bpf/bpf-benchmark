#!/bin/bash
set -e
D=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal32
LEAN=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean
python3 "$D/run.py" X86ProducerHeaderRhs-v1 "$LEAN" -o /var/tmp/kprog-tmp/formal32/lean/KProgFormal/ClightRefinement/X86ProducerHeaderRhs.olean KProgFormal/ClightRefinement/X86ProducerHeaderRhs.lean < /dev/null
