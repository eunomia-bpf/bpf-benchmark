from pathlib import Path
import gzip,json,re,collections
R=Path('/workspaces/kprog-raw/xlsframe105/diagnostic')
x=json.loads((R/'histogram.json').read_text());hot={v['B'] for v in x['hotspots'][:8]};samples={n:[] for n in hot};seen={n:set() for n in hot};p=re.compile(r'^(\d+): \(')
with gzip.open(R/'full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  m=p.match(line)
  if m and int(m[1]) in hot:
   n=int(m[1]);s=line.split(';',1)[1].strip() if ';' in line else ''
   s=re.sub(r' ?refs=[\d,]+','',s)
   if s and s not in seen[n] and len(samples[n])<80:seen[n].add(s);samples[n].append(s)
for h in x['hotspots']:
 if h['B'] in samples:h['sample_states']=samples[h['B']]
(R/'state-samples.json').write_text(json.dumps(x,indent=2)+'\n')
for h in x['hotspots'][:6]:print(json.dumps(dict(B=h['B'],visits=h['visits'],distinct_samples=len(h.get('sample_states',[])),first_samples=h.get('sample_states',[])[:2])))
