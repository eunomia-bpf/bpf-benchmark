#!/bin/bash
set -eu
R=/workspaces/kprog-raw/xtetlimit144
[ -f "$R/completed.utc" ]
python3 "$R/map-retained.py" > "$R/map.log" 2>&1 < /dev/null
python3 - <<'CHECK'
import json
from pathlib import Path
r=Path('/workspaces/kprog-raw/xtetlimit144');m=json.loads((r/'native-btf-map.json').read_text())
rows=[x for x in m['B_to_P'] if x['file'].endswith('trusted_x86.bpf.c')]
assert all(any(x.get('P')==pc and x.get('exact_line_text_match') for x in rows) for pc in ('0x1cf5','0x1d1f','0x1d41','0x20b8'))
assert not (r/'diagnostic/start.utc').exists()
rec=json.loads((r/'candidate-load-results-post-13aOPX.json').read_text())[0]
assert rec['status']=='refused' and rec['action']=='first-load', rec
CHECK
bash "$R/diagnostic/run.sh" < /dev/null
[ -f "$R/diagnostic/finished.utc" ]
[ "$(cat "$R/diagnostic/analyze.exit")" = 0 ]
python3 "$R/count-head-states.py" "$R/diagnostic/full-state.log.gz" "$R/diagnostic/visits.tsv" "$R/after-head-states.json" > "$R/head-states.log" 2>&1 < /dev/null
date -u +%FT%TZ > "$R/analysis-complete.utc"
