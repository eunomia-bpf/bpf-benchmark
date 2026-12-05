import re,json
from pathlib import Path
root=Path('/var/tmp/kprog-tmp/arange47/diagnostic-gen')
report={}
for request in root.glob('*'):
 paths=list(request.glob('generated/*.before.mir'))
 if not paths:paths=list(request.glob('cache/*/generated/*.before.mir'))
 if not paths:continue
 path=paths[0];text=path.read_text();docs=text.split('\n---\n');summary=[]
 for doc in docs:
  if 'body:             |' not in doc:continue
  head,body=doc.split('body:             |',1);name=re.search(r'^name: +(.+)',head,re.M)
  table=head.split('stack:',1)[-1].split('callSites:',1)[0]
  decls=re.findall(r'^  - \{ id: (\d+),([\s\S]*?)\}\n',table,re.M)
  slots=[]
  references={}
  for line in body.splitlines():
   for n in set(re.findall(r'%stack\.(\d+)',line)):
    references.setdefault(n,[]).append(line.strip())
  for n,record in decls:
   m=re.search(r'size: (\d+)',record)
   if not m:continue
   size=int(m[1]);refs=references.get(n,[])
   slots.append(dict(id=int(n),size=size,declaration=' '.join(record.split()),references=len(refs),first=refs[:2]))
  calls=[];lines=body.splitlines()
  for i,line in enumerate(lines):
   if re.search(r'@(bpf_iter_num_(?:new|next|destroy))',line):
    calls.append(dict(call=line.strip(),nearby=[x.strip() for x in lines[max(0,i-24):i+25] if '%stack.' in x]))
  summary.append(dict(name=name[1] if name else '',slots=slots,frame_bytes=sum(s['size'] for s in slots),iterator_calls=calls))
 report[request.name]=dict(mir=str(path),documents=summary)
out=Path('/workspaces/kprog-raw/arange47/slot-evidence.json');out.write_text(json.dumps(report,indent=2)+'\n')
for request,r in report.items():
 for d in r['documents']:print(request,d['name'],'slots',len(d['slots']),'bytes',d['frame_bytes'],'iterator_calls',len(d['iterator_calls']))
