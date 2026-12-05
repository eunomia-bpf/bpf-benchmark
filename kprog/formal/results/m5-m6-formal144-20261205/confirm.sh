#!/bin/bash
bash /workspaces/kprog-raw/formal144/closure.sh < /dev/null
status=$(cat /workspaces/kprog-raw/formal144/closure.rc < /dev/null)
if [ "$status" != 0 ]; then echo "$status" > /workspaces/kprog-raw/formal144/confirm.rc; exit "$status"; fi
bash /workspaces/kprog-raw/formal144/full.sh < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/formal144/confirm.rc
exit "$status"
