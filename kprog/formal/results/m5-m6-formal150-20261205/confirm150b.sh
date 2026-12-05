#!/bin/bash
bash /workspaces/kprog-raw/formal150/closure150b.sh < /dev/null
status=$(cat /workspaces/kprog-raw/formal150/closure150b.rc < /dev/null)
if [ "$status" != 0 ]; then echo "$status" > /workspaces/kprog-raw/formal150/confirm150b.rc; exit "$status"; fi
bash /workspaces/kprog-raw/formal150/full150b.sh < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/formal150/confirm150b.rc
exit "$status"
