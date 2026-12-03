#!/bin/bash
set -eu
D=/workspaces/repository/kprog/formal/results/m5-producer-ready-tagword-20261203
L=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean
python3 "$D/run.py" X86ProducerEntryReady "$L" -j2 -o /var/tmp/kprog-tmp/formal52/lean/KProgFormal/ClightRefinement/X86ProducerEntryReady.olean KProgFormal/ClightRefinement/X86ProducerEntryReady.lean < /dev/null
python3 "$D/run.py" closure "$L" -j2 "$D/PublicQueries.lean" < /dev/null
