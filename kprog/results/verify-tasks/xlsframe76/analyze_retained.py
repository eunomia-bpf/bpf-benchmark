from pathlib import Path
import gzip,re,json,sys
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xlsframe76/kprog')
from verifier_shaping import machine_blocks,register_effects
p=Path('/workspaces/kprog-raw/xlsframe69/related.mir.gz')
s=gzip.open(p,'rt').read();docs=s.split('\n---\n');d=next(d for d in docs if 'body:             |' in d);body=d.split('body:             |',1)[1]
counts={};sites=[]
for n,b in machine_blocks(body).items():
 lines=b['lines']
 for i,line in enumerate(lines):
  m=re.match(r'\s*\$w(\d+) = LDW32 %stack\.(\d+), 0',line)
  if not m:continue
  reg,slot=map(int,m.groups());tracked={reg:False}
  for text in lines[i+1:]:
   branch=re.match(r'\s*J(?:EQ|NE)_ri_32 (?:killed )?\$w(\d+), 4,',text)
   if branch and tracked.get(int(branch[1])):
    counts[slot]=counts.get(slot,0)+1;sites.append(dict(block=n,slot=slot));break
   copy=re.match(r'\s*\$[rw](\d+) = (?:COPY|MOV_rr(?:_32)?) (?:killed )?\$[rw](\d+)(?:,|$)',text)
   mask=re.match(r'\s*\$w(\d+) = AND_ri_32 (?:killed )?\$w(\d+), 255(?:,|$)',text)
   destination=None;value=None
   if copy and int(copy[2]) in tracked:destination,value=int(copy[1]),tracked[int(copy[2])]
   elif mask and int(mask[2]) in tracked:destination,value=int(mask[1]),True
   for r in register_effects(text)[1]:tracked.pop(r,None)
   if destination is not None:tracked[destination]=value
   if not tracked:break
out=dict(source=str(p),purpose='local discriminator use sites in retained pre-layout diagnostic MIR',slots=counts,sites=len(sites),first_sites=sites[:12]);Path('/workspaces/kprog-raw/xlsframe76/retained-use-sites.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(dict(slots=len(counts),sites=len(sites))))
