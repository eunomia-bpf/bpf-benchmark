#!/bin/bash
R=/workspaces/kprog-raw/xframe157
bash "$R/generate.sh" < /dev/null
python3 "$R/load.py" > "$R/load-driver.log" 2>&1 < /dev/null
printf '%s\n' "$?" > "$R/load.exit"
date -u +%FT%TZ > "$R/pipeline.finished"
