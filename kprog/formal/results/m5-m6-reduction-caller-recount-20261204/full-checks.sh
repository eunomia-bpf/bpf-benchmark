#!/bin/bash
while kill -0 3562217 2>/dev/null; do sleep 5; done
bash /workspaces/kprog-raw/formal79/build.sh lake lake build
bash /workspaces/kprog-raw/formal79/build.sh witnesses lake env lean /workspaces/kprog-raw/formal79/Query.lean
bash /workspaces/kprog-raw/formal79/build.sh check make check
