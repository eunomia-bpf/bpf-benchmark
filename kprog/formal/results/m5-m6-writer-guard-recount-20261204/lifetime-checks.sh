#!/bin/bash
set -e
D=/workspaces/kprog-raw/formal77
for name in Arm64ProducerLifetime Arm64ProducerEntryView Arm64CiliumCallerInitializers; do
  bash "$D/build.sh" "$name" lake env lean -j1 "KProgFormal/ClightRefinement/$name.lean"
  [ "$(cat "$D/$name.exit")" = 0 ] || exit 1
done
