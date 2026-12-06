from pathlib import Path
import collections,gzip,json,re
R=Path('/workspaces/kprog-raw/xtetlimit86');D=R/'diagnostic'
pat=re.compile(r'^from (\d+) to (\d+): (.*)')
counts=collections.Counter();samples=collections.defaultdict(list);seen=collections.defaultdict(set);tail=collections.deque(maxlen=30)
with gzip.open(D/'full-state.log.gz','rt',errors='replace') as stream:
 for line in stream:
  tail.append(line[:2000]);m=pat.match(line)
  if not m:continue
  source,target=int(m[1]),int(m[2]);counts[target]+=1
  if (31090<=target<=31240 or 29800<=target<=29950 or target in [30582,30808]) and len(samples[target])<40 and m[3] not in seen[target]:
   seen[target].add(m[3]);samples[target].append(dict(source=source,state=m[3]))
report=dict(incoming_branch_counts=counts.most_common(30),samples=dict(samples),tail=list(tail))
(R/'arrival-states.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(dict(incoming_branch_counts=counts.most_common(12),sample_target_counts={k:len(v) for k,v in samples.items()},final_summary=[x.strip() for x in tail if 'processed 'in x or 'limit'in x or 'stack depth'in x])))
