from pathlib import Path
import sys,inspect,json,subprocess
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xlsframe86/kprog')
import verifier_shaping as v
root=Path('/workspaces/kprog-raw/xlsframe86');p=Path('/var/tmp/kprog-tmp/xlsframe86/candidate-measurement/pre-color-1.mir')
doc,changes=v.rematerialize_frame_values(p.read_text())
result=dict(source=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),input=str(p),reconstructed_snapshots=changes)
(root/'root-measurements.json').write_text(json.dumps(result,indent=2)+'\n')
def capture(state):
 result['allocation']=dict(cells=len(state['slots']),colors=len(set(state['colors'].values())),selected_bytes=state['storage_bytes'](state['colors']))
s=inspect.getsource(v.reuse_frame_storage).replace('    representatives={};mapping={}','    capture(locals())\n    representatives={};mapping={}')
ns=dict(v.__dict__,capture=capture);exec(s,ns);ns['reuse_frame_storage'](doc)
(root/'root-measurements.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
