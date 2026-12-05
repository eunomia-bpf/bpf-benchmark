from pathlib import Path
from collections import defaultdict
import json,re
raw=Path('/workspaces/kprog-raw/copyhelper88');base=Path('/var/tmp/kprog-tmp/copyhelper87/generation')
p=next(base.glob('*post-fg2gAp/generated/trusted_x86.bpf.before.mir'))
s=p.read_text();source=p.with_name('trusted_x86.bpf.c').read_text().splitlines();wanted={};pc=None
for n,line in enumerate(source,1):
 m=re.search(r'/\* (0x[0-9a-f]+):',line)
 if m:pc=m[1]
 if pc in ['0x1330','0x43a9','0x458b','0x4752']:wanted[n]=pc
locs={int(m[1]):int(m[2]) for m in re.finditer(r'!(\d+) = (?:distinct )?!DILocation\(line: (\d+)',s)}
ids={i:wanted[n] for i,n in locs.items() if n in wanted}
output=defaultdict(list);block=None
for line in s.split('body:             |',1)[1].splitlines():
 m=re.match(r'  (bb\.\d+[^:]*):',line)
 if m:block=m[1]
 m=re.search(r'debug-location !(\d+)',line)
 if m and int(m[1]) in ids:
  output[ids[int(m[1])]].append(dict(block=block,instruction=line.strip(),slots=re.findall(r'%stack\.(\d+)',line)))
(raw/'before-mir-sites.json').write_text(json.dumps(dict(source=str(p),sites=dict(output)),indent=2)+'\n')
print('MIR target instruction counts:', {k:len(v) for k,v in output.items()})
for k,v in output.items():print(k,'stack slots',sorted({slot for x in v for slot in x['slots']},key=int))
