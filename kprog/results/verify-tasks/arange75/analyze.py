from pathlib import Path
import collections,gzip,re,json,tarfile,importlib.util,hashlib,bisect
R=Path('/workspaces/kprog-raw/arange75');D=R/'diagnostic';D.mkdir(exist_ok=True)
A=R/'arange75-diagnostic-result.tar.gz'
with tarfile.open(A) as t:
 for m in t:
  assert m.isfile() and '/' not in m.name
  with t.extractfile(m) as src,(D/m.name).open('wb') as dst:
   import shutil;shutil.copyfileobj(src,dst)
p=D/'full-state.log.gz';counts=collections.Counter();inst={};edges=collections.Counter();trace=collections.Counter();pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)');edge=re.compile(r'^from (\d+) to (\d+):');prev=None;discontinuities=0
with gzip.open(p,'rt',errors='replace') as f:
 for l in f:
  m=edge.match(l)
  if m:
   edges[int(m[1]),int(m[2])]+=1;prev=None;continue
  m=pat.match(l)
  if not m:continue
  n=int(m[1]);counts[n]+=1;inst.setdefault(n,l.strip().split(';')[0].strip())
  if prev is not None:
   prior=inst[prev];jump=re.search(r'goto pc([+-]\d+)',prior);width=2 if '(18)' in prior else 1
   successors=set()
   if jump:successors.add(prev+1+int(jump[1]))
   if '(95)' not in prior and not ('goto pc' in prior and 'if ' not in prior):successors.add(prev+width)
   if n in successors:trace[prev,n]+=1
   else:discontinuities+=1
  prev=n
selected=list(dict(counts.most_common(12)+collections.Counter({n:c for n,c in counts.items() if 'if ' in inst[n]}).most_common(12)))
tokens=re.compile(r'(?<!\w)(R\d+(?:_w)?|fp-\d+(?:_w)?)=');values={n:collections.defaultdict(collections.Counter) for n in selected};samples={n:[] for n in selected}
with gzip.open(p,'rt',errors='replace') as f:
 for l in f:
  m=pat.match(l)
  if not m or int(m[1]) not in values:continue
  n=int(m[1]);state=l.split(';',1)[1].strip() if ';' in l else ''
  if not state:continue
  if len(samples[n])<4 and state not in samples[n]:samples[n].append(state)
  ms=list(tokens.finditer(state))
  for i,v in enumerate(ms):
   s=state[v.end():ms[i+1].start() if i+1<len(ms) else len(state)].strip();c=values[n][v[1]]
   if len(c)<128 or s in c:c[s]+=1
spec=importlib.util.spec_from_file_location('map_b','/workspaces/repository/kprog/results/verify-tasks/arange74/map_b.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
mapping=mod.map_indices(selected);locations=json.loads((R/'P-locations.json').read_text());location_lines=[r['line'] for r in locations];rows=[]
for n,m in zip(selected,mapping):
 line=m['line']
 index=bisect.bisect_right(location_lines,line)-1
 preceding=locations[index]['P'] if index>=0 and line else None
 m['P']=preceding
 differing={k:{'distinct_up_to':len(c),'values':c.most_common(16)} for k,c in values[n].items() if len(c)>1}
 explicit=[{'from':a,'to':b,'count':c} for (a,b),c in edges.most_common() if b==n][:12]
 observed=[{'from':a,'to':b,'count':c} for (a,b),c in trace.most_common() if b==n][:12]
 rows.append(dict(B=n,visits=counts[n],instruction=inst[n],source=m,differing=differing,explicit_predecessors=explicit,instruction_predecessors=observed,sample_states=samples[n]))
r=dict(diagnostic_only=True,indexed_verdict_unchanged=True,captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),log_capacity=1073741823,coverage='Retained rotating log buffer; visit counts cover captured records.',trace_discontinuities=discontinuities,predecessor_method='Explicit from/to records and consecutive instruction records validated against displayed static successors; discontinuities excluded.',source_commit='ac770445f014da60c78ac4fdb606ef88033d219a',restored_source_commit='ed239134c887c02ca4cc2a2a2cf7349c070fdc28',top=rows)
(R/'analysis.json').write_text(json.dumps(r,indent=2)+'\n')
print('captured visits',r['captured_instruction_visits'],'distinct',r['distinct_instructions'])
for row in rows[:8]:
 print('B'+str(row['B']),'visits',row['visits'],'diff',','.join(row['differing']),'P',row['source']['P'])
