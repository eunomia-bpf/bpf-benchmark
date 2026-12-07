from pathlib import Path
from collections import Counter,defaultdict
import gzip,json,re
R=Path('/workspaces/kprog-raw/atetframe333');P=R/'diagnostic/full-state.log.gz'
ip=re.compile(r'^(\d+): \(');bp=re.compile(r'^from (\d+) to (\d+):\s*(.*)');tokens=re.compile(r'\b(R\d+(?:_[A-Za-z]+)?|fp-\d+(?:_[A-Za-z]+)?)=')
visits=Counter();resumed=Counter();snapshots=defaultdict(list)
with gzip.open(P,'rt',errors='replace') as f:
 for line in f:
  if m:=ip.match(line):visits[int(m[1])]+=1
  if m:=bp.match(line):
   key=(int(m[1]),int(m[2]));resumed[key]+=1
   if 94580 <= key[1] <= 94680 and len(snapshots[key])<24:snapshots[key].append(m[3].strip())
report=dict(request='post-BZEDvA',source_commit='c0fa419b470aefc12dc2e1461713ac051bd8bbc4',diagnostic_only=True,instruction_visits=sum(visits.values()),most_visited=visits.most_common(15),most_resumed=[dict(source=a,target=b,visits=n) for (a,b),n in resumed.most_common(15)],branch_states=[])
for (a,b),states in snapshots.items():
 fields=defaultdict(set)
 for state in states:
  ms=list(tokens.finditer(state))
  for i,m in enumerate(ms):fields[m[1]].add(state[m.end():ms[i+1].start() if i+1<len(ms) else len(state)].strip())
 report['branch_states'].append(dict(source=a,target=b,visits=resumed[(a,b)],samples=len(states),differing={k:sorted(v)[:8] for k,v in fields.items() if len(v)>1},sample_states=states[:3]))
(R/'state-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
print('instruction visits',report['instruction_visits'])
print('most visited',report['most_visited'][:5]);print('most resumed',report['most_resumed'][:5])
for row in report['branch_states']:
 print('resumed',row['source'],row['target'],row['visits'],'differing',','.join(row['differing']))
