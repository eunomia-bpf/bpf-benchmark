#!/bin/bash
D=/workspaces/kprog-raw/formal77
bash "$D/build.sh" lake6 lake build
bash "$D/build.sh" check3 make check
