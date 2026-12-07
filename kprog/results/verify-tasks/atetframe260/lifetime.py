import bisect,collections,json,struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/atetframe260');O=Path('/workspaces/kprog-raw/atetframe257');m=json.loads((O/'source-map.json').read_text());rows=m['sections'][m['main']];starts=[x['B'] for x in rows]
def loc(n):return rows[bisect.bisect_right(starts,n)-1]
rec=json.loads((O/'load-results.json').read_text())[0]
with open(rec['B'],'rb') as f:data=ELFFile(f).get_section_by_name(m['main']).data()
ops={n:struct.unpack_from('<BBhi',data,n*8) for n in range(len(data)//8)};sizes={0:4,8:2,16:1,24:8}
def nexts(n):
 op,reg,off,imm=ops[n]
 if op==0x95 or (op==0x85 and imm==-1):return []
 if op==0x05:return [n+1+off]
 if op==0x06:return [n+1+imm]
 if op&7 in (5,6) and op&0xf0 not in (0x80,0x90):return [n+1,n+1+off]
 return [n+(2 if op==0x18 else 1)]
def trace(start):
 todo=[start];seen=set();events=[]
 while todo:
  n=todo.pop()
  if n in seen or n not in ops:continue
  seen.add(n);op,reg,off,imm=ops[n];d=reg&15;s=reg>>4;c=op&7
  if ((c==1 and s==10) or (c in (2,3) and d==10)) and off<=-192<off+sizes[op&24]:
   events.append(dict(B=n,event='read' if c==1 else 'write',source=loc(n)));continue
  nxt=nexts(n)
  if not nxt:events.append(dict(B=n,event='exit-or-unsupported',source=loc(n)))
  todo.extend(nxt)
 return dict(visited=len(seen),first_direct_events=sorted(events,key=lambda x:x['B']))
out={str(b):trace(b) for b in [18875,18947]};(R/'fp192-first-events.json').write_text(json.dumps(out,indent=2)+'\n')
for n,d in out.items():print('checkpoint',n,'visited',d['visited'],'events',[(e['B'],e['event'],e['source'].get('P')) for e in d['first_direct_events']])
