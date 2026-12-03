#!/bin/bash
set -e
D=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal29
cd /workspaces/repository/kprog/formal
LEAN=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean
for M in X86CallFrameClearWord X86CallFrameClear X86CallFrameComplete X86ProducerCacheAllocation; do
  python3 "$D/run.py" "$M-v2" "$LEAN" -o "/var/tmp/kprog-tmp/formal29/lean/KProgFormal/ClightRefinement/$M.olean" "KProgFormal/ClightRefinement/$M.lean" < /dev/null
done
