#!/bin/bash
bash /workspaces/kprog-raw/xtetlimit70/generate.sh
if [ "$(cat /workspaces/kprog-raw/xtetlimit70/generation.exit)" = 0 ]; then python3 /workspaces/kprog-raw/xtetlimit70/load.py < /dev/null; echo $? > /workspaces/kprog-raw/xtetlimit70/load-driver.exit; fi
date -u +%FT%TZ > /workspaces/kprog-raw/xtetlimit70/pipeline-end.utc
