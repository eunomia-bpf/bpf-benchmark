#!/bin/bash
bash /workspaces/kprog-raw/formal146/closure147.sh < /dev/null
status=$(cat /workspaces/kprog-raw/formal146/closure147.rc < /dev/null)
if [ "$status" != 0 ]; then echo "$status" > /workspaces/kprog-raw/formal146/confirm147.rc; exit "$status"; fi
bash /workspaces/kprog-raw/formal146/full147.sh < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/formal146/confirm147.rc
exit "$status"
