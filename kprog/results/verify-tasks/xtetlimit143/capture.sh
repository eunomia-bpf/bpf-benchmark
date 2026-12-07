#!/bin/bash
set -eu
R=/workspaces/kprog-raw/xtetlimit143
python3 - <<'CHECK'
import json
from pathlib import Path
r=Path('/workspaces/kprog-raw/xtetlimit143');m=json.loads((r/'native-btf-map.json').read_text())
rows=[x for x in m['B_to_P'] if x['file'].endswith('trusted_x86.bpf.c')]
assert sum(x.get('exact_line_text_match',False) for x in rows)>2600
assert len(json.loads((r/'candidate-head-B.json').read_text()))==4
assert not (r/'diagnostic/start.utc').exists()
CHECK
bash "$R/diagnostic/run.sh" < /dev/null
python3 "$R/count-head-states.py" "$R/diagnostic/full-state.log.gz" "$R/diagnostic/visits.tsv" "$R/after-head-states.json" > "$R/head-states.log" 2>&1 < /dev/null

python3 "$R/analyze-bindings.py" > "$R/binding-analysis.log" 2>&1 < /dev/null
python3 "$R/compare-diagnostics.py" > "$R/comparison.log" 2>&1 < /dev/null
date -u +%FT%TZ > "$R/analysis-complete.utc"
