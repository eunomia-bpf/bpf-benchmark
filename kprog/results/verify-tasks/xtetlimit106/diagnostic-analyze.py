from pathlib import Path
import collections,re,json,gzip,shutil
R=Path('/workspaces/kprog-raw/xtetlimit106/diagnostic')
p=R/'full-state.log';counts=collections.Counter();inst={};pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
with p.open('rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if m:
   n=int(m[1]);counts[n]+=1;inst.setdefault(n,line.strip().split(';')[0].strip())
top=counts.most_common(20);samples={n:[] for n,c in top};seen={n:set() for n,c in top}
with p.open('rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if not m or int(m[1]) not in samples:continue
  n=int(m[1]);state=line.split(';',1)[1].strip() if ';' in line else ''
  if state and state not in seen[n] and len(seen[n])<80:seen[n].add(state);samples[n].append(state)
report=dict(diagnostic_only=True,indexed_verdict_unchanged=True,request='post-13aOPX',source_commit='abb55f21ab00ed3ea657a3442da935de519d00d2',log_bytes=p.stat().st_size,captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),hotspots=[dict(B=n,visits=c,instruction=inst[n],sample_states=samples[n]) for n,c in top])
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
with p.open('rb') as source,gzip.open(str(p)+'.gz','wb') as target:shutil.copyfileobj(source,target)
p.unlink()
print('captured visits',sum(counts.values()),'distinct',len(counts))
