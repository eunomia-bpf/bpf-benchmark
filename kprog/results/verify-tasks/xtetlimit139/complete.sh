#!/bin/bash
set -eu
R=/workspaces/kprog-raw/xtetlimit139
bash "$R/generate-candidate.sh" < /dev/null
[ "$(cat "$R/candidate-generation.exit")" = 0 ] || exit 1
python3 "$R/frames.py" > "$R/frames.log" 2>&1 < /dev/null
python3 "$R/load_once.py" post-13aOPX > "$R/load-driver-post-13aOPX.log" 2>&1 < /dev/null
python3 "$R/load_once.py" post-1O5BCt > "$R/load-driver-post-1O5BCt.log" 2>&1 < /dev/null
date -u +%FT%TZ > "$R/completed.utc"
