#!/bin/bash
while ! test -f /workspaces/kprog-raw/formal88/make-full.json; do sleep 5; done
bash /workspaces/kprog-raw/formal88/build.sh lake-second lake build
bash /workspaces/kprog-raw/formal88/build.sh make-second make check
