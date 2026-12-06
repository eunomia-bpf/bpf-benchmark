#!/bin/bash
bash /workspaces/kprog-raw/formal155/closure155d.sh < /dev/null
status=$(cat /workspaces/kprog-raw/formal155/closure155d.rc < /dev/null)
if [ "$status" != 0 ]; then echo "$status" > /workspaces/kprog-raw/formal155/confirm155d.rc; exit "$status"; fi
bash /workspaces/kprog-raw/formal155/full155.sh < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/formal155/confirm155d.rc
exit "$status"
