#!/bin/bash
bash /workspaces/kprog-raw/formal152/closure152.sh < /dev/null
status=$(cat /workspaces/kprog-raw/formal152/closure152.rc < /dev/null)
if [ "$status" != 0 ]; then echo "$status" > /workspaces/kprog-raw/formal152/confirm152.rc; exit "$status"; fi
bash /workspaces/kprog-raw/formal152/full152.sh < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/formal152/confirm152.rc
exit "$status"
