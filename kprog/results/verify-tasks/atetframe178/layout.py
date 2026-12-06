from pathlib import Path
import re,json
r=Path('/workspaces/kprog-raw/atetframe178')
scratch=Path('/var/tmp/kprog-tmp/atetframe178')
base=scratch/'generate-selected/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA/generated'
layout=(scratch/'layout.mir').read_text()
head=layout.split('body:             |',1)[0]
slots=[]
ordered_document=(base/'trusted_arm64.bpf.ordered.mir').read_text()
ordered_head,ordered=ordered_document.split('body:             |',1)
original_ids=list(map(int,re.findall(r'^  - \{ id: (\d+),',ordered_head,re.M)))
for item in re.findall(r'^  - \{ id: .*?\}',head,re.M|re.S):
 ident=re.search(r'id: (\d+)',item);off=re.search(r'offset: (-?\d+)',item);size=re.search(r'size: (\d+)',item)
 if ident and off and size and int(off[1])<0:
  compact=int(ident[1]);slots.append(dict(slot=original_ids[compact],compacted_slot=compact,offset=int(off[1]),size=int(size[1]),stores=0,loads=0,values=[]))
by_slot={c['slot']:c for c in slots}
block=None; definitions={};ir_values=[]
for line in ordered.splitlines():
 m=re.match(r'  bb\.(\d+)',line)
 if m: block=int(m[1]);definitions={};ir_values=[]
 ir_values+=re.findall(r'%ir\.([A-Za-z0-9_.]+)',line)
 for slot in map(int,re.findall(r'%stack\.(\d+)',line)):
  if slot not in by_slot:continue
  item=by_slot[slot]
  if line.lstrip().startswith('ST'):
   item['stores']+=1
   if len(item['values'])<4:
    regs=re.findall(r'\$[rw]\d+',line)
    value=dict(block=block,store=line.strip(),definition=definitions.get(regs[0][2:] if regs else '', 'live-in'),ir_values=ir_values[-4:])
    item['values'].append(value)
  else:item['loads']+=1
 m=re.match(r'\s*\$[rw](\d+) =',line)
 if m: definitions[m[1]]=line.strip()
slots.sort(key=lambda c:c['offset'])
payload=dict(candidate=(r/'candidate.txt').read_text().strip(),request='post-BZEDvA',frame=json.loads((r/'frame.json').read_text()),remaining_cells=slots)
(r/'layout.json').write_text(json.dumps(payload,indent=2)+'\n')
print(json.dumps(dict(frame=payload['frame'],remaining_cells=len(slots),beyond_512=[c['slot'] for c in slots if c['offset'] < -512])))
