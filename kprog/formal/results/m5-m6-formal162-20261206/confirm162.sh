#!/bin/bash
bash /workspaces/kprog-raw/formal162/closure162.sh < /dev/null
status=$(cat /workspaces/kprog-raw/formal162/closure162.rc < /dev/null)
if [ "$status" != 0 ]; then echo "$status" > /workspaces/kprog-raw/formal162/confirm162.rc; exit "$status"; fi
bash /workspaces/kprog-raw/formal162/full162.sh < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/formal162/confirm162.rc
exit "$status"
