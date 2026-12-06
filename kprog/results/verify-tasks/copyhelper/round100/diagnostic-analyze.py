from pathlib import Path
from elftools.elf.elffile import ELFFile
import collections,re,json,bisect,struct,datetime
R=Path('/workspaces/kprog-raw/copyhelper100/diagnostic')
B=Path('/workspaces/kprog-raw/copyhelper98/u32/gen/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp/trusted_x86.bpf.o')
source=Path('/var/tmp/kprog-tmp/copyhelper100/source/trusted_x86.bpf.c')
pat=re.compile(rb'^(\d+): \(([a-f0-9]{2})\) (.*)')
def lines():
 with (R/'full-state.log').open('rb') as f:
  while True:
   line=f.readline(1<<20)
   if not line:break
   if b'\0' in line:break
   yield line
counts=collections.Counter();inst={};tail=collections.deque(maxlen=12)
for line in lines():
 tail.append(line.decode(errors='replace').strip())
 m=pat.match(line)
 if m:
  n=int(m[1]);counts[n]+=1;inst.setdefault(n,line.decode(errors='replace').strip().split(';')[0].strip())
top=counts.most_common(12);samples={n:[] for n,c in top};seen={n:set() for n,c in top}
for line in lines():
 m=pat.match(line)
 if not m or int(m[1]) not in samples:continue
 n=int(m[1]);state=line.decode(errors='replace').split(';',1)[1].strip() if b';' in line else ''
 if state and state not in seen[n] and len(seen[n])<128:seen[n].add(state);samples[n].append(state)
rows=[]
with B.open('rb') as f:
 elf=ELFFile(f)
 for cu in elf.get_dwarf_info().iter_CUs():
  lp=elf.get_dwarf_info().line_program_for_CU(cu)
  if lp:
   rows.extend((r.state.address,r.state.line,r.state.column,lp['file_entry'][r.state.file-1].name.decode()) for r in lp.get_entries() if r.state and not r.state.end_sequence)
rows.sort(key=lambda x:x[0]);addresses=[r[0] for r in rows]
src=source.read_text().splitlines();labels=[];label_lines=[]
for i,line in enumerate(src,1):
 m=re.match(r'^x86_l_([0-9a-f]+):',line)
 if m:label_lines.append(i);labels.append(m[1])
tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
report=dict(diagnostic_only=True,indexed_verdict_unchanged=True,request='post-fg2gAp',source_commit='6708f936d1c0d36799a319982476182b193d862e',captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),log_bytes=(R/'full-state.log').stat().st_size,tail=list(tail),hotspots=[])
for n,c in top:
 row=rows[bisect.bisect_right(addresses,n*8)-1];idx=bisect.bisect_right(label_lines,row[1])-1
 values=collections.defaultdict(set)
 for state in samples[n]:
  matches=list(tokens.finditer(state))
  for i,m in enumerate(matches):values[m[1]].add(state[m.end():matches[i+1].start() if i+1<len(matches) else len(state)].strip())
 differing={k:sorted(v) for k,v in values.items() if len(v)>1}
 h=dict(B=n,visits=c,instruction=inst[n],debug=dict(row_B=row[0]//8,line=row[1],column=row[2],file=row[3]),P='0x'+labels[idx] if idx>=0 else None,source_excerpt=src[max(0,row[1]-2):row[1]+1],sample_states=samples[n],differing=differing)
 report['hotspots'].append(h)
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
small={k:v for k,v in report.items() if k!='hotspots'}
small['hotspots']=[{k:v for k,v in h.items() if k not in ['sample_states','differing','source_excerpt']}|dict(differing_registers_or_slots=list(h['differing'])) for h in report['hotspots']]
(R/'summary.json').write_text(json.dumps(small,indent=2)+'\n')
print('Captured instruction visits',report['captured_instruction_visits'],'distinct',report['distinct_instructions'])
for h in small['hotspots'][:6]:print('B'+str(h['B']),'visits',h['visits'],'P',h['P'],'differing',','.join(h['differing_registers_or_slots']))
