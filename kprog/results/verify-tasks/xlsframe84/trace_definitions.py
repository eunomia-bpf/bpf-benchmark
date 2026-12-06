from pathlib import Path
import sys,inspect,json,collections
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xlsframe84/kprog');import verifier_shaping as v
root=Path('/workspaces/kprog-raw/xlsframe84')
def capture(state):
 clique=set(json.loads(Path('/workspaces/kprog-raw/xlsframe83/graph-analysis.json').read_text())['clique_slots'])
 rows=[]
 for slot in sorted(clique & state['eligible']):
  counts=collections.Counter();values=collections.Counter()
  for events in state['events'].values():
   for _,s,writing,expression in events:
    if s!=slot:continue
    counts['stores' if writing else 'loads']+=1
    if writing and expression is not None:counts['immutable_stores']+=1;values[str(expression)]+=1
  rows.append(dict(slot=slot,counts=dict(counts),values=dict(values)))
 (root/'clique-expressions.json').write_text(json.dumps(rows,indent=2)+'\n');print(json.dumps(rows))
s=inspect.getsource(v.rematerialize_frame_constants).replace('    entry = next(iter(blocks))','    capture(locals())\n    return document, []\n    entry = next(iter(blocks))')
ns=dict(v.__dict__,capture=capture);exec(s,ns);ns['rematerialize_frame_constants'](Path('/var/tmp/kprog-tmp/xlsframe84/pre-color-1.mir').read_text())
