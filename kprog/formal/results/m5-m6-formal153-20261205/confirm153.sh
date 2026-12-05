#!/bin/bash
bash /workspaces/kprog-raw/formal153/closure153.sh < /dev/null
status=$(cat /workspaces/kprog-raw/formal153/closure153.rc < /dev/null)
if [ "$status" != 0 ]; then echo "$status" > /workspaces/kprog-raw/formal153/confirm153.rc; exit "$status"; fi
bash /workspaces/kprog-raw/formal153/full153.sh < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/formal153/confirm153.rc
exit "$status"
