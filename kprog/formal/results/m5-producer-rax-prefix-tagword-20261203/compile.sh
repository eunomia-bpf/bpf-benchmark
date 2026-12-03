#!/bin/bash
set -eu
D=/workspaces/repository/kprog/formal/results/m5-producer-rax-prefix-tagword-20261203
L=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean
python3 "$D/run.py" rax-prefix-v2 "$L" -j2 -o /var/tmp/kprog-tmp/formal46/lean/KProgFormal/ClightRefinement/X86ProducerRaxPrefix.olean KProgFormal/ClightRefinement/X86ProducerRaxPrefix.lean < /dev/null
