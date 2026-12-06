#!/bin/bash
bash /workspaces/kprog-raw/formal156/closure156c.sh < /dev/null
status=$(cat /workspaces/kprog-raw/formal156/closure156c.rc < /dev/null)
if [ "$status" != 0 ]; then echo "$status" > /workspaces/kprog-raw/formal156/confirm156c.rc; exit "$status"; fi
bash /workspaces/kprog-raw/formal156/full156.sh < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/formal156/confirm156c.rc
exit "$status"
