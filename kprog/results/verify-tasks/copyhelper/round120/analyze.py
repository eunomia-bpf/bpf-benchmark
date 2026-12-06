import collections,re,json,struct,bisect,hashlib
from pathlib import Path
from elftools.elf.elffile import ELFFile
R=Path(__file__).parent
obj=Path('/workspaces/kprog-raw/copyhelper118/gen/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp/trusted_x86.bpf.o')
with obj.open('rb') as f:
 e=ELFFile(f);btf=e.get_section_by_name('.BTF').data();ext=e.get_section_by_name('.BTF.ext').data()
 h=struct.unpack_from('<HBBIIIII',btf);strings=btf[h[3]+h[6]:h[3]+h[6]+h[7]]
 def string(n):return strings[n:strings.index(b'\0',n)].decode(errors='replace')
 h=struct.unpack_from('<HBBIIIIIII',ext);pos=h[3]+h[6];end=pos+h[7];size=struct.unpack_from('<I',ext,pos)[0];pos+=4;rows=[]
 while pos<end:
  name,n=struct.unpack_from('<II',ext,pos);pos+=8
  for _ in range(n):
   off,file,line,lc=struct.unpack_from('<IIII',ext,pos);pos+=size
   if string(name)=='kprobe/trusted':rows.append(dict(B=off//8,line=string(line),source_line=lc>>10))
positions=[x['B'] for x in rows]
def mapping(b):return rows[max(0,bisect.bisect_right(positions,b)-1)]
counts=collections.Counter();instructions={};pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
with (R/'full-state.log').open(errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if m:
   n=int(m[1]);counts[n]+=1;instructions.setdefault(n,line.strip().split(';')[0].strip())
targets=set(n for n,c in counts.most_common(20))|set(range(125830,125855))
samples={n:[] for n in targets};seen={n:set() for n in targets};tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
with (R/'full-state.log').open(errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if not m or int(m[1]) not in targets:continue
  n=int(m[1]);state=line.split(';',1)[1].strip() if ';' in line else ''
  if state and state not in seen[n] and len(seen[n])<40:seen[n].add(state);samples[n].append(state)
report=dict(diagnostic_only=True,indexed_verdict_unchanged=True,source_commit='b6f9af07c0aa3486ec7932d9e5469b1be9e91bb2',object=str(obj),object_sha256=hashlib.sha256(obj.read_bytes()).hexdigest(),captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),hotspots=[],refusal_site=[])
for n in sorted(targets,key=lambda n:-counts[n]):
 values=collections.defaultdict(set)
 for state in samples[n]:
  matches=list(tokens.finditer(state))
  for i,m in enumerate(matches):values[m[1]].add(state[m.end():matches[i+1].start() if i+1<len(matches) else len(state)].strip())
 entry=dict(B=n,visits=counts[n],instruction=instructions.get(n),mapping=mapping(n),sample_states=samples[n],differing={k:sorted(v) for k,v in values.items() if len(v)>1})
 report['hotspots' if n in [x for x,c in counts.most_common(20)] else 'refusal_site'].append(entry)
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
print('captured visits',sum(counts.values()),'distinct instructions',len(counts))
for h in report['hotspots'][:8]:print('B',h['B'],'visits',h['visits'],'source',h['mapping']['source_line'],'varying',','.join(h['differing']))
