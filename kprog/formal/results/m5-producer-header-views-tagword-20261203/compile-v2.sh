#!/bin/bash
set -e
D=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal35
LEAN=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean
python3 "$D/run.py" X86ProducerHeaderViews-v2 "$LEAN" -o /var/tmp/kprog-tmp/formal35/lean/KProgFormal/ClightRefinement/X86ProducerHeaderViews.olean KProgFormal/ClightRefinement/X86ProducerHeaderViews.lean < /dev/null
