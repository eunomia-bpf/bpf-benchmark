#!/bin/bash
set -e
D=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal42
python3 "$D/run.py" closure /workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean -j2 "$D/PublicQueries.lean" < /dev/null
