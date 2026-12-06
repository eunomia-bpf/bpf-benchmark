from pathlib import Path
import collections,json,re,struct,bisect
from elftools.elf.elffile import ELFFile
R=Path(__file__).parent
B=Path('/workspaces/kprog-raw/copyhelper125/gen/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp/trusted_x86.bpf.o')
with B.open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);p=h[3]+h[6];end=p+h[7];size=struct.unpack_from('<I',x,p)[0];p+=4;sections={}
 while p<end:
  name,num=struct.unpack_from('<II',x,p);p+=8;records=[]
  for _ in range(num):
   off,file,line,col=struct.unpack_from('<IIII',x,p);p+=size;records.append(dict(B=off//8,file=st(file),text=st(line),line=col>>10))
  sections[st(name)]=records
 main=next(s for s in sections if s!='.text');base=e.get_section_by_name(main).data_size//8
 def mapping(n):
  sec='.text' if n>=base else main;idx=n-base if n>=base else n;rows=sections[sec];r=dict(rows[bisect.bisect_right([v['B'] for v in rows],idx)-1]);r.update(B=n);return r
counts=collections.Counter();inst={};pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)');targets=[125859,125876,125878,125885,125886,125892,125895,125902,125904]
samples=collections.defaultdict(list);seen=collections.defaultdict(set)
fields=collections.defaultdict(lambda:collections.defaultdict(collections.Counter));tokens=re.compile(r"(R[0-9]+(?:_w)?|fp-[0-9]+(?:_w)?)=")
with (R/'full-state.log').open('r',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if not m:continue
  n=int(m[1]);counts[n]+=1;inst.setdefault(n,line.split(';')[0].strip());state=line.split(';',1)[1].strip() if ';' in line else ''
  if n in targets and state:
   matches=list(tokens.finditer(state))
   for j,t in enumerate(matches):fields[n][t[1]][state[t.end():matches[j+1].start() if j+1<len(matches) else len(state)].strip()]+=1
  if n in targets and state and state not in seen[n]:
   seen[n].add(state)
   if len(samples[n])<128:samples[n].append(state)
report=dict(diagnostic_only=True,indexed_verdict_unchanged=True,source_commit='74134bdd449cba86c6efd66358e49c30e7ea74ba',captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),log_bytes=(R/'full-state.log').stat().st_size,hotspots=[dict(mapping(n),visits=c,instruction=inst[n]) for n,c in counts.most_common(16)],targets=[dict(mapping(n),visits=counts[n],instruction=inst.get(n),distinct_captured_states=len(seen[n]),state_classes={k:dict(v.most_common(64)) for k,v in fields[n].items()},samples=samples[n]) for n in targets])
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k not in ('hotspots','targets')}))
for h in report['hotspots'][:6]:print('B',h['B'],'visits',h['visits'],'source line',h['line'])
