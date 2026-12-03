#!/bin/bash
set -e
D=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal37
python3 "$D/run.py" Source-v2 /workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean -o /var/tmp/kprog-tmp/formal37/lean/KProgFormal/ClightRefinement/X86ProducerGhostSource.olean KProgFormal/ClightRefinement/X86ProducerGhostSource.lean < /dev/null
