#!/bin/bash
set -e
D=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal35
python3 "$D/run.py" closure /workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean "$D/PublicQueries.lean" < /dev/null
