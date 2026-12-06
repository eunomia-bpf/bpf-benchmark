from pathlib import Path
import inspect,sys,json
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xlsframe84/kprog');import verifier_shaping as v
r=Path('/workspaces/kprog-raw/xlsframe84')
def capture(state):
 changes=state['changes'];roots=state['roots'];clique=set(json.loads(Path('/workspaces/kprog-raw/xlsframe83/graph-analysis.json').read_text())['clique_slots'])
 result=dict(changes=changes,conflicts=sorted(roots & {c['slot'] for c in changes}),clique_changes=[c for c in changes if c['slot'] in clique]);(r/'frame-root-analysis.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
s=inspect.getsource(v.rematerialize_frame_values).replace("    if roots & {c['slot'] for c in changes}:","    capture(locals())\n    if roots & {c['slot'] for c in changes}:")
ns=dict(v.__dict__,capture=capture);exec(s,ns);ns['rematerialize_frame_values'](Path('/var/tmp/kprog-tmp/xlsframe84/pre-color-1.mir').read_text())
