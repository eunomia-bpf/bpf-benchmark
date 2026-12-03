#!/bin/bash
cd /workspaces/repository
D=kprog/formal/results/m5-producer-push-storage-chain-20261203
while kill -0 2221838 2>/dev/null; do sleep 5; done
cp "$D/scan-summary.json" "$D/scan-summary-fourth.json"
bash "$D/full-scan.sh" > "$D/full-scan-v7.log" 2>&1
python3 "$D/run.py" public-1317 /workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean -j2 results/m5-producer-push-storage-chain-20261203/PublicQueries1317.lean > "$D/driver-public-1317.log" 2>&1
