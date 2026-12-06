#!/bin/bash
bash /workspaces/kprog-raw/xtetlimit68/generate.sh < /dev/null
if [ "$(cat /workspaces/kprog-raw/xtetlimit68/generation.exit)" = 0 ]; then
 python3 /workspaces/kprog-raw/xtetlimit68/load.py < /dev/null
 echo $? > /workspaces/kprog-raw/xtetlimit68/load-driver.exit
fi
date -u +%FT%TZ > /workspaces/kprog-raw/xtetlimit68/pipeline-end.utc
