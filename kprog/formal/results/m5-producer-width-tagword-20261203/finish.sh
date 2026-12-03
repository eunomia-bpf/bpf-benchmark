#!/bin/bash
set -e
D=/workspaces/repository/kprog/formal/results/m5-producer-width-tagword-20261203
L=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean
python3 "$D/run.py" X86ProducerSubWidth-migrated "$L" -j2 -o /var/tmp/kprog-tmp/formal54/lean/KProgFormal/ClightRefinement/X86ProducerSubWidth.olean KProgFormal/ClightRefinement/X86ProducerSubWidth.lean < /dev/null
python3 "$D/run.py" closure-migrated "$L" -j2 "$D/PublicQueries.lean" < /dev/null
