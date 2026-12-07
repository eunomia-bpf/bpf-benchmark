from pathlib import Path
from elftools.elf.elffile import ELFFile
import json,struct,bisect,collections,re
R=Path('/workspaces/kprog-raw/copyhelper189/diagnostic')
B=Path('/workspaces/kprog-raw/copyhelper188/gen/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp/trusted_x86.bpf.o')
source=Path('/var/tmp/kprog-tmp/copyhelper189/attribution.bpf.c').read_text().splitlines()
positions=collections.defaultdict(list)
for i,line in enumerate(source,1):positions[line.strip()].append(i)
labels=json.loads(Path('/workspaces/kprog-raw/copyhelper189/native-labels.json').read_text())
native={x['P']:x for x in json.loads(Path('/workspaces/kprog-raw/copyhelper189/native-insns.json').read_text())}
with B.open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);s=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return s[i:s.index(b'\0',i)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);p=h[3]+h[6];end=p+h[7];size=struct.unpack_from('<I',x,p)[0];p+=4;sections={}
 while p<end:
  name,num=struct.unpack_from('<II',x,p);p+=8;rows=[]
  for _ in range(num):
   off,file,line,col=struct.unpack_from('<IIII',x,p);p+=size;rows.append(dict(B=off//8,file=st(file),text=st(line),line=col>>10))
  sections[st(name)]=rows
 main='kprobe/trusted';base=e.get_section_by_name(main).data_size//8
 def mapping(n):
  sec=main if n<base else '.text';i=n if n<base else n-base;rows=sections[sec];at=bisect.bisect_right([r['B'] for r in rows],i)-1;r=dict(rows[at]);r['B']=n
  c=next((q for q in reversed(rows[:at+1]) if q['file'].endswith('trusted_x86.bpf.c')),None)
  if c:
   r['source_line']=c['line'];matches=positions[c['text'].strip()];at=min(matches,key=lambda n:abs(n-(c['line']-4))) if matches else c['line']-4
   r['rendered_line']=at;lab=bisect.bisect_right([x[0] for x in labels],at)-1;r['P_group']=hex(labels[lab][1]);r['P']=r['P_group']
   if 'KPROG_X86_MEM_STORE' in c['text']:
    nearby=source[at:at+5];comment=next((re.search(r'/\* (0x[0-9a-f]+):',q) for q in nearby if re.search(r'/\* (0x[0-9a-f]+):',q)),None)
    if comment:r['P']=comment[1]
   r['native']=native.get(r['P'])
  return r
 counts=collections.Counter();inst={};pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
 with (R/'full-state.log').open(errors='replace') as f:
  for line in f:
   m=pat.match(line)
   if m:
    n=int(m[1]);counts[n]+=1;inst.setdefault(n,line.strip().split(';')[0].strip())
 top=counts.most_common(16);samples={n:[] for n,c in top};seen={n:set() for n,c in top}
 with (R/'full-state.log').open(errors='replace') as f:
  for line in f:
   m=pat.match(line)
   if not m or int(m[1]) not in samples:continue
   n=int(m[1]);state=line.split(';',1)[1].strip() if ';' in line else ''
   if state and state not in seen[n] and len(seen[n])<64:seen[n].add(state);samples[n].append(state)
 report=dict(diagnostic_only=True,indexed_verdict_unchanged=True,source_commit='e51132bdc86c72f1b29c67fca368f441ad7d550c',request='post-fg2gAp',captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),stop=mapping(63576),hotspots=[dict(**mapping(n),visits=c,instruction=inst[n],sample_states=samples[n]) for n,c in top])
 (R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
 small=dict(report);small['hotspots']=[{k:v for k,v in x.items() if k!='sample_states'} for x in report['hotspots']]
 (R/'summary.json').write_text(json.dumps(small,indent=2)+'\n')
 print('captured',sum(counts.values()),'distinct',len(counts))
 for h in small['hotspots'][:6]:print('B',h['B'],'visits',h['visits'],'P',h.get('P'))
