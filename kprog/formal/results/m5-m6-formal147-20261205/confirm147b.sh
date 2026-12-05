#!/bin/bash
bash /workspaces/kprog-raw/formal146/closure147b.sh < /dev/null
status=$(cat /workspaces/kprog-raw/formal146/closure147b.rc < /dev/null)
if [ "$status" != 0 ]; then echo "$status" > /workspaces/kprog-raw/formal146/confirm147b.rc; exit "$status"; fi
bash /workspaces/kprog-raw/formal146/full147b.sh < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/formal146/confirm147b.rc
exit "$status"
