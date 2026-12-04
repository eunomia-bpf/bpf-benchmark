#!/bin/bash
D=/workspaces/kprog-raw/formal78
bash "$D/build.sh" lake4 lake build
bash "$D/build.sh" witnesses lake env lean "$D/Query.lean"
bash "$D/build.sh" check make check
