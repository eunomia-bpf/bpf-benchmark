from pathlib import Path
import sys,re,json,collections,gzip
sys.path.insert(0,'/workspaces/kprog-raw/xframe198')
from map_evidence import mapb
R=Path('/workspaces/kprog-raw/xframe198/diagnostic')
p=R/'full-state.log';counts=collections.Counter();instructions={}
pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
with p.open(errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if m:
   n=int(m[1]);counts[n]+=1;instructions.setdefault(n,line.strip().split(';')[0].strip())
top=counts.most_common(12);samples={n:[] for n,c in top};seen={n:set() for n,c in top}
with p.open(errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if m and int(m[1]) in samples:
   n=int(m[1]);state=line.split(';',1)[1].strip() if ';' in line else ''
   if state and state not in seen[n] and len(seen[n])<64:seen[n].add(state);samples[n].append(state)
report=dict(diagnostic_only=True,indexed_verdict_unchanged=True,request='post-0s9h2j',source_commit='e29f6e9d57',captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),hotspots=[dict(**mapb(n),visits=c,state_samples=samples[n],decoded=instructions[n]) for n,c in top])
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
small=dict(report);small['hotspots']=[{k:v for k,v in h.items() if k!='state_samples'} for h in report['hotspots']]
(R.parent/'diagnostic-summary.json').write_text(json.dumps(small,indent=2)+'\n')
print('captured visits',report['captured_instruction_visits'],'distinct',report['distinct_instructions'])
for h in small['hotspots'][:4]: print('B',h['B'],'visits',h['visits'],'P',h.get('P'),'instruction',h['decoded'])
with p.open('rb') as f,gzip.open(R/'full-state.log.gz','wb') as out:
 import shutil;shutil.copyfileobj(f,out)
p.unlink()
