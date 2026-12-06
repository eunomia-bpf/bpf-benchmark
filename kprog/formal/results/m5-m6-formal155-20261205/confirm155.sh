#!/bin/bash
bash /workspaces/kprog-raw/formal155/closure155.sh < /dev/null
status=$(cat /workspaces/kprog-raw/formal155/closure155.rc < /dev/null)
if [ "$status" != 0 ]; then echo "$status" > /workspaces/kprog-raw/formal155/confirm155.rc; exit "$status"; fi
bash /workspaces/kprog-raw/formal155/full155.sh < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/formal155/confirm155.rc
exit "$status"
