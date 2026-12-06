import collections,re,json
from pathlib import Path
R=Path('/workspaces/kprog-raw/xtetlimit109/diagnostic');p=R/'full-state.log'
counts=collections.Counter();instructions={};pattern=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
with p.open(errors='replace') as f:
 for line in f:
  m=pattern.match(line)
  if m:
   n=int(m[1]);counts[n]+=1;instructions.setdefault(n,line.strip().split(';')[0].strip())
top=counts.most_common(12);samples={n:[] for n,c in top}
with p.open(errors='replace') as f:
 for line in f:
  m=pattern.match(line)
  if m and int(m[1]) in samples:
   n=int(m[1]);state=line.strip()
   if len(samples[n])<30 and state not in samples[n]:samples[n].append(state)
report=dict(diagnostic_only=True,indexed_verdict_unchanged=True,request='post-13aOPX',source_commit='601cb56ea4e4d62c816620b107dad5f2a95c57a5',log_bytes=p.stat().st_size,captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),hotspots=[dict(B=n,visits=c,instruction=instructions[n],sample_states=samples[n]) for n,c in top])
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='hotspots'}));print('hotspots',top)

import bisect
mapping=json.loads((R.parent/'native-btf-map.json').read_text());records=sorted(mapping['B_to_P'],key=lambda x:x['B']);indices=[r['B'] for r in records]
summary={k:v for k,v in report.items() if k!='hotspots'};summary['hotspots']=[]
for h in report['hotspots']:
 idx=bisect.bisect_right(indices,h['B'])-1;exact=records[idx]
 known=next((row for row in reversed(records[:idx+1]) if 'P' in row),None)
 small={k:v for k,v in h.items() if k!='sample_states'};small['nearest_btf_B']=exact['B'];small['direct_native_P']=exact.get('P');small['preceding_native_P']=known['P'] if known else None
 if known:
  pc=int(known['P'],16);small['native_context']=[i for i in mapping['native'] if abs(int(i['P'],16)-pc)<=18]
 summary['hotspots'].append(small)
(R/'diagnostic-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
