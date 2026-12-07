from pathlib import Path
import collections,re,json,struct
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/copyhelper218/diagnostic')
b=Path('/workspaces/kprog-raw/copyhelper217/gen-v2/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp/trusted_x86.bpf.o')
with b.open('rb') as f:
 e=ELFFile(f);d=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',d);strings=d[h[3]+h[6]:h[3]+h[6]+h[7]]
 def s(o):return strings[o:].split(b'\0',1)[0].decode(errors='replace')
 d=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',d);off=h[3]+h[6];end=off+h[7];rec=struct.unpack_from('<I',d,off)[0];off+=4;entries=[]
 while off<end:
  section,n=struct.unpack_from('<II',d,off);off+=8
  for _ in range(n):
   insn,file,line,col=struct.unpack_from('<IIII',d,off);off+=rec
   if s(section)=='kprobe/trusted':entries.append(dict(B=insn//8,file=s(file),source_line=s(line),C_line=col>>10))
 source_map=json.loads(Path('/workspaces/kprog-raw/copyhelper218/rendered-source-map.json').read_text())
 def mapb(n):
  rows=[x for x in entries if x['B']<=n]
  row=dict(rows[-1]) if rows else {}
  row['B']=n
  file=Path(row.get('file','/nonexistent'))
  if file.exists():
   source=file.read_text().splitlines()
   for line in reversed(source[:row['C_line']]):
    m=re.search(r'/\* 0x([0-9a-f]+):|x86_l_([0-9a-f]+):',line)
    if m:row['P']='0x'+(m[1] or m[2]);break
  candidates=source_map.get(row.get('source_line','').strip(),[])
  row['P_candidates']=candidates
  labels=[]
  for ent in entries:
   match=re.match(r'x86_l_([0-9a-f]+):',ent['source_line'])
   if match and ent['C_line']<=row.get('C_line',0):labels.append((ent['C_line'],int(match[1],16)))
  if labels:
   low=max(labels)[1];eligible=[v for v in candidates if int(v,16)>=low]
   if eligible:row['P']=min(eligible,key=lambda v:int(v,16))
  if len(candidates)==1:row['P']=candidates[0]
  return row
counts=collections.Counter();inst={};pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)');p=R/'full-state.log'
with p.open('rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if m:n=int(m[1]);counts[n]+=1;inst.setdefault(n,line.strip().split(';')[0].strip())
top=counts.most_common(12);samples={n:[] for n,c in top};seen={n:set() for n,c in top}
with p.open('rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if not m or int(m[1]) not in samples:continue
  n=int(m[1]);state=line.split(';',1)[1].strip() if ';' in line else ''
  if state and state not in seen[n] and len(seen[n])<32:seen[n].add(state);samples[n].append(state)
report=dict(diagnostic_only=True,indexed_verdict_unchanged=True,request='post-fg2gAp',source_commit='0ec4d58a2f4b6fbdf48391c1b8ff0b4f21f1937c',log_bytes=p.stat().st_size,captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),hotspots=[dict(**mapb(n),visits=c,instruction=inst[n],sample_states=samples[n]) for n,c in top])
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
print('captured',report['captured_instruction_visits'],'distinct',report['distinct_instructions'])
for h in report['hotspots'][:6]:print('B'+str(h['B']),'visits',h['visits'],'P',h.get('P'),h['source_line'][:90])
