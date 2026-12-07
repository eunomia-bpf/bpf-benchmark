from pathlib import Path
from elftools.elf.elffile import ELFFile
import re,json,struct,collections
R=Path('/workspaces/kprog-raw/copyhelper225/diagnostic')
B=Path('/workspaces/kprog-raw/copyhelper224/gen-v2/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp/trusted_x86.bpf.o')
with B.open('rb') as f:
 elf=ELFFile(f);b=elf.get_section_by_name('.BTF').data();e=elf.get_section_by_name('.BTF.ext').data();code=elf.get_section_by_name('kprobe/trusted').data()
 h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def string(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
 eh=struct.unpack_from('<HBBIIIII',e);start=eh[3]+eh[6];end=start+eh[7];size=struct.unpack_from('<I',e,start)[0];at=start+4;records=[]
 while at<end:
  sec,n=struct.unpack_from('<II',e,at);at+=8
  for _ in range(n):
   off,file,line,lc=struct.unpack_from('<IIII',e,at);at+=size
   if string(sec)=='kprobe/trusted':records.append(dict(B=off//8,file=string(file),C_line=lc>>10,source_line=string(line)))
def mapb(n):
 i=max((i for i,r in enumerate(records) if r['B']<=n),default=0)
 r=records[i];near=records[max(0,i-10):i+3];ps=[]
 for x in near:
  ps.extend(re.findall(r'0x[0-9a-f]+',x['source_line']))
 return dict(B=n,location=r,native_context=near,P_candidates=list(dict.fromkeys(ps)))
heads=set()
for n in range(len(code)//8):
 op,regs,off,imm=struct.unpack_from('<BBhi',code,n*8)
 if op&7 in (5,6) and op&0xf0 not in (0x80,0x90) and off<0: heads.add(n+1+off)
counts=collections.Counter();inst={};pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
with (R/'full-state.log').open('rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if m:
   n=int(m[1]);counts[n]+=1;inst.setdefault(n,line.strip().split(';')[0].strip())
top=[(n,c) for n,c in counts.most_common() if n in heads][:12]
if not top: top=counts.most_common(12)
samples={n:[] for n,c in top};seen={n:set() for n,c in top};tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
with (R/'full-state.log').open('rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if not m or int(m[1]) not in samples:continue
  n=int(m[1]);state=line.split(';',1)[1].strip() if ';' in line else ''
  if state and state not in seen[n] and len(seen[n])<120:seen[n].add(state);samples[n].append(state)
report=dict(diagnostic_only=True,indexed_verdict_unchanged=True,request='post-fg2gAp',source_commit='c97390d3c7aa394be56c2f8b65ebd9275559236f',log_bytes=(R/'full-state.log').stat().st_size,captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),most_visited=counts.most_common(12),hotspots=[])
for n,c in top:
 values=collections.defaultdict(set)
 for state in samples[n]:
  matches=list(tokens.finditer(state))
  for i,m in enumerate(matches):values[m[1]].add(state[m.end():matches[i+1].start() if i+1<len(matches) else len(state)].strip())
 differing={k:sorted(v) for k,v in values.items() if len(v)>1}
 report['hotspots'].append(dict(**mapb(n),visits=c,instruction=inst[n],sample_states=samples[n],differing=differing))
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
small=dict(report);small['hotspots']=[{k:v for k,v in h.items() if k not in ('sample_states','differing','native_context')}|dict(differing_registers_or_slots=list(h['differing'])) for h in report['hotspots']]
(R/'summary.json').write_text(json.dumps(small,indent=2)+'\n')
print('captured visits',report['captured_instruction_visits'],'distinct',report['distinct_instructions'])
for h in small['hotspots'][:3]:print('B'+str(h['B']),'visits',h['visits'],'P',','.join(h['P_candidates']),'varying',','.join(h['differing_registers_or_slots']))
