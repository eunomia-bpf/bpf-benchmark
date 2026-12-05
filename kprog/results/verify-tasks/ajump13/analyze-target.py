from pathlib import Path
import collections,gzip,re,tarfile,json,datetime
R=Path('/workspaces/kprog-raw/ajump13');D=R/'diagnostic';D.mkdir(exist_ok=True)
with tarfile.open(R/'ajump13-diagnostic-result.tar.gz') as t:
 for m in t:
  assert m.isfile() and '/' not in m.name
  with t.extractfile(m) as src,(D/m.name).open('wb') as dst:
   import shutil
   shutil.copyfileobj(src,dst)
counts=collections.Counter(); instructions={};values=collections.defaultdict(lambda:collections.defaultdict(set));samples=collections.defaultdict(list);target=range(3716,3731);rx=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)');tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=');branches=collections.Counter();previous='';context=[]
with gzip.open(D/'full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  line=line.lstrip('\x00');m=rx.match(line)
  if m:
   n=int(m[1]);counts[n]+=1;instructions.setdefault(n,line.strip().split(';')[0])
   if n in target:
    state=line.split(';',1)[1].strip() if ';' in line else ''
    parts=list(tokens.finditer(state))
    for i,x in enumerate(parts):values[n][x[1]].add(state[x.end():parts[i+1].start() if i+1<len(parts) else len(state)].strip())
    if len(samples[n])<8:samples[n].append({'previous':previous.strip(),'state':state})
  if 'from ' in line and ('3723' in line or '3724' in line):branches[line.strip()]+=1
  previous=line
report={'diagnostic_only':True,'finished_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'visits':sum(counts.values()),'distinct_instructions':len(counts),'hotspots':counts.most_common(12),'target':{str(n):{'count':counts[n],'instruction':instructions.get(n),'values':{k:sorted(v) for k,v in values[n].items()},'samples':samples[n]} for n in target},'target_branches':dict(branches)}
(R/'target-evidence.json').write_text(json.dumps(report,indent=2)+'\n');(R/'analysis.done').write_text(report['finished_utc']+'\n')
