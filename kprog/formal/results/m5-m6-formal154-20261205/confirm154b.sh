#!/bin/bash
bash /workspaces/kprog-raw/formal154/closure154b.sh < /dev/null
status=$(cat /workspaces/kprog-raw/formal154/closure154b.rc < /dev/null)
if [ "$status" != 0 ]; then echo "$status" > /workspaces/kprog-raw/formal154/confirm154b.rc; exit "$status"; fi
bash /workspaces/kprog-raw/formal154/full154.sh < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/formal154/confirm154b.rc
exit "$status"
