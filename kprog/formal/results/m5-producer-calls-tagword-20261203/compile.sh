#!/bin/bash
set -u
D=/workspaces/repository/kprog/formal/results/m5-producer-calls-tagword-20261203
L=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean
stage=${1:?stage}
for name in X86ProducerPushCall X86ProducerSubCall; do
  out=/var/tmp/kprog-tmp/formal53/lean/KProgFormal/ClightRefinement/$name.olean
  [ ! -L "$out" ] || rm "$out"
  python3 "$D/run.py" "$name-$stage" "$L" -j2 -o "$out" "KProgFormal/ClightRefinement/$name.lean" < /dev/null
done

if [ "$stage" != baseline ]; then
  python3 "$D/run.py" "closure-$stage" "$L" -j2 "$D/PublicQueries.lean" < /dev/null
fi
