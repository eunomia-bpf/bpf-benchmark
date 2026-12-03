#!/bin/bash
R=/workspaces/kprog-raw/formal75
while [ ! -f "$R/lake5.exit" ]; do sleep 2; done
bash "$R/build.sh" globals lake build KProgFormal.ClightRefinement.Arm64GlobalMemory
[ "$(cat "$R/globals.exit")" = 0 ] || exit 1
bash "$R/build.sh" lake6 lake build
[ "$(cat "$R/lake6.exit")" = 0 ] || exit 1
bash "$R/build.sh" check6 make check
