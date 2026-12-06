#!/bin/bash
set -eu
trap 'echo $? > /workspaces/kprog-raw/agenerr71/pipeline.exit' EXIT
R=/workspaces/kprog-raw/agenerr71
while ! test -f "$R/generate-candidate.done"; do sleep 5; done
test "$(cat "$R/generate-candidate.done")" = 0
python3 "$R/driver.py" < /dev/null
if python3 -c 'import json,sys; sys.exit(not bool(json.load(open("/workspaces/kprog-raw/agenerr71/jobs.json"))))' < /dev/null; then
  setsid nohup python3 "$R/loadserver.py" > "$R/server-load.log" 2>&1 < /dev/null &
  echo $! > "$R/server.pid"
  while ! test -f "$R/port.txt"; do sleep 1; done
  python3 "$R/submit.py" < /dev/null
  bash "$R/collect-once.sh" < /dev/null
fi
if python3 -c 'import json,sys; a=json.load(open("/workspaces/kprog-raw/agenerr71/records.json")); sys.exit(not (bool(a) and all(x["status"]=="accepted" for x in a.values())))' < /dev/null; then
  bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh land agenerr71 > "$R/land.log" 2>&1 < /dev/null
else
  bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh drop agenerr71 > "$R/drop.log" 2>&1 < /dev/null
fi
printf 'complete\n' > "$R/pipeline.done"
