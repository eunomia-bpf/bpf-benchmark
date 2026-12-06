from pathlib import Path
import json,collections,bisect,struct
from elftools.elf.elffile import ELFFile
ns={};exec(Path('/workspaces/kprog-raw/xframe112/trace-liveness-long-jumps.py').read_text().split('out=[]')[0],ns)
ins=ns['ins'];effects=ns['effects'];out=[]
for off in (-336,-448,-304,-264,-296,-368):
 q=collections.deque([152580]);seen=set();uses=set();defs=set()
 while q:
  n=q.popleft()
  if n in seen or not 0<=n<len(ins):continue
  seen.add(n);op,rs,ioff,imm=ins[n];cl=op&7;size={0:4,8:2,16:1,24:8}[op&24]
  if cl==1 and rs>>4==10 and ioff<off+8 and off<ioff+size:uses.add(n);continue
  if cl in (2,3) and rs&15==10 and ioff<=off and ioff+size>=off+8:defs.add(n);continue
  q.extend(effects(n)[2])
 stores=[]
 for n,(op,rs,ioff,imm) in enumerate(ins[:152580]):
  if op&7 in (2,3) and rs&15==10 and ioff==off:stores.append(n)
 out.append(dict(offset=off,first_reads=sorted(uses),first_writes=sorted(defs),visited=len(seen),preceding_stores=stores[-12:]))
Path('/workspaces/kprog-raw/xframe112/spill-liveness-long-jumps.json').write_text(json.dumps(out,indent=2)+'\n')
for r in out:print(r)
