#!/bin/bash
set -e
D=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal42
L=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean
O=/var/tmp/kprog-tmp/formal42/lean/KProgFormal/ClightRefinement
python3 "$D/run.py" gpr-address-v3 "$L" -j2 -o "$O/X86ProducerGprAddress.olean" KProgFormal/ClightRefinement/X86ProducerGprAddress.lean < /dev/null
