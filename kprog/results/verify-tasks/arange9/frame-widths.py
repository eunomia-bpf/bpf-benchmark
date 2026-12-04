from pathlib import Path
import re,sys,json,collections
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-arange7/kprog')
from verifier_shaping import local_u32_stores,narrow_scalar_storage
T=Path('/var/tmp/kprog-tmp/arange9-source');s=(T/'frame.before.mir').read_text();h,b=s.split('body:             |',1)
proven=local_u32_stores(b);decl={int(m[1]):dict(type=m[2],size=int(m[3])) for m in re.finditer(r'^  - \{ id: (\d+),[^\n]*type: ([^,]+), offset: 0, size: (\d+), alignment: \d+,',h,re.M)}
refs=collections.defaultdict(list)
for line in b.splitlines():
 for slot in set(map(int,re.findall(r'%stack\.(\d+)',line))):refs[slot].append(line.strip())
results=[]
for slot,d in decl.items():
 normalized=[re.sub(r', implicit-def \$r\d+(?=, debug-location| ::|$)','',x.split(' ::')[0]) for x in refs[slot]]
 direct=r'\s*(?:STW32 (?:killed )?\$w\d+, |(?:dead )?\$w\d+ = LDW32 )%stack\.'+str(slot)+r', 0(?:, debug-location !\d+)?'
 full=r'\s*(?:STD (?:killed )?\$r\d+, |(?:dead )?\$r\d+ = LDD )%stack\.'+str(slot)+r', 0(?:, debug-location !\d+)?'
 if normalized and all(re.fullmatch(direct,x) or slot in proven and re.fullmatch(full,x) for x in normalized):results.append(dict(slot=slot,**d,local_u32=slot in proven,uses=normalized[:3]))
print(json.dumps(dict(proven_u32_slots=sorted(proven),narrowable=results),indent=2));Path('/workspaces/kprog-raw/arange8/frame-widths.json').write_text(json.dumps(dict(proven_u32_slots=sorted(proven),narrowable=results),indent=2)+'\n')
