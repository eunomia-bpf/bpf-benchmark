from pathlib import Path
import collections,gzip,json,re,bisect
R=Path('/workspaces/kprog-raw/xtetlimit86');m=json.loads((R/'B-source-map.json').read_text());keys=[r['B'] for r in m]
pat=re.compile(r'^from (\d+) to (\d+): (.*)');tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
targets={30582,30920,30888,31128,31108};edges=collections.defaultdict(collections.Counter);fields=collections.defaultdict(lambda:collections.defaultdict(collections.Counter));combos=collections.defaultdict(collections.Counter);safe=collections.Counter()
with gzip.open(R/'diagnostic/full-state.log.gz','rt',errors='replace') as stream:
 for line in stream:
  q=pat.match(line)
  if not q or int(q[2]) not in targets:continue
  src,dst=int(q[1]),int(q[2]);edges[dst][src]+=1;state=re.sub(r'id=\d+,?','',q[3]);mts=list(tokens.finditer(state));vals={}
  if state=='safe':safe[dst]+=1
  for j,t in enumerate(mts):
   value=state[t.end():mts[j+1].start() if j+1<len(mts) else len(state)].strip();vals[t[1]]=value
   if t[1] in ['fp-96','fp-104','fp-368','fp-400','fp-408','fp-328','fp-16','R9']:fields[dst][t[1]][value]+=1
  if vals:combos[dst][json.dumps([vals.get(k) for k in ['fp-96','fp-104','fp-368','fp-400']])]+=1
report=[]
for dst in sorted(targets):
 report.append(dict(B=dst,source_record=m[bisect.bisect_right(keys,dst)-1],arrivals=sum(edges[dst].values()),safe=safe[dst],edges=[dict(B=src,count=n,source_record=m[bisect.bisect_right(keys,src)-1])for src,n in edges[dst].most_common()],fields={k:dict(v)for k,v in fields[dst].items()},field_combinations=dict(combos[dst])))
(R/'join-profile.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps([dict(B=r['B'],P=r['source_record'].get('P'),arrivals=r['arrivals'],edges=len(r['edges']),state_combinations=len(r['field_combinations']),field_value_counts={k:len(v)for k,v in r['fields'].items()})for r in report]))
