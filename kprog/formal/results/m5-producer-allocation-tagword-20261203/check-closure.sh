#!/bin/bash
set -e
D=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal29
cd /workspaces/repository/kprog/formal
python3 "$D/run.py" closure-final /workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean "$D/PublicQueries.lean" < /dev/null
