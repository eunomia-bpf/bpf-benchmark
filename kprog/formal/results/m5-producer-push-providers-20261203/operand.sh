#!/bin/bash
set -eu
D=/workspaces/repository/kprog/formal/results/m5-producer-push-providers-20261203
L=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean
python3 "$D/run.py" X86ProducerPushOperand-migrated "$L" -j2 -o /var/tmp/kprog-tmp/formal58/lean/KProgFormal/ClightRefinement/X86ProducerPushOperand.olean KProgFormal/ClightRefinement/X86ProducerPushOperand.lean < /dev/null
