#!/bin/bash
while kill -0 3576355 2>/dev/null; do sleep 5; done
bash /workspaces/kprog-raw/formal79/build.sh witness-core lake env lean /workspaces/kprog-raw/formal79/WitnessesCore.lean
bash /workspaces/kprog-raw/formal79/build.sh witness-sub lake env lean /workspaces/kprog-raw/formal79/WitnessSub.lean
bash /workspaces/kprog-raw/formal79/build.sh check2 make check
