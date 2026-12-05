#!/bin/bash
bash /workspaces/kprog-raw/formal146/closure147d.sh < /dev/null
status=$(cat /workspaces/kprog-raw/formal146/closure147d.rc < /dev/null)
if [ "$status" != 0 ]; then echo "$status" > /workspaces/kprog-raw/formal146/confirm147d.rc; exit "$status"; fi
bash /workspaces/kprog-raw/formal146/full147d.sh < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/formal146/confirm147d.rc
exit "$status"
