#!/bin/bash
set -euo pipefail
R=/workspaces/kprog-raw/aframe292
python3 "$R/package.py" < /dev/null
[ -s "$R/jobs.json" ] || exit 0
setsid nohup python3 "$R/server.py" > "$R/server.log" 2>&1 < /dev/null &
echo $! > "$R/server.pid"
cp "$R/relay-load.sh" /workspaces/.agent-state/kprog-lanes/coordinator/spark-relay/req/aframe292-001.sh
