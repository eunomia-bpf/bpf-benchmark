#!/bin/bash
R=/workspaces/kprog-raw/formal75
while [ ! -f "$R/downstream.exit" ]; do sleep 2; done
[ "$(cat "$R/downstream.exit")" = 0 ] || exit 1
bash "$R/build.sh" lake2 lake build
[ "$(cat "$R/lake2.exit")" = 0 ] || exit 1
bash "$R/build.sh" check2 make check
