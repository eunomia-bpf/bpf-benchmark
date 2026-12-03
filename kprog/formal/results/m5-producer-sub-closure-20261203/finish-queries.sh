#!/bin/bash
set -eu
cd /workspaces/repository
D=kprog/formal/results/m5-producer-sub-closure-20261203
while kill -0 "$1" 2>/dev/null; do sleep 5; done
[ "$(cat "$D/full-scan.exit")" = 0 ]
python3 "$D/run.py" public-1317 /workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean -j2 results/m5-producer-sub-closure-20261203/PublicQueries1317.lean > "$D/driver-public-1317.log" 2>&1 < /dev/null
python3 "$D/run.py" scoped-public /workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean -j2 results/m5-producer-sub-closure-20261203/ScopedQueries.lean > "$D/driver-scoped-public.log" 2>&1 < /dev/null
printf '0\n' > "$D/finish-queries.exit"
