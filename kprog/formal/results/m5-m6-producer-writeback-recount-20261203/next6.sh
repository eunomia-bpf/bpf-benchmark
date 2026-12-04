#!/bin/bash
R=/workspaces/kprog-raw/formal76
while [ ! -f "$R/lake.exit" ] || [ ! -f "$R/dependents.exit" ]; do sleep 2; done
[ "$(cat "$R/dependents.exit")" = 0 ] || exit 1
bash "$R/build.sh" lake2 lake build
[ "$(cat "$R/lake2.exit")" = 0 ] || exit 1
bash "$R/build.sh" check2 make check
