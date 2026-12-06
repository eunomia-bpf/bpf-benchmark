from pathlib import Path
import collections,re,gzip,tarfile,json,bisect,datetime
R=Path('/workspaces/kprog-raw/agenerr96');out=R/'diagnostic';out.mkdir(exist_ok=True)
with tarfile.open(R/'agenerr96-diagnostic-result.tar.gz') as t:
 for m in t:
  assert m.isfile() and '/' not in m.name
  with t.extractfile(m) as src,(out/m.name).open('wb') as dst:
   import shutil
   shutil.copyfileobj(src,dst)
p=out/'full-state.log.gz';counts=collections.Counter();inst={};pat=re.compile(rb'^(\d+): \(([a-f0-9]{2})\) (.*)')
def lines():
 with gzip.open(p,'rb') as f:
  pending=b''
  while chunk:=f.read(1048576):
   parts=(pending+chunk.replace(b'\0',b'')).split(b'\n');pending=parts.pop()
   yield from parts
  if pending:yield pending
for l in lines():
 m=pat.match(l)
 if m:
  n=int(m[1]);counts[n]+=1;inst.setdefault(n,l.decode(errors='replace').split(';')[0].strip())
idx=json.loads((R/'mapping-index.json').read_text()); labels=sorted(idx['labels'],key=lambda r:r['line']);label_lines=[r['line'] for r in labels];byB=sorted(idx['labels'],key=lambda r:r['B']);label_B=[r['B'] for r in byB]
section_offsets={k:[v['B'] for v in rows] for k,rows in idx['sections'].items()}
def mapping(n):
 main=n<idx['helper_base'];sec=idx['main'] if main else '.text';rows=idx['sections'][sec];q=n if main else n-idx['helper_base'];at=bisect.bisect_right(section_offsets[sec],q)-1
 if at<0:return dict(B=n,section=sec)
 v=dict(rows[at]);v.update(B=n,section=sec)
 if main:
  if v['file'].endswith('.c'):
   pos=bisect.bisect_right(label_lines,v['line'])-1;lab=labels[pos] if pos>=0 else None;method='DWARF native label preceding BTF source line'
  else:
   pos=bisect.bisect_right(label_B,n)-1;lab=byB[pos] if pos>=0 else None;method='DWARF native label preceding executable offset (inline source)'
  if lab:v.update(native_label=lab,P=lab['P'],native=idx['native'].get(lab['P']),mapping_method=method)
 return v
buckets=collections.Counter();native=collections.Counter()
for n,c in counts.items():
 buckets[n//128]+=c
 m=mapping(n)
 if m.get('P'):native[m['P']]+=c
selected=[n for n,c in counts.most_common(16)]+[n for n,c in collections.Counter({n:c for n,c in counts.items() if n<idx['helper_base']}).most_common(16)]+[n for n,c in collections.Counter({n:c for n,c in counts.items() if abs(n-26322)<=64}).most_common(8)]+[26322]
selected=list(dict.fromkeys(selected));samples={n:[] for n in selected};seen={n:set() for n in selected};tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
for l in lines():
 m=pat.match(l)
 if not m or int(m[1]) not in samples:continue
 n=int(m[1]);s=l.decode(errors='replace');state=s.split(';',1)[1].strip() if ';' in s else ''
 if state and state not in seen[n] and len(seen[n])<80:seen[n].add(state);samples[n].append(state)
top=[]
for n in selected:
 values=collections.defaultdict(set)
 for state in samples[n]:
  matches=list(tokens.finditer(state))
  for i,m in enumerate(matches):values[m[1]].add(state[m.end():matches[i+1].start() if i+1<len(matches) else len(state)].strip())
 top.append(dict(B=n,visits=counts[n],instruction=inst.get(n),mapping=mapping(n),sample_states=samples[n],differing={k:sorted(v) for k,v in values.items() if len(v)>1}))
report=dict(diagnostic_only=True,indexed_verdict_unchanged=True,captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),top=top,ranges=[dict(first_B=n*128,last_B=n*128+127,visits=c,first_mapping=mapping(n*128),last_mapping=mapping(n*128+127)) for n,c in buckets.most_common(12)],native_label_visits=[dict(P=p,visits=c,native=idx['native'].get(p)) for p,c in native.most_common(12)],target_window_visits=sum(c for n,c in counts.items() if abs(n-26322)<=64))
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n');(R/'instruction-counts.json').write_text(json.dumps(dict(sorted(counts.items())))+'\n')
summary={k:v for k,v in report.items() if k!='top'};summary['hotspots']=[{k:v for k,v in row.items() if k!='sample_states'} for row in top];summary['identity']=json.loads((out/'identity.json').read_text());summary['finished_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
(R/'analysis-summary.json').write_text(json.dumps(summary,indent=2)+'\n');(R/'analysis.done').write_text(summary['finished_utc']+'\n')
print('captured visits',report['captured_instruction_visits'],'distinct',report['distinct_instructions'])
for v in top[:6]:print('B',v['B'],'visits',v['visits'],'P',v['mapping'].get('P'),'differing',','.join(v['differing']))
