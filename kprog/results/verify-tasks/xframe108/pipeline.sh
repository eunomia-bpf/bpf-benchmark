#!/bin/bash
bash /workspaces/kprog-raw/xframe108/generate.sh < /dev/null
status=$(cat /workspaces/kprog-raw/xframe108/generation.exit)
if [ "$status" = 0 ]; then
  python3 /workspaces/kprog-raw/xframe108/load.py > /workspaces/kprog-raw/xframe108/load-driver.log 2>&1 < /dev/null
  printf '%s\n' "$?" > /workspaces/kprog-raw/xframe108/load.exit
fi
date -u +%FT%TZ > /workspaces/kprog-raw/xframe108/pipeline.finished
