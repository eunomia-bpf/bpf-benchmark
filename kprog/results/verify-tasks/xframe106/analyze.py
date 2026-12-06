from pathlib import Path
import collections,re,json,bisect,struct,hashlib
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/xframe106/diagnostic');key='x86_kvm_corpus_20261201_164031_677736-post-0s9h2j'
obj=Path('/workspaces/kprog-raw/xframe105/gen')/key/'trusted_x86.bpf.o'
with obj.open('rb') as stream:
 elf=ELFFile(stream);b=elf.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
 x=elf.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);p=h[3]+h[6];end=p+h[7];size=struct.unpack_from('<I',x,p)[0];p+=4;sections={};code={}
 while p<end:
  name,num=struct.unpack_from('<II',x,p);p+=8;records=[]
  for _ in range(num):
   off,file,line,col=struct.unpack_from('<IIII',x,p);p+=size;records.append(dict(index=off//8,file=st(file),text=st(line),line=col>>10))
  sections[st(name)]=records;code[st(name)]=elf.get_section_by_name(st(name)).data()
 main=next(s for s in sections if s!='.text');base=len(code[main])//8
 def mapb(n):
  sec='.text' if n>=base else main;idx=n-base if n>=base else n;rows=sections[sec];at=bisect.bisect_right([v['index'] for v in rows],idx)-1;r=dict(rows[at]);r.update(B=n,section=sec,start_B=r['index']+(base if sec=='.text' else 0),stop_B=(rows[at+1]['index'] if at+1<len(rows) else len(code[sec])//8)+(base if sec=='.text' else 0));return r
 counts=collections.Counter();inst={};pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
 log=R/'full-state.log'
 with log.open('rt',errors='replace') as f:
  for line in f:
   m=pat.match(line)
   if m:n=int(m[1]);counts[n]+=1;inst.setdefault(n,line.strip().split(';')[0].strip())
 top=counts.most_common(24);samples={n:[] for n,c in top};seen={n:set() for n,c in top};tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
 with log.open('rt',errors='replace') as f:
  for line in f:
   m=pat.match(line)
   if not m or int(m[1]) not in samples:continue
   n=int(m[1]);state=line.split(';',1)[1].strip() if ';' in line else ''
   if state and state not in seen[n] and len(seen[n])<100:seen[n].add(state);samples[n].append(state)
 report=dict(diagnostic_only=True,indexed_verdict_unchanged=True,request='post-0s9h2j',source_commit='1dfb826b8813562e325b29f93be5c18d55f00f9a',object=str(obj),object_sha256=hashlib.sha256(obj.read_bytes()).hexdigest(),log_bytes=log.stat().st_size,captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),hotspots=[])
 for n,c in top:
  values=collections.defaultdict(set)
  for state in samples[n]:
   matches=list(tokens.finditer(state))
   for i,m in enumerate(matches):values[m[1]].add(state[m.end():matches[i+1].start() if i+1<len(matches) else len(state)].strip())
  differing={k:sorted(v) for k,v in values.items() if len(v)>1}
  report['hotspots'].append(dict(**mapb(n),visits=c,instruction=inst[n],sample_states=samples[n],differing=differing))
 (R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
 small=dict(report);small['hotspots']=[{k:v for k,v in h.items() if k not in ['sample_states','differing']}|dict(differing_registers_or_slots=list(h['differing'])) for h in report['hotspots']]
 (R.parent/'diagnostic-summary.json').write_text(json.dumps(small,indent=2)+'\n')
 print('captured visits',report['captured_instruction_visits'],'distinct',report['distinct_instructions'])
 for h in small['hotspots'][:6]:print('B'+str(h['B']),'visits',h['visits'],'source line',h['line'],'varying',','.join(h['differing_registers_or_slots']))
