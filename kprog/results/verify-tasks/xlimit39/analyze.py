from pathlib import Path
import collections,re,json,io,contextlib,hashlib
R=Path('/workspaces/kprog-raw/xlimit39/diagnostic');O=Path('/workspaces/kprog-raw/xlimit39/diagnostic')
ns={}
source=Path('/workspaces/kprog-raw/xlsframe13/evidence.py').read_text();prefix=source.split(' mappings=')[0];prefix=prefix.replace('/workspaces/kprog-raw/xlsframe12/fix','/workspaces/kprog-raw/xlimit38').replace('post-LSEu4v','post-g3rXmG')
# Retain the ELF file while decoding its debug line records.
exec(prefix+'\n map_function=mapb\n',ns)
mapb=ns['map_function']
counts=collections.Counter();inst={};pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
p=R/'full-state.log'
with p.open('rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if m:
   n=int(m[1]);counts[n]+=1;inst.setdefault(n,line.strip().split(';')[0].strip())
top=counts.most_common(12);samples={n:[] for n,c in top};seen={n:set() for n,c in top};tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
with p.open('rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if not m or int(m[1]) not in samples:continue
  n=int(m[1]);state=line.split(';',1)[1].strip() if ';' in line else ''
  if state and state not in seen[n] and len(seen[n])<80:seen[n].add(state);samples[n].append(state)
report=dict(diagnostic_only=True,indexed_verdict_unchanged=True,request='post-g3rXmG',source_commit='a2447bcd18639fa1a8d325a4246b2694e64a0ca7',log_bytes=p.stat().st_size,captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),hotspots=[])
for n,c in top:
 values=collections.defaultdict(set)
 for state in samples[n]:
  matches=list(tokens.finditer(state))
  for i,m in enumerate(matches):values[m[1]].add(state[m.end():matches[i+1].start() if i+1<len(matches) else len(state)].strip())
 differing={k:sorted(v) for k,v in values.items() if len(v)>1}
 report['hotspots'].append(dict(**mapb(n),visits=c,instruction=inst[n],sample_states=samples[n],differing=differing))
report['native_copy_call_sites']=json.loads(Path('/workspaces/kprog-raw/xlimit38/copy-call-sites.json').read_text())
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
small=dict(report);small['hotspots']=[{k:v for k,v in h.items() if k not in ['sample_states','differing']}|dict(differing_registers_or_slots=list(h['differing'])) for h in report['hotspots']]
(O/'diagnostic-summary.json').write_text(json.dumps(small,indent=2)+'\n')
print('captured visits',report['captured_instruction_visits'],'distinct',report['distinct_instructions'])
for h in small['hotspots'][:6]:print('B'+str(h['B']),'visits',h['visits'],'native',h.get('P'),'varying',','.join(h['differing_registers_or_slots']))
