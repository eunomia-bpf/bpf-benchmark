#!/bin/bash
bash /workspaces/kprog-raw/xtetlimit69/generate.sh
if [ "$(cat /workspaces/kprog-raw/xtetlimit69/generation.exit)" = 0 ]; then python3 /workspaces/kprog-raw/xtetlimit69/load.py < /dev/null; echo $? > /workspaces/kprog-raw/xtetlimit69/load-driver.exit; fi
date -u +%FT%TZ > /workspaces/kprog-raw/xtetlimit69/pipeline-end.utc
