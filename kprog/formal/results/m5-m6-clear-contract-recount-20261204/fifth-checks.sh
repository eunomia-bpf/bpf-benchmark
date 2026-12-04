#!/bin/bash
D=/workspaces/kprog-raw/formal78
bash "$D/build.sh" lake5 lake build
bash "$D/build.sh" witnesses2 lake env lean "$D/Query.lean"
bash "$D/build.sh" check2 make check
