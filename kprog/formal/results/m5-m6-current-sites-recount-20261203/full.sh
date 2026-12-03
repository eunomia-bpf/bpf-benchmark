#!/bin/bash
R=/workspaces/kprog-raw/formal75
while [ ! -f "$R/sites.exit" ]; do sleep 2; done
[ "$(cat "$R/sites.exit")" = 0 ] || exit 1
bash "$R/build.sh" lake lake build
[ "$(cat "$R/lake.exit")" = 0 ] || exit 1
bash "$R/build.sh" check make check
