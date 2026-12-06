#!/bin/bash
bash /workspaces/kprog-raw/formal158/closure158.sh < /dev/null
status=$(cat /workspaces/kprog-raw/formal158/closure158.rc < /dev/null)
if [ "$status" != 0 ]; then echo "$status" > /workspaces/kprog-raw/formal158/confirm158.rc; exit "$status"; fi
bash /workspaces/kprog-raw/formal158/full158.sh < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/formal158/confirm158.rc
exit "$status"
