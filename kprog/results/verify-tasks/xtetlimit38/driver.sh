#!/bin/bash
bash /workspaces/kprog-raw/xtetlimit38/generate.sh < /dev/null
rc=$?
if [ "$rc" -eq 0 ]; then
 python3 /workspaces/kprog-raw/xtetlimit38/load.py < /dev/null
 rc=$?
fi
printf '%s\n' "$rc" > /workspaces/kprog-raw/xtetlimit38/driver.exit
