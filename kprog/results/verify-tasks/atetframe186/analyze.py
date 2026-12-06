from pathlib import Path
from elftools.elf.elffile import ELFFile
import collections,re,gzip,tarfile,json,struct,bisect
R=Path('/workspaces/kprog-raw/atetframe186');old=Path('/workspaces/kprog-raw/atetframe185')
key='arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ'
B=old/'candidate-gen'/key/'trusted_arm64.bpf.o'
out=R/'diagnostic';out.mkdir(exist_ok=True)
with tarfile.open(R/'atetframe186-diagnostic-result.tar.gz') as t:
 for m in t:
  assert m.isfile() and '/' not in m.name
  with t.extractfile(m) as f,(out/m.name).open('wb') as g:
   import shutil;shutil.copyfileobj(f,g)
anchors=json.loads((old/'generated-line-map.json').read_text())['anchors'];anchors=sorted((int(k),int(v,16)) for k,v in anchors.items());al=[x[0] for x in anchors]
with B.open('rb') as f:
 e=ELFFile(f);btf=e.get_section_by_name('.BTF').data();_,_,_,h,_,_,so,sl=struct.unpack_from('<HBBIIIII',btf);strings=btf[h+so:h+so+sl]
 def name(offset):return strings[offset:strings.index(b'\0',offset)].decode(errors='replace')
 ext=bytearray(e.get_section_by_name('.BTF.ext').data());symbols=e.get_section_by_name('.symtab');rel=e.get_section_by_name('.rel.BTF.ext')
 if rel:
  for r in rel.iter_relocations():
   off=r['r_offset'];v=struct.unpack_from('<I',ext,off)[0];struct.pack_into('<I',ext,off,v+symbols.get_symbol(r['r_info_sym'])['st_value'])
 _,_,_,h,_,_,lo,ll=struct.unpack_from('<HBBIIIII',ext);at=h+lo;end=at+ll;size=struct.unpack_from('<I',ext,at)[0];at+=4;records=[]
 while at<end:
  sec,count=struct.unpack_from('<II',ext,at);at+=8
  for _ in range(count):
   offset,file,line,col=struct.unpack_from('<IIII',ext,at);at+=size
   if name(sec)=='.text':continue
   lineno=col>>10;i=bisect.bisect_right(al,lineno)-1;pc=anchors[i][1] if i>=0 else None
   records.append(dict(B=offset//8,line=lineno,pc=pc,source=name(line)))
records.sort(key=lambda x:x['B']);indices=[x['B'] for x in records]
def source(n):
 i=bisect.bisect_right(indices,n)-1;return records[i] if i>=0 else {}
counts=collections.Counter();inst={};pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)');p=out/'full-state.log.gz';tail=collections.deque(maxlen=12)
with gzip.open(p,'rt',errors='replace') as f:
 for l in f:
  tail.append(l.rstrip('\0\n')[-1000:]);m=pat.match(l)
  if m:
   n=int(m[1]);counts[n]+=1;inst.setdefault(n,l.strip().split(';')[0].strip())
focus={n:c for n,c in counts.items() if source(n).get('pc') in (0x1918,0x191c,0x1920,0x1924)}
top=list(dict(counts.most_common(12)+collections.Counter(focus).most_common(12)).items());samples={n:[] for n,c in top};seen={n:set() for n,c in top};tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
with gzip.open(p,'rt',errors='replace') as f:
 for l in f:
  m=pat.match(l)
  if not m or int(m[1]) not in samples:continue
  n=int(m[1]);state=l.split(';',1)[1].strip() if ';' in l else ''
  if state and state not in seen[n] and len(seen[n])<80:seen[n].add(state);samples[n].append(state)
report=dict(diagnostic_only=True,indexed_verdict_unchanged=True,request=key,source_commit='8fbcedb05c57564f4429ced59f1fa094930704cd',captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),focus_instruction_visits=sum(focus.values()),focus_distinct_instructions=len(focus),top=[],tail=list(tail))
for n,c in top:
 values=collections.defaultdict(set)
 for state in samples[n]:
  matches=list(tokens.finditer(state))
  for i,m in enumerate(matches):values[m[1]].add(state[m.end():matches[i+1].start() if i+1<len(matches) else len(state)].strip())
 report['top'].append(dict(B=n,visits=c,instruction=inst[n],source=source(n),sample_states=samples[n],differing={k:sorted(v) for k,v in values.items() if len(v)>1}))
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
summary={k:v for k,v in report.items() if k not in ('top','tail')};summary['hotspots']=[{k:v for k,v in r.items() if k!='sample_states'} for r in report['top']];(R/'analysis-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print('captured visits',report['captured_instruction_visits'],'distinct',report['distinct_instructions'],'focus visits',report['focus_instruction_visits'])
for v in report['top'][:5]:print('B'+str(v['B']),'visits',v['visits'],'P',hex(v['source']['pc']),'differing',','.join(v['differing']))
(R/'analysis.done').write_text('complete\n')
