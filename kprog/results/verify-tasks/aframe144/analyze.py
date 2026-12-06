from pathlib import Path
import bisect,collections,gzip,json,re,tarfile,datetime
R=Path('/workspaces/kprog-raw/aframe144');out=R/'diagnostic';out.mkdir(exist_ok=True)
with tarfile.open(R/'aframe144-diagnostic-result.tar.gz') as t:
 for m in t:
  assert m.isfile() and '/' not in m.name
  with t.extractfile(m) as f,(out/m.name).open('wb') as g:
   import shutil;shutil.copyfileobj(f,g)
rows=json.loads((R/'B-source-map.json').read_text())['rows'];indices=[x['B'] for x in rows]
def mapping(n):
 i=bisect.bisect_right(indices,n)-1
 return rows[i] if i>=0 else dict(P=None)
p=out/'full-state.log.gz';pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)');counts=collections.Counter();inst={};summaries=[]
with gzip.open(p,'rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if m:
   n=int(m[1]);counts[n]+=1;inst.setdefault(n,line.strip().split(';')[0].strip())
  if 'BPF program is too large. Processed' in line or line.startswith(('processed ','stack depth ')):summaries.append(line.strip()[:400])
selected=set(n for n,c in counts.most_common(16))|set(n for n in counts if 25640<=n<=25680 or mapping(n)['P'] in ['0x2f34','0x2f38','0x35f4'])
for native in ['0x3300','0x3304','0x3314','0x3318','0x3328','0x332c']:
 selected.update(n for n,c in collections.Counter({n:c for n,c in counts.items() if mapping(n)['P']==native}).most_common(12))
tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=');values={n:collections.defaultdict(collections.Counter) for n in selected};samples={n:[] for n in selected}
with gzip.open(p,'rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if not m or int(m[1]) not in selected:continue
  n=int(m[1]);state=line.split(';',1)[1].strip() if ';' in line else '';matches=list(tokens.finditer(state))
  if state and len(samples[n])<8 and state not in samples[n]:samples[n].append(state)
  for i,m in enumerate(matches):values[n][m[1]][state[m.end():matches[i+1].start() if i+1<len(matches) else len(state)].strip()]+=1
records=[]
for n in sorted(selected,key=lambda n:(-counts[n],n)):
 registers={name:dict(distinct=len(c),most_common=c.most_common(64)) for name,c in values[n].items()}
 records.append(dict(B=n,visits=counts[n],instruction=inst[n],source=mapping(n),registers=registers,sample_states=samples[n]))
ranges=collections.Counter()
for n,c in counts.items():
 P=mapping(n)['P'];ranges[hex(int(P,16)//64*64) if P else 'unresolved']+=c
result=dict(diagnostic_only=True,indexed_verdict_unchanged=True,source_commit='a29ac2f8321f962d915b2729f74561853518b971',finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),verdict_statistics=summaries,native_ranges_64B=ranges.most_common(20),instructions=records,identity=json.loads((out/'identity.json').read_text()))
(R/'analysis-summary.json').write_text(json.dumps(result,indent=2)+'\n');(R/'instruction-visits.json').write_text(json.dumps(counts,sort_keys=True)+'\n');(R/'analysis.done').write_text(result['finished_utc']+'\n')
print('captured visits',sum(counts.values()),'distinct instructions',len(counts))
for v in records[:8]:print('B',v['B'],'P',v['source']['P'],'visits',v['visits'])
