import gzip,json,re,collections
from pathlib import Path
r=Path('/workspaces/kprog-raw/copyhelper226');src=Path('/workspaces/kprog-raw/copyhelper225/diagnostic')
h=json.loads((src/'histogram.json').read_text());top=h['hotspots'][:3];heads={x['B'] for x in top}
values={n:collections.defaultdict(collections.Counter) for n in heads};raw={n:collections.defaultdict(collections.Counter) for n in heads};visits=collections.Counter()
pattern=re.compile(r'^(\d+): (R\d.*)$');tokens=re.compile(r'(?<!\S)(R\d+(?:_[a-z]+)?|fp-\d+)=')
with gzip.open(src/'full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  m=pattern.match(line)
  if not m or int(m[1]) not in heads:continue
  n=int(m[1]);visits[n]+=1;state=m[2].strip();fields=list(tokens.finditer(state))
  for i,k in enumerate(fields):
   v=state[k.end():fields[i+1].start() if i+1<len(fields) else len(state)].strip()
   raw[n][k[1]][v]+=1
   v=re.sub(r'\b(?:ref_obj_id|id)=\d+,?','',v);v=re.sub(r'\s+refs=[^\s]+','',v)
   values[n][k[1]][v]+=1
report={'source_commit':h['source_commit'],'input_log':str(src/'full-state.log.gz'),'method':'Full entry-state lines before instruction execution; scalar identity and appended refs annotation normalized separately. Printed fields are retained; liveness beyond printed state is not inferred.','heads':[]}
for old in top:
 n=old['B'];d=dict(B=n,instruction_visits=old['visits'],full_entry_states=visits[n],location=old['location'],native_context=old['native_context'],P_candidates=old['P_candidates'],fields={})
 for k,c in values[n].items():
  d['fields'][k]={'distinct_normalized':len(c),'distinct_printed':len(raw[n][k]),'normalized':dict(c),'printed_examples':raw[n][k].most_common(3)}
 report['heads'].append(d)
(r/'full-entry-states.json').write_text(json.dumps(report,indent=2)+'\n')
for d in report['heads']:
 changes=[k for k,v in d['fields'].items() if v['distinct_normalized']>1]
 print('B',d['B'],'entry states',d['full_entry_states'],'varying',','.join(changes),flush=True)
(r/'analyze.exit').write_text('0\n')
