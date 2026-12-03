#!/bin/bash
cd /workspaces/repository
while kill -0 2209048 2>/dev/null; do sleep 5; done
D=kprog/formal/results/m5-producer-push-storage-chain-20261203
bash "$D/full-scan.sh" > "$D/full-scan-v6.log" 2>&1
