#!/bin/bash
set -eu
D=/workspaces/repository/kprog/formal/results/m5-producer-resources-tagword-20261203
L=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean
python3 "$D/run.py" public-closure "$L" -j2 "$D/PublicQueries.lean" < /dev/null
