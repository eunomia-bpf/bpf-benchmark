from pathlib import Path
import re,json,collections,bisect
R=Path('/workspaces/kprog-raw/aframe323');S=Path('/var/tmp/kprog-tmp/aframe323')
def analyze(task,mir):
 source=Path('/var/tmp/kprog-tmp')/task/'generated-source.bpf.c'
 address=None; native={}
 for n,line in enumerate(source.open(),1):
  m=re.match(r'arm64_l_([0-9a-f]+):',line)
  if m:address=int(m[1],16)
  native[n]=hex(address) if address is not None else None
 meta={};slots=[];refs=[];stack=False
 for line in mir.open():
  m=re.match(r'\s*!(\d+) = (.*)',line)
  if m and ('!DILocation(' in m[2] or '!DILexicalBlock' in m[2] or '!DISubprogram(' in m[2] or '!DIFile(' in m[2]):meta[int(m[1])]=m[2]
  if line.startswith('stack:'):stack=True
  if stack and 'type: spill-slot' in line:
   m=re.search(r'id: (\d+).*offset: (-?\d+), size: (\d+)',line)
   if m:slots.append(dict(index=int(m[1]),offset=int(m[2]),bytes=int(m[3])))
  if 'debug-location' in line or '$r10,' in line:
   m=re.search(r'\b(STD|STW|STH|STB|LDD|LDW|LDH|LDB)\b.*\$r10, (-?\d+)',line)
   if m:
    d=re.search(r'debug-location !(\d+)',line)
    refs.append((int(m[2]),m[1],int(d[1]) if d else None))
 def file_for(scope):
  seen=set()
  while scope is not None and scope not in seen:
   seen.add(scope);v=meta.get(scope,'')
   m=re.search(r'filename: "([^"]+)"',v)
   if m:return m[1]
   m=re.search(r'file: !(\d+)',v) or re.search(r'scope: !(\d+)',v)
   scope=int(m[1]) if m else None
 def location(n):
  chain=[];seen=set()
  while n is not None and n not in seen:
   seen.add(n);v=meta.get(n,'');ln=re.search(r'line: (\d+)',v);sc=re.search(r'scope: !(\d+)',v)
   if ln:
    line=int(ln[1]);f=file_for(int(sc[1])) if sc else None
    chain.append(dict(line=line,file=f,native_pc=native.get(line) if f and f.endswith('trusted_arm64.bpf.c') else None))
   m=re.search(r'inlinedAt: !(\d+)',v);n=int(m[1]) if m else None
  return chain
 by_offset=collections.defaultdict(list)
 for off,op,d in refs:by_offset[off].append((op,location(d)))
 for slot in slots:
  uses=by_offset[slot['offset']];origins=collections.Counter();missing=0
  for op,locs in uses:
   pcs=[l['native_pc'] for l in locs if l['native_pc'] is not None]
   if pcs:origins[pcs[-1]]+=1
   else:missing+=1
  slot.update(accesses=len(uses),stores=sum(op.startswith('ST') for op,_ in uses),loads=sum(op.startswith('LD') for op,_ in uses),native_origins=[dict(pc=k,accesses=v) for k,v in origins.most_common()],unmapped_accesses=missing,source_samples=[dict(operation=op,locations=loc) for op,loc in uses[:3]])
 return dict(input=str(mir),source=str(source),spill_bytes=sum(s['bytes'] for s in slots),spill_slots=len(slots),slots=slots)
report={'ba172398b5':analyze('aframe315',S/'baseline.mir'),'da2589bfe6-plus-instcombine':analyze('aframe322',S/'combined.mir')}
(R/'spill-origins.json').write_text(json.dumps(report,indent=2)+'\n')
for name,result in report.items():
 print(name,result['spill_slots'],'slots',result['spill_bytes'],'bytes')
 for s in sorted(result['slots'],key=lambda s:s['accesses'],reverse=True)[:3]:
  print(' offset',s['offset'],'accesses',s['accesses'],'origins',s['native_origins'][:4])
