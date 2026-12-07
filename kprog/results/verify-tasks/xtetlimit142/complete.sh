#!/bin/bash
set -eu
R=/workspaces/kprog-raw/xtetlimit142
bash "$R/generate-candidate.sh" < /dev/null
[ "$(cat "$R/candidate-generation.exit")" = 0 ]
python3 "$R/frames.py" < /dev/null > "$R/frames.log" 2>&1
python3 "$R/load_once.py" post-13aOPX < /dev/null > "$R/load-driver-post-13aOPX.log" 2>&1
python3 "$R/load_once.py" post-1O5BCt < /dev/null > "$R/load-driver-post-1O5BCt.log" 2>&1
date -u +%FT%TZ > "$R/completed.utc"
