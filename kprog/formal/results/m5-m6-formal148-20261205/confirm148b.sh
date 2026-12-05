#!/bin/bash
bash /workspaces/kprog-raw/formal148/closure148b.sh < /dev/null
status=$(cat /workspaces/kprog-raw/formal148/closure148b.rc < /dev/null)
if [ "$status" != 0 ]; then echo "$status" > /workspaces/kprog-raw/formal148/confirm148b.rc; exit "$status"; fi
bash /workspaces/kprog-raw/formal148/full148b.sh < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/formal148/confirm148b.rc
exit "$status"
