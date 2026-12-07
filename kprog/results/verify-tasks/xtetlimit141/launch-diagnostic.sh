#!/bin/bash
set -eu
R=/workspaces/kprog-raw/xtetlimit141
python3 - <<'PY'
import json,hashlib
from pathlib import Path
r=Path('/workspaces/kprog-raw/xtetlimit141')
assert (r/'completed.utc').is_file(), 'finish representative validation first'
rows=[x for f in ['candidate-load-results-post-13aOPX.json','candidate-load-results-post-1O5BCt.json'] for x in json.loads((r/f).read_text())]
assert all(x['status']=='refused' for x in rows), 'a named gain proceeds to remaining requests'
assert not (r/'diagnostic/start.utc').exists(), 'diagnostic already started'
m=json.loads((r/'native-btf-map.json').read_text())
b=r/'candidate-gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX/trusted_x86.bpf.o'
assert m['B_sha256']==hashlib.sha256(b.read_bytes()).hexdigest()
PY
bash "$R/diagnostic/run.sh" < /dev/null
python3 "$R/count-candidate-head-states.py" "$R/diagnostic/full-state.log.gz" "$R/diagnostic/visits.tsv" "$R/after-head-states.json" < /dev/null
