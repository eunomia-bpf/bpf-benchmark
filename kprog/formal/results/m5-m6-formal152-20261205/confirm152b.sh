#!/bin/bash
bash /workspaces/kprog-raw/formal152/closure152b.sh < /dev/null
status=$(cat /workspaces/kprog-raw/formal152/closure152b.rc < /dev/null)
if [ "$status" != 0 ]; then echo "$status" > /workspaces/kprog-raw/formal152/confirm152b.rc; exit "$status"; fi
bash /workspaces/kprog-raw/formal152/full152b.sh < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/formal152/confirm152b.rc
exit "$status"
