#!/bin/bash
set -eu
D=/workspaces/repository/kprog/formal/results/m5-producer-resources-tagword-20261203
L=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean
python3 "$D/run.py" "X86ProducerPushResources-${1:?stage}" "$L" -j2 -o /var/tmp/kprog-tmp/formal57/lean/KProgFormal/ClightRefinement/X86ProducerPushResources.olean KProgFormal/ClightRefinement/X86ProducerPushResources.lean < /dev/null
