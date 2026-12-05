#!/bin/bash
bash /workspaces/kprog-raw/formal150/closure150c.sh < /dev/null
status=$(cat /workspaces/kprog-raw/formal150/closure150c.rc < /dev/null)
if [ "$status" != 0 ]; then echo "$status" > /workspaces/kprog-raw/formal150/confirm150c.rc; exit "$status"; fi
bash /workspaces/kprog-raw/formal150/full150c.sh < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/formal150/confirm150c.rc
exit "$status"
