#!/bin/bash
(ulimit -v 6291456; taskset -c 16-19 python3 /workspaces/kprog-raw/xframe177/generate.py < /dev/null) > /workspaces/kprog-raw/xframe177/generation.log 2>&1
rc=$?
printf '%s\n' "$rc" > /workspaces/kprog-raw/xframe177/generation.exit
if [ "$rc" -eq 0 ]; then
 taskset -c 16-19 python3 /workspaces/kprog-raw/xframe177/load.py > /workspaces/kprog-raw/xframe177/load-driver.log 2>&1 < /dev/null
 printf '%s\n' "$?" > /workspaces/kprog-raw/xframe177/load.exit
fi
