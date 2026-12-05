from pathlib import Path
import gzip,re,json
rows=[]
for req,targets in [('BZEDvA',{459,460,461}),('JJoagQ',{454,455,456})]:
 text=gzip.decompress((Path('/workspaces/kprog-raw/atetframe26/mir')/(req+'.mir.gz')).read_bytes()).decode()
 body=text.split('body:             |',1)[1];block=None;ix=0;evidence=[];counts={}
 for line in body.splitlines():
  m=re.match(r'  bb\.(\d+)[^:]*:',line)
  if m:block=int(m[1]);ix=0
  for slot in targets:
   if re.search(r'%stack\.'+str(slot)+r'(?:\.|\b)',line):
    kind='partial-store' if re.search(r'\bSTW(?:32|_imm)\b',line) else 'full-store' if re.search(r'\bSTD(?:_imm)?\b',line) else 'read'
    key=f'{slot}:{kind}';counts[key]=counts.get(key,0)+1
    if counts[key]<=2:evidence.append(dict(block=block,line=ix,slot=slot,kind=kind,instruction=line.strip(),written_bytes=[0,4] if kind=='partial-store' else [0,8] if kind=='full-store' else None,untouched_bytes=[4,8] if kind=='partial-store' else None))
  ix+=1
 rows.append(dict(request=req,counts=counts,evidence=evidence))
Path('/workspaces/kprog-raw/atetframe29/partial-store-evidence.json').write_text(json.dumps(rows,indent=2)+'\n')
for r in rows:print(r['request'],r['counts'])
