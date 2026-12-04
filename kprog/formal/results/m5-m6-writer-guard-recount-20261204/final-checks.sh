#!/bin/bash
D=/workspaces/kprog-raw/formal77
bash "$D/build.sh" lake5 lake build
bash "$D/build.sh" check2 make check
