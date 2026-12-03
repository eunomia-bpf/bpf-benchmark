#!/bin/bash
set -eu
D=/workspaces/repository/kprog/formal/results/m5-producer-stackbase-tagword-20261203
L=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean
python3 "$D/run.py" source-baseline-v2 "$L" -j2 KProgFormal/ClightRefinement/X86ProducerStackBaseSource.lean < /dev/null
