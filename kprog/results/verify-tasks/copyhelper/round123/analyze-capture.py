import bisect,collections,gzip,hashlib,json,re,struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
R=Path(__file__).parent
old=Path('/workspaces/kprog-raw/copyhelper122/diagnostic')
obj=Path('/workspaces/kprog-raw/copyhelper121/gen/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp/trusted_x86.bpf.o')
targets={125524,125528,125529,99701,99705,99706,127065,127066,127070,127071,127072,120892,120896,120912,120915,120921}
counts=collections.Counter();values={b:collections.defaultdict(collections.Counter) for b in targets};samples={b:[] for b in targets};instructions={}
pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)');tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
with gzip.open(old/'full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if not m:continue
  b=int(m[1]);counts[b]+=1
  if b not in targets:continue
  instructions.setdefault(b,line.split(';',1)[0].strip())
  if ';' not in line:continue
  state=line.split(';',1)[1].strip();ms=list(tokens.finditer(state))
  if len(samples[b])<3 and state not in samples[b]:samples[b].append(state)
  for i,match in enumerate(ms):
   v=state[match.end():ms[i+1].start() if i+1<len(ms) else len(state)].strip()
   values[b][match[1]][re.sub(r'id=\d+,?','',v)]+=1
with obj.open('rb') as f:
 elf=ELFFile(f);btf=elf.get_section_by_name('.BTF').data();ext=elf.get_section_by_name('.BTF.ext').data()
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
report=dict(source_commit='7b899895e0d8bb6d8b7d44ca5ac0819327d58ea5',object=str(obj),object_sha256=hashlib.sha256(obj.read_bytes()).hexdigest(),capture=str(old/'full-state.log.gz'),captured_visits=sum(counts.values()),distinct_instructions=len(counts),scope='Retained rotating capture; visit counts describe captured records only.',diagnostic=dict(syscall_rc=-1,errno=28,capacity=1073741823,required=4294967295,ordinary_verdict_unchanged=True),targets=[])
for b in sorted(targets):
 report['targets'].append(dict(B=b,visits=counts[b],instruction=instructions.get(b),mapping=mapping(b),normalized_domains={k:dict(v) for k,v in values[b].items()},sample_states=samples[b]))
report['top_groups']=[dict(first=lo,last=hi,min_visits=min(counts[b] for b in range(lo,hi+1)),max_visits=max(counts[b] for b in range(lo,hi+1)),P=p) for lo,hi,p in [(125524,125529,'0x47d5'),(99701,99706,'0x446f'),(127065,127072,'0x47cc'),(120912,120921,'0x463d')]]
(R/'instruction-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
print('captured visits',report['captured_visits'],'distinct',report['distinct_instructions'])
for g in report['top_groups']:print(g)
for b,k in [(125528,'fp-352'),(99705,'fp-352'),(127065,'R8'),(127066,'fp-360'),(127071,'fp-504'),(120915,'fp-352')]:
 ds=values[b].get(k,{});print('B',b,k,'normalized domains',len(ds),'examples',list(ds)[:3])
