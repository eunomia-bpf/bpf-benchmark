import csv,gzip,json,re,collections
from pathlib import Path
R=Path('/workspaces/kprog-raw/xtetlimit142')
base=Path('/workspaces/kprog-raw/xtetlimit138');mapping=json.loads(Path('/workspaces/kprog-raw/xtetlimit137/native-btf-map.json').read_text())
heads={p:min(x['B'] for x in mapping['B_to_P'] if x.get('P')==p) for p in ['0x1cf5','0x1d1f','0x1d41','0x20b8']}
counts={int(x['B']):int(x['visits']) for x in csv.DictReader((base/'diagnostic/visits.tsv').open(),delimiter='\t')}
seen={b:set() for b in heads.values()};entries=collections.Counter();snapshots=collections.Counter();bindings={b:collections.defaultdict(set) for b in heads.values()}
with gzip.open(base/'diagnostic/full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  m=re.match(r'^(\d+): \([0-9a-f]{2}\)',line)
  if m and int(m[1]) in seen:entries[int(m[1])]+=1
  m=re.match(r'^(?:from \d+ to )?(\d+): (R\d+=.*)',line)
  if not m or int(m[1]) not in seen:continue
  b=int(m[1]);state=m[2].strip();ids={}
  def identity(m):
   if m[1] not in ids:ids[m[1]]=len(ids)+1
   return 'id='+str(ids[m[1]])
  state=re.sub(r'(?<!\w)id=(\d+)',identity,state);seen[b].add(state);snapshots[b]+=1
  for key,value in re.findall(r'(R\d+|fp-\d+)=([^ ]+)',state):bindings[b][key].add(value)
rows=[dict(P=p,B=b,full_counter_visits=counts.get(b),captured_instruction_entries=entries[b],explicit_incoming_snapshots=snapshots[b],observed_distinct_incoming_signatures=len(seen[b]),varying_bindings={k:len(v) for k,v in bindings[b].items() if len(v)>1}) for p,b in heads.items()]
(R/'xtetlimit138-head-states.json').write_text(json.dumps(dict(source_commit=mapping['source_commit'],heads=rows),indent=2)+'\n')
comparison={}
for task,f in [('xtetlimit138',R/'xtetlimit138-head-states.json'),('xtetlimit140',Path('/workspaces/kprog-raw/xtetlimit141/before-head-states.json')),('xtetlimit141',Path('/workspaces/kprog-raw/xtetlimit141/after-head-states.json'))]:
 d=json.loads(f.read_text());comparison[task]=dict(source_commit=d['source_commit'],heads=[{k:v for k,v in row.items() if k!='varying_bindings'} for row in d['heads']])
(R/'head-comparison.json').write_text(json.dumps(comparison,indent=2)+'\n')
for task,d in comparison.items():print(task,[(x['P'],x['full_counter_visits'],x['observed_distinct_incoming_signatures'],x['explicit_incoming_snapshots']) for x in d['heads']])
