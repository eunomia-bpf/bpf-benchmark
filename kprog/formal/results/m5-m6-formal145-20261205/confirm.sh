#!/bin/bash
bash /workspaces/kprog-raw/formal145/closure.sh < /dev/null
status=$(cat /workspaces/kprog-raw/formal145/closure.rc < /dev/null)
if [ "$status" != 0 ]; then echo "$status" > /workspaces/kprog-raw/formal145/confirm.rc; exit "$status"; fi
bash /workspaces/kprog-raw/formal145/full.sh < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/formal145/confirm.rc
exit "$status"
