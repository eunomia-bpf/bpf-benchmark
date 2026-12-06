#!/bin/bash
bash /workspaces/kprog-raw/formal159/closure159.sh < /dev/null
status=$(cat /workspaces/kprog-raw/formal159/closure159.rc < /dev/null)
if [ "$status" != 0 ]; then echo "$status" > /workspaces/kprog-raw/formal159/confirm159.rc; exit "$status"; fi
bash /workspaces/kprog-raw/formal159/full159.sh < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/formal159/confirm159.rc
exit "$status"
