#!/bin/bash
bash /workspaces/kprog-raw/formal160/closure160.sh < /dev/null
status=$(cat /workspaces/kprog-raw/formal160/closure160.rc < /dev/null)
if [ "$status" != 0 ]; then echo "$status" > /workspaces/kprog-raw/formal160/confirm160.rc; exit "$status"; fi
bash /workspaces/kprog-raw/formal160/full160.sh < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/formal160/confirm160.rc
exit "$status"
