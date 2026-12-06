#!/bin/bash
set -eu
R=/workspaces/kprog-raw/agenerr87
while [ ! -f "$R/generate.done" ]; do sleep 5; done
if [ "$(cat "$R/generate.done" < /dev/null)" != 0 ]; then echo generation-error > "$R/pipeline.done"; exit 1; fi
python3 "$R/driver.py" < /dev/null > "$R/compare-package.log" 2>&1
python3 - <<'PYS'
from pathlib import Path
import json
R=Path('/workspaces/kprog-raw/agenerr87');jobs=json.loads((R/'jobs.json').read_text());(R/'package-state.json').write_text(json.dumps({'jobs':len(jobs)})+'\n')
PYS
if [ "$(python3 -c 'import json;print(json.load(open("/workspaces/kprog-raw/agenerr87/package-state.json"))["jobs"])' < /dev/null)" != 0 ]; then
 while [ ! -f "$R/agenerr87-000-result.tar.gz" ]; do sleep 5; done
 python3 "$R/driver.py" --collect < /dev/null > "$R/collect.log" 2>&1
fi
echo complete > "$R/pipeline.done"
