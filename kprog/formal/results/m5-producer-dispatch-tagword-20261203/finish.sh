#!/bin/bash
set -e
D=/workspaces/repository/kprog/formal/results/m5-producer-dispatch-tagword-20261203
L=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean
python3 "$D/run.py" X86ProducerSubSetup-migrated "$L" -j2 -o /var/tmp/kprog-tmp/formal55/lean/KProgFormal/ClightRefinement/X86ProducerSubSetup.olean KProgFormal/ClightRefinement/X86ProducerSubSetup.lean < /dev/null
python3 "$D/run.py" closure-migrated "$L" -j2 "$D/PublicQueries.lean" < /dev/null
