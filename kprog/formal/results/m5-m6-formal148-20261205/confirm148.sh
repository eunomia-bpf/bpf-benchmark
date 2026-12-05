#!/bin/bash
bash /workspaces/kprog-raw/formal148/closure148.sh < /dev/null
status=$(cat /workspaces/kprog-raw/formal148/closure148.rc < /dev/null)
if [ "$status" != 0 ]; then echo "$status" > /workspaces/kprog-raw/formal148/confirm148.rc; exit "$status"; fi
bash /workspaces/kprog-raw/formal148/full148.sh < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/formal148/confirm148.rc
exit "$status"
