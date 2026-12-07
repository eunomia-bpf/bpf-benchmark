from pathlib import Path
from map_capture import main_insns, location
import collections,re,gzip,tarfile,json
R=Path('/workspaces/kprog-raw/agenerr164');A=R/'agenerr164-diagnostic-result.tar.gz';out=R/'diagnostic';out.mkdir(exist_ok=True)
with tarfile.open(A) as t:
 for m in t:
  assert m.isfile() and '/' not in m.name
  (out/m.name).write_bytes(t.extractfile(m).read())
p=out/'full-state.log.gz';counts=collections.Counter();inst={};pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
with gzip.open(p,'rt',errors='replace') as f:
 for l in f:
  m=pat.match(l)
  if m:
   n=int(m[1]);counts[n]+=1;inst.setdefault(n,l.strip().split(';')[0].strip())
top=counts.most_common(12)+collections.Counter({n:c for n,c in counts.items() if n<main_insns}).most_common(12);top=list(dict(top).items());samples={n:[] for n,c in top};seen={n:set() for n,c in top};tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
with gzip.open(p,'rt',errors='replace') as f:
 for l in f:
  m=pat.match(l)
  if not m or int(m[1]) not in samples:continue
  n=int(m[1]);state=l.split(';',1)[1].strip() if ';' in l else ''
  if state and state not in seen[n] and len(seen[n])<80:seen[n].add(state);samples[n].append(state)
report={'diagnostic_only':True,'captured_instruction_visits':sum(counts.values()),'distinct_instructions':len(counts),'top':[]}
for n,c in top:
 values=collections.defaultdict(set)
 for state in samples[n]:
  matches=list(tokens.finditer(state))
  for i,m in enumerate(matches):values[m[1]].add(state[m.end():matches[i+1].start() if i+1<len(matches) else len(state)].strip())
 differing={k:sorted(v) for k,v in values.items() if len(v)>1}
 report['top'].append({'B':n,'visits':c,'instruction':inst[n],'sample_states':samples[n],'differing':differing})
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
print('prefix visits',report['captured_instruction_visits'],'distinct instructions',report['distinct_instructions'])
for v in report['top'][:3]+[v for v in report['top'] if v['B']<30856][:3]:print('B'+str(v['B']),'visits',v['visits'],'differing',','.join(v['differing']))

from map_capture import location
for item in report['top']:
 item.update(location(item['B']))
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
evidence={'source_commit':'b5b0e0398469b1f2720885a27645f6d81eb1835e','capture_instruction_records':report['captured_instruction_visits'],'distinct_instructions':report['distinct_instructions'],'capture_scope':'Retained rotating state prefix; visit counts describe that prefix.','top':[{k:v for k,v in row.items() if k not in ('sample_states','differing')} for row in report['top'][:12]],'first_refusal':json.loads((R/'first-refusal.json').read_text())}
(R/'instruction-evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
for row in evidence['top'][:3]: print('mapping',row['B'],row['visits'],row.get('P'),row['text'][:100])
