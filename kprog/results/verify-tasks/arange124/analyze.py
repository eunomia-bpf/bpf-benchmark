from pathlib import Path
import collections,re,gzip,tarfile,json,struct,bisect,datetime
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/arange124');out=R/'diagnostic';out.mkdir(exist_ok=True)
with tarfile.open(R/'arange124-metadata.tar.gz') as t:
 for m in t:
  assert m.isfile() and '/' not in m.name
  (out/m.name).write_bytes(t.extractfile(m).read())
counts=collections.Counter();inst={};pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)');stats=[];endpoint=None
with gzip.open(R/'full-state.log.gz','rt',errors='replace') as f:
 for l in f:
  l=l.lstrip('\0');m=pat.match(l)
  if m:
   n=int(m[1]);counts[n]+=1;inst.setdefault(n,l.strip().split(';')[0].strip());endpoint=n
  if l.startswith('processed ') or 'program is too large' in l.lower() or 'too many states' in l.lower():stats.append(l.strip())
assert counts,'no captured instruction records'
bins=collections.Counter()
for n,c in counts.items():bins[n//128*128]+=c
hot=[n for n,c in counts.most_common(24)]
near=[n for n in counts if abs(n-179223)<=32]
selected=set(hot+near);samples={n:[] for n in selected};seen={n:set() for n in selected}
with gzip.open(R/'full-state.log.gz','rt',errors='replace') as f:
 for l in f:
  m=pat.match(l.lstrip('\0'))
  if not m or int(m[1]) not in selected:continue
  n=int(m[1]);state=l.split(';',1)[1].strip() if ';' in l else ''
  if state and state not in seen[n] and len(seen[n])<80:seen[n].add(state);samples[n].append(state)
obj=Path('/workspaces/kprog-raw/arange123/gen/arm64_qemu_corpus_19700101_000003_665543-post-3JT6pR/trusted_arm64.bpf.o')
with obj.open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);p=h[3]+h[6];end=p+h[7];size=struct.unpack_from('<I',x,p)[0];p+=4;sections={}
 while p<end:
  name,num=struct.unpack_from('<II',x,p);p+=8;rows=[]
  for _ in range(num):
   off,file,line,loc=struct.unpack_from('<IIII',x,p);p+=size;rows.append(dict(B=off//8,file=st(file),text=st(line),line=loc>>10))
  sections[st(name)]=rows
 base=e.get_section_by_name('kprobe/trusted').data_size//8
native=json.loads((R/'generated-line-map.json').read_text());alternatives=json.loads(Path('/workspaces/kprog-raw/arange112/native-source-map.json').read_text())
def mapping(n):
 section='.text' if n>=base else 'kprobe/trusted';idx=n-base if n>=base else n;rows=sections[section];at=bisect.bisect_right([x['B'] for x in rows],idx)-1
 if at<0:return dict(section=section)
 d=dict(rows[at]);d['section']=section
 q=native.get(str(d['line']))
 if d['file'].endswith('.c') and q and q['text']==d['text'].strip():
  d['generated_annotation']=q;d['source_match']=True
  if d['line'] in (8843,8851):d['native']=dict(P={8843:'0xbf8',8851:'0xc08'}[d['line']],native={8843:'ldrh w8, [x2, w10, uxtw]',8851:'ldrb w8, [x2, w10, uxtw]'}[d['line']])
 elif d['file'].endswith('.c'):d['native_alternatives']=alternatives.get(d['text'].strip(),[]);d['source_match']=False
 return d
tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
def record(n):
 values=collections.defaultdict(set)
 for state in samples.get(n,[]):
  matches=list(tokens.finditer(state))
  for i,m in enumerate(matches):values[m[1]].add(state[m.end():matches[i+1].start() if i+1<len(matches) else len(state)].strip())
 return dict(B=n,visits=counts[n],instruction=inst.get(n),mapping=mapping(n),sample_states=samples.get(n,[]),differing={k:sorted(v) for k,v in values.items() if len(v)>1})
report=dict(diagnostic_only=True,indexed_verdicts_unchanged=True,identity=json.loads((out/'identity.json').read_text()),finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),statistics=stats,endpoint=record(endpoint),hottest=[record(n) for n in hot],near_endpoint=[record(n) for n in sorted(near)],ranges=[dict(first_B=n,last_B=n+127,visits=c,first_mapping=mapping(n)) for n,c in bins.most_common(20)])
(R/'histogram.json').write_text(json.dumps({str(n):c for n,c in sorted(counts.items())})+'\n')
(R/'instruction-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
summary={k:v for k,v in report.items() if k not in ['hottest','near_endpoint']}
summary['hottest']=[{k:v for k,v in r.items() if k not in ['sample_states','differing']} for r in report['hottest']]
summary['near_endpoint']=[{k:v for k,v in r.items() if k not in ['sample_states','differing']} for r in report['near_endpoint']]
(R/'analysis-summary.json').write_text(json.dumps(summary,indent=2)+'\n');(R/'analysis.done').write_text(report['finished_utc']+'\n')
print('captured visits',sum(counts.values()),'distinct B',len(counts),'endpoint B',endpoint)
for n in hot[:6]:print('B',n,'visits',counts[n],'P',mapping(n).get('native',{}).get('P','see mapping'))
