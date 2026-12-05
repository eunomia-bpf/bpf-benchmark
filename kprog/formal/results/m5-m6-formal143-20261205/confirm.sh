#!/bin/bash
bash /workspaces/kprog-raw/formal143/closure.sh < /dev/null
status=$(cat /workspaces/kprog-raw/formal143/closure.rc < /dev/null)
if [ "$status" != 0 ]; then echo "$status" > /workspaces/kprog-raw/formal143/confirm.rc; exit "$status"; fi
bash /workspaces/kprog-raw/formal143/full.sh < /dev/null
cat /workspaces/kprog-raw/formal143/check.rc > /workspaces/kprog-raw/formal143/confirm.rc < /dev/null
