#!/bin/bash
set -e
D=/workspaces/kprog-raw/formal77
for name in X86RegisterWriteRspPartial X86RegisterWriteRspWritable X86RegisterWriteRspPrefix; do
  bash "$D/build.sh" "$name" lake env lean -j1 "KProgFormal/ClightRefinement/$name.lean"
  [ "$(cat "$D/$name.exit")" = 0 ] || exit 1
done
