import gzip,json,re,sys,collections
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xsweeprest10/kprog')
import verifier_shaping as v
s=Path('/var/tmp/kprog-tmp/xsweeprest7/retained-intermediates/trusted_x86.bpf.packed.mir').read_text()
d=next(x for x in s.split('\n---\n') if 'body:             |' in x)
blocks=v.machine_blocks(d.split('body:             |')[1]); parents={n:set() for n in blocks}
for n,b in blocks.items():
 for t in b['successors']:parents[t].add(n)
evidence=json.loads(gzip.decompress(Path('/workspaces/kprog-raw/xsweeprest9/instruction-evidence.json.gz').read_bytes()))
reports=[]
for slot in evidence['slots']:
 starts=[{'block':15,'index':76},{'block':531,'index':5}] if slot['slot']==662 else [{'block':0,'index':64}]
 reads=[x for x in slot['sites'] if x['operation']=='reload' and any(st in x['reaching_stores'] for st in starts)]
 pending=[(x['block'],x['index']) for x in reads];seen=set();used={}; boundaries=[]
 while pending:
  n,end=pending.pop()
  if (n,end) in seen:continue
  seen.add((n,end));stop=-1
  for i in range(end-1,-1,-1):
   line=blocks[n]['lines'][i]
   if re.search(r'STD .*%stack\.'+str(slot['slot'])+r', 0',line): stop=i;boundaries.append((n,i));break
   if line.lstrip().startswith(('DBG_','liveins:','successors:')):continue
   a,b=v.register_effects(line)
   for reg in (a|b)&{6,7,8,9}:used.setdefault(reg,(n,i,line.strip()))
  if stop<0:pending.extend((p,len(blocks[p]['lines'])) for p in parents[n])
 reports.append(dict(slot=slot['slot'],reads=len(reads),positions=len(seen),boundaries=sorted(set(boundaries)),conflicts=used))
Path('/workspaces/kprog-raw/xsweeprest10/register-conflicts.json').write_text(json.dumps(reports,indent=2))
for r in reports:print(r)
