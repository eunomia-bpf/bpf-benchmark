from pathlib import Path
from elftools.elf.elffile import ELFFile
import bisect,collections,gzip,json,re,struct,tarfile
R=Path('/workspaces/kprog-raw/aframe141')
OBJ=Path('/workspaces/kprog-raw/aframe139/gen/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY/trusted_arm64.bpf.o')
source=Path('/var/tmp/kprog-tmp/aframe141/post-TNNfTY.c').read_text().splitlines()
ps=[];last=None
for line in source:
 m=re.search(r'/\* (0x[0-9a-f]+):',line)
 if m:last=m[1]
 ps.append(last)
with OBJ.open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();head=struct.unpack_from('<HBBIIIIIII',x);p=head[3]+head[6];end=p+head[7];size=struct.unpack_from('<I',x,p)[0];p+=4;sections={}
 while p<end:
  name,num=struct.unpack_from('<II',x,p);p+=8;rows=[]
  for _ in range(num):
   off,file,line,col=struct.unpack_from('<IIII',x,p);p+=size;n=col>>10
   rows.append({'B':off//8,'file':st(file),'text':st(line),'line':n,'P':ps[n-1] if st(file).endswith('.c') and 0<n<=len(ps) else None})
  sections[st(name)]=rows
 main=next(s for s in sections if s!='.text');base=e.get_section_by_name(main).data_size//8
rows=[]
for sec,v in sections.items():
 for r in v:rows.append(dict(r,B=r['B']+(base if sec=='.text' else 0),section=sec))
rows.sort(key=lambda r:r['B']);indices=[r['B'] for r in rows]
def mapping(n):
 q=bisect.bisect_right(indices,n)-1
 return dict(rows[q],B=n) if q>=0 else {'B':n,'P':None}
(R/'B-source-map.json').write_text(json.dumps({'main_instructions':base,'rows':rows},indent=2)+'\n')
if not (R/'aframe141-diagnostic-result.tar.gz').exists():
 print('BTF/source mapping ready:',len(rows),'rows; stop',mapping(23925)['P']);raise SystemExit(0)
out=R/'diagnostic';out.mkdir(exist_ok=True)
with tarfile.open(R/'aframe141-diagnostic-result.tar.gz') as t:
 for m in t:
  assert m.isfile() and '/' not in m.name
  with t.extractfile(m) as f,(out/m.name).open('wb') as g:
   import shutil;shutil.copyfileobj(f,g)
counts=collections.Counter();inst={};pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
with gzip.open(out/'full-state.log.gz','rt',errors='replace') as f:
 for l in f:
  m=pat.match(l)
  if m:n=int(m[1]);counts[n]+=1;inst.setdefault(n,l.strip().split(';')[0].strip())
target=[n for n in counts if abs(n-23925)<=24]
top=list(dict(counts.most_common(16)+collections.Counter({n:c for n,c in counts.items() if n<base}).most_common(16)).keys())
samples={n:[] for n in top+target};seen={n:set() for n in samples};tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
with gzip.open(out/'full-state.log.gz','rt',errors='replace') as f:
 for l in f:
  m=pat.match(l)
  if not m or int(m[1]) not in samples:continue
  n=int(m[1]);state=l.split(';',1)[1].strip() if ';' in l else ''
  if state and state not in seen[n] and len(seen[n])<80:seen[n].add(state);samples[n].append(state)
def item(n):
 values=collections.defaultdict(set)
 for state in samples.get(n,[]):
  matches=list(tokens.finditer(state))
  for i,m in enumerate(matches):values[m[1]].add(state[m.end():matches[i+1].start() if i+1<len(matches) else len(state)].strip())
 return dict(mapping(n),visits=counts[n],instruction=inst[n],sample_states=samples.get(n,[]),differing={k:sorted(v) for k,v in values.items() if len(v)>1})
report={'diagnostic_only':True,'captured_instruction_visits':sum(counts.values()),'distinct_instructions':len(counts),'top':[item(n) for n in top],'stop_neighborhood':[item(n) for n in sorted(target)]}
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
(R/'instruction-counts.json').write_text(json.dumps(dict(sorted(counts.items())))+'\n')
ranges=collections.Counter();native=collections.Counter()
for n,c in counts.items():ranges[n//64*64]+=c;native[mapping(n)['P']]+=c
summary={'request':'arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY','source_commit':'eb40d686b97e3f6f4ee9e70d91d1d23be0d351fa','indexed_verdict_unchanged':True,'captured_instruction_visits':sum(counts.values()),'distinct_instructions':len(counts),'hotspots':[{k:v for k,v in item(n).items() if k not in ('sample_states','differing','file')} for n in top[:12]],'hot_ranges':[{'B_first':n,'B_last':n+63,'visits':c,'P_first':mapping(n)['P'],'P_last':mapping(n+63)['P']} for n,c in ranges.most_common(12)],'hot_P':[{'P':p,'visits':c} for p,c in native.most_common(12)],'stop_neighborhood_visits':sum(counts[n] for n in target),'stop_mapping':mapping(23925)}
(R/'analysis-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
(R/'analysis.done').write_text('complete\n')
print('Capture:',sum(counts.values()),'visits;',len(counts),'instructions; target visits',summary['stop_neighborhood_visits'])
for n in top[:6]:print('B'+str(n),'visits',counts[n],'P',mapping(n)['P'])
