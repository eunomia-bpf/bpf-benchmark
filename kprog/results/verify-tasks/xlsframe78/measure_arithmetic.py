from pathlib import Path
import gzip,sys,json,re,collections
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xlsframe78/kprog')
from scalar_payload_layout import layout_scalar_payloads
from verifier_shaping import machine_blocks,register_effects
out=Path('/workspaces/kprog-raw/xlsframe78');reports=[]
def capture(d):
 if 'full_scalars' not in d:return trace
 components=d['components'];proven=d['scalar_stores'];ls=d['lines'];unsafe=d['unsafe']; rows=[];sources=collections.Counter()
 for key,es in components.items():
  if not all(e['width']==8 for e in es):continue
  stores=[]
  for e in es:
   if not e['store']:continue
   pos=e['position'];reg=e['match'][2];defn=None;block=None
   for j in range(pos-1,-1,-1):
    if re.match(r'  bb\.',ls[j]):block=ls[j].strip();break
    if int(reg) in register_effects(ls[j])[1]:defn=ls[j].strip();break
   if pos not in proven:sources[defn or 'entry value']+=1
   stores.append(dict(position=pos,register=int(reg),numeric=pos in proven,local_definition=defn,block=block))
  rows.append(dict(slot=key[0],root=key[1],uninitialized=key[1] in unsafe,local_numeric=key in d['full_scalars'],accesses=len(es),stores=stores))
 reports.append(dict(document=d['di'],full_components=len(rows),locally_proven=len(d['full_scalars']),unproved_store_sources=sources.most_common(),components=rows))
s=gzip.open('/workspaces/kprog-raw/xlsframe69/related.mir.gz','rt').read().replace('@__kprog_scalar_spills','@__kprog_existing_scalar_spills')
ns={};src=Path('/var/tmp/kprog-worktrees/kprog-xlsframe78/kprog/scalar_payload_layout.py').read_text().replace('        selected |= full_scalars','        capture(locals())\n        selected |= full_scalars');ns['capture']=capture;exec(compile(src,'diagnostic-layout','exec'),ns);layout_scalar_payloads=ns['layout_scalar_payloads']
result,layout=layout_scalar_payloads(s.split('\n---\n'),machine_blocks,register_effects)

(out/'arithmetic-coverage.json').write_text(json.dumps(dict(input='xlsframe69/related.mir.gz; existing scalar array symbol renamed for diagnostics only',reports=reports,layout=layout),indent=2)+'\n')
for r in reports:print(json.dumps({k:v for k,v in r.items() if k!='components' and k!='unproved_store_sources'}));print(json.dumps(r['unproved_store_sources'][:10]))
