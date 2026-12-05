#!/bin/bash
while kill -0 51183 2>/dev/null && ps -p 51183 -o args= | grep -q '/formal103/close.sh'; do sleep 15; done
bash /workspaces/kprog-raw/formal104/direct.sh
for m in Arm64MemcpyReadObserve X86ProducerPushExit X86ProducerPushReturn X86ProducerPushReturnResources X86ProducerPushComplete; do
  if test -f /workspaces/kprog-raw/formal104/$m.rc; then printf '%s ' "$m"; cat /workspaces/kprog-raw/formal104/$m.rc; fi
done
date -u +%FT%TZ > /workspaces/kprog-raw/formal105/focused-finished.txt
