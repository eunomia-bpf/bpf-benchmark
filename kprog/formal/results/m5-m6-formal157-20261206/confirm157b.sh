#!/bin/bash
bash /workspaces/kprog-raw/formal157/closure157b.sh < /dev/null
status=$(cat /workspaces/kprog-raw/formal157/closure157b.rc < /dev/null)
if [ "$status" != 0 ]; then echo "$status" > /workspaces/kprog-raw/formal157/confirm157b.rc; exit "$status"; fi
bash /workspaces/kprog-raw/formal157/full157.sh < /dev/null
status=$?
echo "$status" > /workspaces/kprog-raw/formal157/confirm157b.rc
exit "$status"
