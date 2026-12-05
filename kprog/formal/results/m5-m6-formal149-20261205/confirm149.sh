#!/bin/bash
bash /workspaces/kprog-raw/formal149/closure149.sh < /dev/null
status=$(cat /workspaces/kprog-raw/formal149/closure149.rc < /dev/null)
if [ "$status" != 0 ]; then echo "$status" > /workspaces/kprog-raw/formal149/confirm149.rc; exit "$status"; fi
bash /workspaces/kprog-raw/formal149/full149.sh < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/formal149/confirm149.rc
exit "$status"
