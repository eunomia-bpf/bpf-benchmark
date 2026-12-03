#!/bin/bash
D=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal42
L=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean
O=/var/tmp/kprog-tmp/formal42/lean/KProgFormal/ClightRefinement
python3 "$D/run.py" input-return-v2 "$L" -j2 -o "$O/X86ProducerInputReturn.olean" KProgFormal/ClightRefinement/X86ProducerInputReturn.lean < /dev/null
