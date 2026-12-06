#!/bin/bash
bash /workspaces/kprog-raw/formal161/closure161.sh < /dev/null
status=$(cat /workspaces/kprog-raw/formal161/closure161.rc < /dev/null)
if [ "$status" != 0 ]; then echo "$status" > /workspaces/kprog-raw/formal161/confirm161.rc; exit "$status"; fi
bash /workspaces/kprog-raw/formal161/full161.sh < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/formal161/confirm161.rc
exit "$status"
