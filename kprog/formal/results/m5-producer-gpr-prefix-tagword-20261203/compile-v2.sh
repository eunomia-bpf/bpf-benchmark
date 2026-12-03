#!/bin/bash
set -eu
D=/workspaces/repository/kprog/formal/results/m5-producer-gpr-prefix-tagword-20261203
L=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean
O=/var/tmp/kprog-tmp/formal47/lean/KProgFormal/ClightRefinement
for M in X86ProducerGprSites X86ProducerGprEnter X86ProducerGprPair X86ProducerGprExecute X86ProducerGprStage X86ProducerGprChain X86ProducerGprPrefix; do
  if [ -L "$O/$M.olean" ]; then unlink "$O/$M.olean"; fi
  python3 "$D/run.py" "$M-v2" "$L" -j2 -o "$O/$M.olean" "KProgFormal/ClightRefinement/$M.lean" < /dev/null
done
