#!/bin/bash
bash /workspaces/kprog-raw/xtetlimit59/generate.sh < /dev/null
if [ "$(cat /workspaces/kprog-raw/xtetlimit59/generation.exit)" = 0 ]; then
 python3 /workspaces/kprog-raw/xtetlimit59/load.py < /dev/null
 echo $? > /workspaces/kprog-raw/xtetlimit59/load-driver.exit
fi
date -u +%FT%TZ > /workspaces/kprog-raw/xtetlimit59/pipeline-end.utc
