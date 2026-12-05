#!/bin/bash
bash /workspaces/kprog-raw/formal150/closure150e.sh < /dev/null
status=$(cat /workspaces/kprog-raw/formal150/closure150e.rc < /dev/null)
if [ "$status" != 0 ]; then echo "$status" > /workspaces/kprog-raw/formal150/confirm150e.rc; exit "$status"; fi
bash /workspaces/kprog-raw/formal150/full150e.sh < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/formal150/confirm150e.rc
exit "$status"
