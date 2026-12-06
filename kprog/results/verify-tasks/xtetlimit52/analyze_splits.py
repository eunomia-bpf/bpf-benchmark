from pathlib import Path
import gzip,re,json,collections,hashlib
R=Path('/workspaces/kprog-raw/xtetlimit52')
source=Path('/workspaces/kprog-raw/xtetlimit51/diagnostic/full-state.log.gz')
tokens=re.compile(r'(?<![A-Za-z0-9_])(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
instruction=re.compile(r'^(\d+): \(([a-f0-9]{2})\) ')
branch=re.compile(r'^\d+: (R\d+(?:_w)?=)')
state={};have_full=False;counts=collections.Counter();domains=collections.defaultdict(lambda:collections.defaultdict(collections.Counter));joints=collections.defaultdict(collections.Counter);last_from=None;edges=collections.Counter();inst={};emitted=collections.defaultdict(lambda:collections.defaultdict(collections.Counter))
def parse(s):
 ts=list(tokens.finditer(s));return {t[1]:s[t.end():ts[i+1].start() if i+1<len(ts) else len(s)].strip() for i,t in enumerate(ts)}
def normalized(s):return re.sub(r'id=\d+','id=*',s)
with gzip.open(source,'rt',errors='replace') as f:
 for line in f:
  if line.startswith('from '):
   if tokens.search(line):
    state=parse(line);have_full=True;last_from=line.split(':',1)[0]
   continue
  m=instruction.match(line)
  if m:
   n=int(m[1])
   if 31917<=n<=31925:
    counts[n]+=1;inst[n]=line.split(';',1)[0].strip();edges[last_from]+=1
    if ';' in line:
     for k,v in parse(line.split(';',1)[1]).items():emitted[n][k][normalized(v)]+=1
    if have_full:
     clean={k:normalized(v) for k,v in state.items()}
     for k,v in clean.items():domains[n][k][v]+=1
     joints[n][json.dumps(clean,sort_keys=True)]+=1
   if ';' in line:state.update(parse(line.split(';',1)[1]))
  elif branch.match(line):state.update(parse(line))
rows=[]
for n in range(31917,31926):
 rows.append({'B':n,'visits':counts[n],'instruction':inst.get(n),'observed_entry_snapshot_count':sum(joints[n].values()),'distinct_normalized_snapshots':len(joints[n]),'entry_domains':{k:dict(v) for k,v in domains[n].items()}})
previous=json.loads(Path('/workspaces/kprog-raw/xtetlimit51/indexed-store-states.json').read_text())
for x in previous:
 n=x['B'];assert counts[n]==x['visits'];assert {k:dict(v) for k,v in emitted[n].items()}==x['domains']
(R/'analysis-validation.json').write_text(json.dumps({'previous_instruction_domain_rows_matched':len(previous),'entry_snapshots_at_B31920':sum(joints[31920].values()),'B31920_visits':counts[31920],'first_visit_without_preceding_full_state':1},indent=2)+'\n')
report={'source_log':str(source),'capture_identity':json.loads(Path('/workspaces/kprog-raw/xtetlimit51/capture-identity.json').read_text()),'method':'Initialize from printed from/to full states; apply subsequent instruction and branch register updates; ignore precision backtracking. Entry values are reconstructed printed snapshots, not a complete checker-state serialization. Scalar ids normalized; instruction logs do not report every invalidated slot or precision flag.','rows':rows}
(R/'state-splits.json').write_text(json.dumps(report,indent=2)+'\n')
for row in rows:
 n=row['B'];v={k:len(z) for k,z in row['entry_domains'].items() if len(z)>1}
 print(n,'visits',row['visits'],'snapshots',row['distinct_normalized_snapshots'],'varying',v)
print('B31920 selected domains', {k:dict(domains[31920][k]) for k in ['R5','fp-16','fp-96','fp-104']})
