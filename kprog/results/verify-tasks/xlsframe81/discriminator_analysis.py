from pathlib import Path
import gzip,json,sys,subprocess
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xlsframe81/kprog')
from verifier_shaping import machine_blocks,register_effects
root=Path('/workspaces/kprog-raw/xlsframe81')
observations=[]
def capture(state):
    selected=sorted(state['selected'])
    if state['di'] != 1 or len(selected)<2:return
    key=selected[1]
    events=state['components'][key]
    observations.append(dict(document=state['di'],baseline_array_offset=8,slot=key[0],component=key[1],access_count=len(events),stores=sum(e['store'] for e in events),loads=sum(not e['store'] for e in events),accesses=[dict(position=e['position'],store=e['store'],width=e['width'],instruction=state['lines'][e['position']].strip()) for e in events]))
source=subprocess.check_output(['git','show','cdbe6c87b9:kprog/scalar_payload_layout.py'],cwd='/workspaces/repository',text=True,stdin=subprocess.DEVNULL)
needle='        selected = set(sorted(selected)'
assert source.count(needle)==1
source=source.replace(needle,'        capture(locals())\n'+needle)
namespace=dict(capture=capture)
exec(compile(source,'baseline-component-observation','exec'),namespace)
with gzip.open('/workspaces/kprog-raw/xlsframe79/pre-layout.mir.gz','rt') as f:documents=f.read().split('\n---\n')
_,reports=namespace['layout_scalar_payloads'](documents,machine_blocks,register_effects)
result=dict(request='post-LSEu4v',evidence='Baseline B at cdbe6c87b9 has payload offset 8 at B6408, followed by the recorded B6416 refusal. This diagnostic independently enumerates baseline layout offsets on retained pre-layout input 0ea82ca30a.',baseline_reports=reports,observations=observations)
(root/'discriminator-analysis.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(dict(observations=[{k:v for k,v in row.items() if k!='accesses'} for row in observations])))
