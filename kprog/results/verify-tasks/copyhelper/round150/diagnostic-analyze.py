from pathlib import Path
from collections import Counter,defaultdict
import re,json
from map_b import mapb
R=Path('/workspaces/kprog-raw/copyhelper150/diagnostic')
counts=Counter();instructions={};pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
with (R/'full-state.log').open('rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if m:
   n=int(m[1]);counts[n]+=1;instructions.setdefault(n,line.strip().split(';')[0].strip())
top=counts.most_common(64);samples={n:[] for n,c in top};seen={n:set() for n,c in top}
with (R/'full-state.log').open('rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if not m or int(m[1]) not in samples:continue
  n=int(m[1]);state=line.split(';',1)[1].strip() if ';' in line else ''
  if state and state not in seen[n] and len(seen[n])<16:seen[n].add(state);samples[n].append(state)
regions=Counter()
for n,c in counts.items():
 r=mapb(n);regions[(r.get('P'),r['line'])]+=c
report=dict(diagnostic_only=True,indexed_verdict_unchanged=True,request='post-fg2gAp',source_commit='986cdd419c7b3d1c03a59cfd46ad2abe04b64d7b',log_bytes=(R/'full-state.log').stat().st_size,captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),hotspots=[dict(**mapb(n),visits=c,instruction=instructions[n],sample_states=samples[n]) for n,c in top],source_regions=[dict(P=p,line=l,visits=c) for (p,l),c in regions.most_common(32)],instruction_counts={str(n):c for n,c in counts.items()})
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
small={k:v for k,v in report.items() if k!='instruction_counts'};small['hotspots']=[{k:v for k,v in h.items() if k!='sample_states'} for h in report['hotspots']]
(R/'summary.json').write_text(json.dumps(small,indent=2)+'\n')
print('captured visits',report['captured_instruction_visits'],'distinct',report['distinct_instructions'])
for h in small['hotspots'][:6]: print('B'+str(h['B']),'visits',h['visits'],'native',h.get('P'),'line',h['line'])
