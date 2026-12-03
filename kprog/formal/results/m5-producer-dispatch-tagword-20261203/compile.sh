#!/bin/bash
set -u
D=/workspaces/repository/kprog/formal/results/m5-producer-dispatch-tagword-20261203
L=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean
stage=${1:?stage}
for name in X86ProducerPushDispatch X86ProducerSubDispatch X86ProducerSubSetup X86ProducerSubPrefix; do
 out=/var/tmp/kprog-tmp/formal55/lean/KProgFormal/ClightRefinement/$name.olean
 [ ! -L "$out" ] || rm "$out"
 python3 "$D/run.py" "$name-$stage" "$L" -j2 -o "$out" "KProgFormal/ClightRefinement/$name.lean" < /dev/null
done
