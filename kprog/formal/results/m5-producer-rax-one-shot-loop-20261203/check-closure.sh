#!/bin/bash
set -eu
D=/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal45
python3 "$D/run.py" closure /workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean -j2 "$D/PublicQueries.lean" < /dev/null
python3 "$D/check.py" < /dev/null
