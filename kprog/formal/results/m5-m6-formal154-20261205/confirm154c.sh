#!/bin/bash
bash /workspaces/kprog-raw/formal154/closure154c.sh < /dev/null
status=$(cat /workspaces/kprog-raw/formal154/closure154c.rc < /dev/null)
if [ "$status" != 0 ]; then echo "$status" > /workspaces/kprog-raw/formal154/confirm154c.rc; exit "$status"; fi
bash /workspaces/kprog-raw/formal154/full154.sh < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/formal154/confirm154c.rc
exit "$status"
