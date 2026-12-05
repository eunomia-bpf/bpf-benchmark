import ast,gzip,sys,json
from pathlib import Path
sys.path.insert(0,'/workspaces/repository/kprog');import verifier_shaping as v
r=Path('/workspaces/kprog-raw/atetframe27');tree=ast.parse((r/'extend.py').read_text());f=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='f' for t in n.targets))
needle='                    if value and value[0] != slot and replacements is not None:'
f=f.replace(needle,"                    if replacements is not None and slot in targetslots and (not value or value[0] == slot):\n                        audit.append(dict(block=number, line=index, slot=slot, width=width, instruction=line.strip(), incoming_fact=state.get(slot)))\n"+needle)
rows=[]
for request,slots in [('BZEDvA',{459,460,461}),('JJoagQ',{454,455,456})]:
 ns=dict(vars(v),audit=[],targetslots=slots);exec(f,ns)
 p=Path('/workspaces/kprog-raw/atetframe26/mir')/(request+'.mir.gz')
 for doc in gzip.decompress(p.read_bytes()).decode().split('\n---\n'):
  if 'body:             |' in doc:out,rec=ns['recompute_frame_values'](doc)
 evidence=ns['audit'];row=dict(request=request,remaining_reads=len(evidence),slots={str(s):dict(reads=sum(x['slot']==s for x in evidence),examples=[x for x in evidence if x['slot']==s][:3]) for s in slots});rows.append(row);(r/'remaining-read-evidence.json').write_text(json.dumps(rows,indent=2)+'\n');print(request,'unrecomputed reads',len(evidence),flush=True)
