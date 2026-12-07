from pathlib import Path
import bisect,collections,gzip,json,re,tarfile
R=Path('/workspaces/kprog-raw/atetframe357'); out=R/'diagnostic';out.mkdir(exist_ok=True)
with tarfile.open(R/'atetframe357-diagnostic-result.tar.gz') as tar:
 for m in tar:
  if m.isfile():
   with tar.extractfile(m) as src,(out/Path(m.name).name).open('wb') as dst:
    import shutil
    shutil.copyfileobj(src,dst)
p=out/'full-state.log.gz';counts=collections.Counter();instructions={};targets=set();backedges=collections.Counter()
ins=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)');jump=re.compile(r'goto pc(-\d+)');tokens=re.compile(r'\b(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
with gzip.open(p,'rt',errors='replace') as f:
 for line in f:
  m=ins.match(line)
  if not m:continue
  n=int(m[1]);counts[n]+=1;instructions.setdefault(n,line.strip().split(';')[0].strip())
  j=jump.search(m[3])
  if j:
   dest=n+1+int(j[1]); targets.add(dest);backedges[(n,dest)]+=1
mapping=json.loads(Path('/workspaces/kprog-raw/atetframe357/source-map.json').read_text());mapping.sort(key=lambda v:v['B']);keys=[v['B'] for v in mapping]
def native(n):
 i=bisect.bisect_right(keys,n)-1
 return {k:mapping[i].get(k) for k in ('P','line','source_line_matches')} if i>=0 else {'P':None}
heads=sorted((n for n in targets if n in counts),key=lambda n:(-counts[n],n))[:3]
values={n:collections.defaultdict(collections.Counter) for n in heads};origins={n:collections.Counter() for n in heads};samples={n:[] for n in heads}
previous=''
with gzip.open(p,'rt',errors='replace') as f:
 for line in f:
  m=ins.match(line)
  if not m:
   previous=line.strip() if tokens.search(line) else ''
   continue
  n=int(m[1])
  if n in values:
   state=line.split(';',1)[1].strip() if ';' in line else ''
   origin='instruction annotation'
   if previous and tokens.search(previous):state=previous;origin='preceding state record'
   if state:
    origins[n][origin]+=1
    matches=list(tokens.finditer(state))
    for i,t in enumerate(matches):
     value=state[t.end():matches[i+1].start() if i+1<len(matches) else len(state)].strip()
     values[n][t[1]][value]+=1
    if len(samples[n])<8:samples[n].append({'origin':origin,'state':state})
  previous=''
rows=[{'B':n,'visits':counts[n],'instruction':instructions[n],**native(n)} for n in sorted(counts)]
(R/'instruction-histogram.json').write_text(json.dumps({'scope':'All instruction records retained in the diagnostic buffer; counts describe captured visits.','captured_instruction_visits':sum(counts.values()),'distinct_instructions':len(counts),'instructions':rows},indent=2)+'\n')
report={'request':'post-BZEDvA','source_commit':'0a6b92a808781935cac4ca749f3f079494408a46','indexed_verdict':'refused','indexed_processed':16777217,'indexed_first_B':83381,'indexed_first_P':'0x196c','diagnostic_only':True,'captured_instruction_visits':sum(counts.values()),'distinct_instructions':len(counts),'loop_head_method':'Targets of negative-offset jumps present in captured instruction records, ranked by captured target visits.','state_scope':'Register and stack values explicitly printed at a head or its preceding state record; annotation omissions are not reconstructed.','top_loop_heads':[]}
for n in heads:
 differing={name:dict(v) for name,v in values[n].items() if len(v)>1}
 report['top_loop_heads'].append({'B':n,**native(n),'visits':counts[n],'instruction':instructions[n],'backedges':[{'B':src,'captured_visits':c} for (src,dst),c in backedges.items() if dst==n],'state_origins':dict(origins[n]),'differing_registers':{k:v for k,v in differing.items() if k.startswith('R')},'differing_stack_slots':{k:v for k,v in differing.items() if k.startswith('fp')},'samples':samples[n]})
(R/'loop-head-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
status={'status':'capture analyzed','captured_instruction_visits':sum(counts.values()),'loop_heads':[{'B':v['B'],'P':v['P'],'visits':v['visits'],'registers':list(v['differing_registers']),'stack_slots':list(v['differing_stack_slots'])} for v in report['top_loop_heads']],'next':'Inspect the differing live values at the heaviest loop head; implement a semantics-preserving lowering change in a fresh task worktree, generate only post-BZEDvA, compare B, and load a changed B once.'}
(R/'finish-status.json').write_text(json.dumps(status,indent=2)+'\n');print(json.dumps(status))
