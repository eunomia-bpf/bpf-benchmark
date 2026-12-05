#!/bin/bash
set -eu
R=/workspaces/kprog-raw/xframe56
while kill -0 770788 2>/dev/null; do sleep 20; done
python3 /workspaces/kprog-raw/xframe54/measure.py > "$R/xframe54-final-measurements.log" 2>&1
cp /workspaces/kprog-raw/xframe54/measurements.json "$R/xframe54-final-measurements.json"
bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh drop xframe54 > "$R/xframe54-drop.log" 2>&1
date -u +%FT%TZ > "$R/xframe54-collector.finished"
