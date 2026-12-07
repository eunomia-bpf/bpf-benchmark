import gzip,re,json,collections
from pathlib import Path
raw=Path('/workspaces/kprog-raw/aframe297');f=json.loads((raw/'retained-stack-live.json').read_text())['functions'][0]
slots={o['id'] for o in f['direct_only_peak']['objects'] if not o['pinned'] and o['id']>=1369};records={i:dict(id=i,stores=0,constant_stores=0,constants=collections.Counter(),first=None) for i in slots};regs={};index=0
with gzip.open('/workspaces/kprog-raw/aframe291/codegen.log.gz','rt') as stream:
 for no,line in enumerate(stream,1):
  if line.startswith('bb.'):regs={}
  code=line.split(', debug-location')[0].split(' :: ')[0].strip()
  if re.match(r'\s+(?:\$r\d+ = |[A-Z][A-Za-z_0-9]* )',line):index+=1
  m=re.match(r'\$(r|w)(\d+) = (.*)',code)
  if m:
   r=int(m[2]);expr=m[3];constant=re.match(r'(?:MOV_ri(?:_32)?|LD_imm64) (-?\d+)$',expr)
   regs[r]=dict(operation=expr[:180],constant=int(constant[1]) if constant else None,instruction=index,log_line=no)
  m=re.match(r'ST[BHWD](?:32)?(?:_imm)? (.*?), %stack\.(\d+),',code)
  if m and int(m[2]) in slots:
   rec=records[int(m[2])];rec['stores']+=1;register=re.search(r'\$(?:r|w)(\d+)',m[1]);definition=regs.get(int(register[1])) if register else None
   c=definition['constant'] if definition else None
   if not register:
    try:c=int(m[1])
    except ValueError:pass
   if c is not None:rec['constant_stores']+=1;rec['constants'][c]+=1
   if rec['first'] is None:rec['first']=dict(instruction=index,log_line=no,operation=code[:180],local_definition=definition)
  if code.startswith('JAL') or code.startswith('CALL'):
   for r in range(6):regs.pop(r,None)
result=dict(input='/workspaces/kprog-raw/aframe291/codegen.log.gz',method='same-basic-block immediate definitions at stores, diagnostic witnesses; no cross-block value inference',objects=list(records.values()))
(raw/'spill-definitions.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(dict(slots=len(records),stores=sum(r['stores'] for r in records.values()),local_constant_stores=sum(r['constant_stores'] for r in records.values()),all_constant_slots=[i for i,r in records.items() if r['stores'] and r['stores']==r['constant_stores']])))
