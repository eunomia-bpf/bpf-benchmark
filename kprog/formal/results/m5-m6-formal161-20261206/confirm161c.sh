#!/bin/bash
bash /workspaces/kprog-raw/formal161/closure161c.sh < /dev/null
status=$(cat /workspaces/kprog-raw/formal161/closure161c.rc < /dev/null)
if [ "$status" != 0 ]; then echo "$status" > /workspaces/kprog-raw/formal161/confirm161c.rc; exit "$status"; fi
bash /workspaces/kprog-raw/formal161/full161c.sh < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/formal161/confirm161c.rc
exit "$status"
