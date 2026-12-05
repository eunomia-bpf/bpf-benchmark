#!/bin/bash
bash /workspaces/kprog-raw/formal151/closure151.sh < /dev/null
status=$(cat /workspaces/kprog-raw/formal151/closure151.rc < /dev/null)
if [ "$status" != 0 ]; then echo "$status" > /workspaces/kprog-raw/formal151/confirm151.rc; exit "$status"; fi
bash /workspaces/kprog-raw/formal151/full151.sh < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/formal151/confirm151.rc
exit "$status"
