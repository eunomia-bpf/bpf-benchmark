#!/bin/bash
set -eu
R=/workspaces/kprog-raw/xtetlimit144
bash "$R/generate-candidate.sh" < /dev/null
[ "$(cat "$R/candidate-generation.exit")" = 0 ]
python3 "$R/frames.py" < /dev/null > "$R/frames.log" 2>&1
python3 "$R/load_once.py" post-13aOPX < /dev/null > "$R/load-driver-post-13aOPX.log" 2>&1
python3 "$R/load_once.py" post-1O5BCt < /dev/null > "$R/load-driver-post-1O5BCt.log" 2>&1
date -u +%FT%TZ > "$R/completed.utc"
if python3 - <<'CHECK'
import json
from pathlib import Path
r=Path('/workspaces/kprog-raw/xtetlimit144')
rows=[x for p in r.glob('candidate-load-results-post-*.json') for x in json.loads(p.read_text())]
raise SystemExit(0 if any(x['status']=='accepted' for x in rows) else 1)
CHECK
then
  date -u +%FT%TZ > "$R/representative-gain.utc"
else
  bash "$R/diagnose.sh" > "$R/diagnostic-driver.log" 2>&1 < /dev/null
  bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh drop xtetlimit144 > "$R/worktree-drop.log" 2>&1 < /dev/null
fi
