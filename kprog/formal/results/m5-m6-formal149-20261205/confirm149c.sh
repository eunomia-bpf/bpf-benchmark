#!/bin/bash
bash /workspaces/kprog-raw/formal149/closure149c.sh < /dev/null
status=$(cat /workspaces/kprog-raw/formal149/closure149c.rc < /dev/null)
if [ "$status" != 0 ]; then echo "$status" > /workspaces/kprog-raw/formal149/confirm149c.rc; exit "$status"; fi
bash /workspaces/kprog-raw/formal149/full149c.sh < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/formal149/confirm149c.rc
exit "$status"
