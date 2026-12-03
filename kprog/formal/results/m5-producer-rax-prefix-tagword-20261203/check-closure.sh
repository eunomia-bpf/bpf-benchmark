#!/bin/bash
set -eu
D=/workspaces/repository/kprog/formal/results/m5-producer-rax-prefix-tagword-20261203
python3 "$D/run.py" closure /workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean -j2 "$D/PublicQueries.lean" < /dev/null
python3 "$D/check.py" < /dev/null
