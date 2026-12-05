#!/bin/bash
set -eu
R=/workspaces/kprog-raw/agenerr58
while ! test -f "$R/generate.done"; do sleep 5; done
if test "$(cat "$R/generate.done")" != 0; then bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh drop agenerr58 > "$R/drop.log" 2>&1 < /dev/null; echo generation-error > "$R/pipeline.done"; exit 1; fi
python3 "$R/driver.py" < /dev/null
if python3 -c 'import json,sys; sys.exit(not bool(json.load(open("/workspaces/kprog-raw/agenerr58/jobs.json"))))'; then
  setsid nohup python3 "$R/loadserver.py" > "$R/server.log" 2>&1 < /dev/null &
  echo $! > "$R/server.pid"
  while ! test -f "$R/port.txt"; do sleep 1; done
  python3 - <<'REQUEST'
from pathlib import Path
R=Path('/workspaces/kprog-raw/agenerr58');port=(R/'port.txt').read_text().strip()
s=f"""# host: spark1
set -eu
D=/home/yunwei37/kprog-verify/agenerr58
mkdir -p "$D"
curl -fsS http://10.42.1.21:{port}/load.py -o "$D/load.py" < /dev/null
setsid nohup python3 "$D/load.py" 1 > "$D/driver.log" 2>&1 < /dev/null &
echo $! > "$D/driver.pid"
cat "$D/driver.pid"
"""
p=Path('/workspaces/.agent-state/kprog-lanes/coordinator/spark-relay/req/agenerr58-1.sh');p.write_text(s)
REQUEST
  setsid nohup bash "$R/collect-once.sh" > "$R/collect.log" 2>&1 < /dev/null &
  echo $! > "$R/collect.pid"
fi
bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh drop agenerr58 > "$R/drop.log" 2>&1 < /dev/null
echo scheduled > "$R/pipeline.done"
