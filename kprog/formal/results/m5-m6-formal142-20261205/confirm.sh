#!/bin/bash
bash /workspaces/kprog-raw/formal142/closure.sh < /dev/null
status=$(cat /workspaces/kprog-raw/formal142/closure.rc < /dev/null)
if [ "$status" != 0 ]; then echo "$status" > /workspaces/kprog-raw/formal142/confirm.rc; exit "$status"; fi
bash /workspaces/kprog-raw/formal142/full.sh < /dev/null
cat /workspaces/kprog-raw/formal142/check.rc > /workspaces/kprog-raw/formal142/confirm.rc < /dev/null
