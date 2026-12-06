#!/bin/bash
bash /workspaces/kprog-raw/formal161/closure161b.sh < /dev/null
status=$(cat /workspaces/kprog-raw/formal161/closure161b.rc < /dev/null)
if [ "$status" != 0 ]; then echo "$status" > /workspaces/kprog-raw/formal161/confirm161b.rc; exit "$status"; fi
bash /workspaces/kprog-raw/formal161/full161b.sh < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/formal161/confirm161b.rc
exit "$status"
