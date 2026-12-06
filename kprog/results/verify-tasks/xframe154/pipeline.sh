#!/bin/bash
bash /workspaces/kprog-raw/xframe154/generate.sh
if [ "$(cat /workspaces/kprog-raw/xframe154/generation.exit)" = 0 ]; then
 python3 /workspaces/kprog-raw/xframe154/load.py > /workspaces/kprog-raw/xframe154/load-driver.log 2>&1 < /dev/null
 printf '%s\n' "$?" > /workspaces/kprog-raw/xframe154/load.exit
fi
date -u +%FT%TZ > /workspaces/kprog-raw/xframe154/pipeline.finished
