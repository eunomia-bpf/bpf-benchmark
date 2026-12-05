from pathlib import Path
import gzip,re,json,collections
raw=Path('/workspaces/kprog-raw/xlsframe4')
s=gzip.open('/workspaces/kprog-raw/xlsframe3/post-LSEu4v.packed.mir.gz','rt').read();head,body=s.rsplit('body:             |',1)
slots=[(int(m[1]),int(m[2]),int(m[3])) for m in re.finditer(r'^  - \{ id: (\d+),[^\n]*type: spill-slot,[^\n]*size: (\d+), alignment: (\d+),',head,re.M)]
uses=collections.defaultdict(list)
for line in body.splitlines():
 for n in set(map(int,re.findall(r'%stack\.(\d+)',line))):uses[n].append(line.strip())
c=gzip.open('/workspaces/kprog-raw/xlsframe1/post-LSEu4v.bpf.c.gz','rt').read().splitlines()
locs={int(n):int(line) for n,line in re.findall(r'^  !(\d+) = .*?DILocation\(line: (\d+)',head,re.M)}
rows=[]
for index,(slot,size,alignment) in enumerate(slots):
 seq=uses[slot];ops=collections.Counter(re.sub(r'^.*? = ','',x).split()[0] for x in seq);locations=[]
 for x in seq:
  m=re.search(r'debug-location !(\d+)',x)
  if m and int(m[1]) in locs:
   n=locs[int(m[1])];label=next((x for x in reversed(c[:n]) if re.fullmatch(r'x86_l_[0-9a-f]+:',x)),None)
   locations.append(dict(line=n,label=label,source=c[n-1]))
 row=dict(frame_slot=index,machine_slot=slot,size=size,alignment=alignment,uses=len(seq),operations=dict(ops),samples=seq[:3],locations=locations[:6]);rows.append(row)
(raw/'slot-map.json').write_text(json.dumps(rows,indent=2))
for row in rows[-6:]:print(json.dumps(row))
print('four-byte-only',[(r['machine_slot'],r['size'],r['operations']) for r in rows if set(r['operations'])<={'STW32','LDW32'}])
