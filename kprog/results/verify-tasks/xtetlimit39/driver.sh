#!/bin/bash
bash /workspaces/kprog-raw/xtetlimit39/generate.sh < /dev/null
rc=$?
if [ "$rc" -eq 0 ]; then
 python3 /workspaces/kprog-raw/xtetlimit39/load.py < /dev/null
 rc=$?
fi
printf '%s\n' "$rc" > /workspaces/kprog-raw/xtetlimit39/driver.exit
