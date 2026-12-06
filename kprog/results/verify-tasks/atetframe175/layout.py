from pathlib import Path
import re,json,sys
r=Path('/workspaces/kprog-raw/atetframe175')
scratch=Path('/var/tmp/kprog-tmp/atetframe175')
base=scratch/'generate/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA/generated'
layout=(scratch/'layout.mir').read_text()
head=layout.split('body:             |',1)[0]
slots=[]
for item in re.findall(r'^  - \{ id: .*?\}',head,re.M|re.S):
 ident=re.search(r'id: (\d+)',item);off=re.search(r'offset: (-?\d+)',item);size=re.search(r'size: (\d+)',item)
 if ident and off and size and int(off[1])<0: slots.append(dict(slot=int(ident[1]),offset=int(off[1]),size=int(size[1])))
slots=sorted(slots,key=lambda c:c['offset'])[:8]
ordered=(base/'trusted_arm64.bpf.ordered.mir').read_text().split('body:             |',1)[1]
block=None
for line in ordered.splitlines():
 m=re.match(r'  bb\.(\d+)',line)
 if m:block=int(m[1])
 for item in slots:
  if re.search(r'%stack\.'+str(item['slot'])+r'(?!\d)',line):
   item.setdefault('references',[]).append(dict(block=block,line=line.strip()))
payload=dict(candidate='914f70a9765aa366e427030052aa9bb68f94fe1f',request='post-BZEDvA',frame=json.loads((r/'frame.json').read_text()),deepest_cells=slots)
(r/'layout.json').write_text(json.dumps(payload,indent=2)+'\n')
print(json.dumps(dict(frame=payload['frame'],deepest_cells=[{k:v for k,v in c.items() if k!='references'} for c in slots])))
