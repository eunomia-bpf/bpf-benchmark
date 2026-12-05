import sys,json,re,time
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xtetlimit41/kprog')
from verifier_shaping import rematerialize_frame_values
r=Path('/workspaces/kprog-raw/xtetlimit41');d=json.loads((r/'mir-slot-evidence.json').read_text());p=Path(d['mir']);documents=p.read_text().split('\n---\n');records=[]
for i,s in enumerate(documents):
 if 'body:             |' in s:
  documents[i],changes=rematerialize_frame_values(s);records+=changes
out=p.with_name('probe-rematerialized.mir');out.write_text('\n---\n'.join(documents));r.joinpath('rematerialization.json').write_text(json.dumps(dict(changes=records,output=str(out)),indent=2));print(json.dumps(records));(r/'probe.exit').write_text('0\n')
