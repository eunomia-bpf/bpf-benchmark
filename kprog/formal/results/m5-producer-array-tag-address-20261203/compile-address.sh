#!/bin/bash
set -e
D=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal43
python3 "$D/run.py" address-v4 /workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean -j2 -o /var/tmp/kprog-tmp/formal43/lean/KProgFormal/ClightRefinement/X86ProducerGprAddress.olean KProgFormal/ClightRefinement/X86ProducerGprAddress.lean < /dev/null
