from pathlib import Path
import sys,json
sys.path.insert(0,'/workspaces/kprog-raw/xcensus14')
from vindex_gate import gate
R=Path('/workspaces/kprog-raw/xcensus14')
reqs={l.split('\t')[2]:l for l in (R/'requests.tsv').read_text().splitlines()}
ds=[json.loads(l) for l in (R/'refresh-decisions.jsonl').read_text().splitlines()]
xs,deferred=gate([d for d in ds if d['mode']=='needs-load'],reqs)
print('awaiting load',sum(d['mode']=='needs-load' for d in ds),'representatives',len(xs),'deferred equivalent B/context',len(deferred))
print('deferred',[d['post'] for d in deferred])
