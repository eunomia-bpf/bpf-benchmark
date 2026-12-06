from pathlib import Path
import gzip,inspect,json,sys
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xlsframe86/kprog')
import verifier_shaping as v
from scalar_payload_layout import layout_scalar_payloads
from paired_scalar_reloads import recover_paired_scalar_reloads
root=Path('/workspaces/kprog-raw/xlsframe86/candidate-measurement');root.mkdir(parents=True,exist_ok=True);scratch=Path('/var/tmp/kprog-tmp/xlsframe86/candidate-measurement');scratch.mkdir(parents=True,exist_ok=True)
rows=[]
def capture(state):
 (root/'candidate-graph.json').write_text(json.dumps(dict(slots=state['slots'],sizes=state['sizes'],neighbors=state['neighbors'],colors=state['colors'])))
 rows.append(dict(cells=len(state['slots']),edges=sum(x.bit_count() for x in state['neighbors'])//2,degree_bytes=state['storage_bytes'](state['degree_colors']),saturation_bytes=state['storage_bytes'](state['candidate']),selected_bytes=state['storage_bytes'](state['colors']),degree_colors=len(set(state['degree_colors'].values())),selected_colors=len(set(state['colors'].values()))))
s=inspect.getsource(v.reuse_frame_storage).replace('    candidate={}','    degree_colors=dict(colors)\n    candidate={}').replace('    representatives={};mapping={}','    capture(locals())\n    representatives={};mapping={}')
namespace=dict(v.__dict__,capture=capture);exec(compile(s,'<measure-frame-coloring>','exec'),namespace)
with gzip.open('/workspaces/kprog-raw/xlsframe79/pre-layout.mir.gz','rt') as stream:documents=stream.read().split('\n---\n')
documents,layout=layout_scalar_payloads(documents,v.machine_blocks,v.register_effects)
p=scratch/'layout.mir';p.write_text('\n---\n'.join(documents));text,_=v.automatic(p);documents=text.split('\n---\n');p.unlink()
for i,d in enumerate(documents):
 if 'body:             |' not in d:continue
 d,fixed=v.rematerialize_fixed_frame_values(d)
 (root/f'rematerialized-{i}.json').write_text(json.dumps(fixed,indent=2)+'\n')
 documents[i]=d
 d,_=recover_paired_scalar_reloads(d,v.machine_blocks,module_documents=documents)
 d,_=v.rematerialize_frame_values(d)
 (scratch/f'pre-color-{i}.mir').write_text(d)
 _,changes=namespace['reuse_frame_storage'](d)
 if rows:rows[-1]['document']=i;rows[-1]['reused_cells']=len(changes)
result=dict(input='retained xlsframe79 pre-layout MIR; offline allocation estimate, not new generated B frame size',source='0f1b358e2d',request='post-LSEu4v',layout=layout,allocation=rows)
(root/'candidate-measurements.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
