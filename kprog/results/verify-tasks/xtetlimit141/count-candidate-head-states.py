import gzip,re,json,csv,collections,sys
from pathlib import Path
log,visits,out=sys.argv[1:4]
heads=json.loads(Path('/workspaces/kprog-raw/xtetlimit141/candidate-head-B.json').read_text())
counts={int(r['B']):int(r['visits']) for r in csv.DictReader(open(visits),delimiter='\t')}
seen={b:set() for b in heads.values()};entries=collections.Counter();snapshots=collections.Counter();bindings={b:collections.defaultdict(set) for b in heads.values()}
with gzip.open(log,'rt',errors='replace') as f:
 for line in f:
  m=re.match(r'^(\d+): \([0-9a-f]{2}\)',line)
  if m and int(m[1]) in seen:entries[int(m[1])]+=1
  m=re.match(r'^(?:from \d+ to )?(\d+): (R\d+=.*)',line)
  if not m or int(m[1]) not in seen:continue
  b=int(m[1]);state=m[2].strip();ids={}
  def identity(m):
   key=m[1]
   if key not in ids:ids[key]=len(ids)+1
   return 'id='+str(ids[key])
  state=re.sub(r'(?<!\w)id=(\d+)',identity,state)
  seen[b].add(state);snapshots[b]+=1
  for key,value in re.findall(r'(R\d+|fp-\d+)=([^ ]+)',state):bindings[b][key].add(value)
rows=[]
for p,b in heads.items():
 rows.append(dict(P=p,B=b,full_counter_visits=counts.get(b),captured_instruction_entries=entries[b],explicit_incoming_snapshots=snapshots[b],observed_distinct_incoming_signatures=len(seen[b]),varying_bindings={k:len(v) for k,v in bindings[b].items() if len(v)>1}))
Path(out).write_text(json.dumps(dict(source_commit='caee535dbe',log=log,scope='Observed explicit incoming snapshots in retained rotating capture; instruction counters measure visits, not distinct abstract states. Consistent per-snapshot renaming of scalar IDs preserves identity relationships.',heads=rows),indent=2)+'\n')
for x in rows:print({k:v for k,v in x.items() if k!='varying_bindings'})
