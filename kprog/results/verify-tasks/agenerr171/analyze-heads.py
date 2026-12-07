from pathlib import Path
import gzip,re,json,collections,sys
sys.path.insert(0,'/workspaces/kprog-raw/agenerr169')
from map_candidate import location
r=Path('/workspaces/kprog-raw/agenerr171');log=Path('/workspaces/kprog-raw/agenerr170/diagnostic/full-state.log.gz')
counts=collections.Counter();snapshots=collections.defaultdict(list)
with gzip.open(log,'rt',errors='replace') as f:
 for line in f:
  m=re.match(r'^(\d+): \(85\) call bpf_iter_num_next',line)
  if m:counts[int(m[1])]+=1
  m=re.match(r'^from (\d+) to (\d+): (.*)',line)
  if m and int(m[2])==int(m[1])+1:snapshots[int(m[1])].append(m[3])
report={'capture':str(log),'source_commit':'e26e213a21','heads':[]};tokens=re.compile(r'(?<![a-zA-Z0-9_])(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
for n,count in counts.most_common(3):
 values=collections.defaultdict(set)
 for raw in snapshots[n]:
  raw=re.sub(r' refs=.*','',raw);matches=list(tokens.finditer(raw))
  for i,m in enumerate(matches):
   v=raw[m.end():matches[i+1].start() if i+1<len(matches) else len(raw)].strip()
   v=re.sub(r'(?:ref_obj_id|ref_id|id)=\d+',lambda x:x[0].split('=')[0]+'=*',v)
   values[m[1]].add(v)
 diff={k:sorted(v) for k,v in values.items() if len(v)>1}
 entry=dict(B=n,visits=count,location=location(n),snapshots=len(snapshots[n]),differing=diff)
 report['heads'].append(entry)
 print(n,count,entry['location'].get('P'),len(snapshots[n]),','.join(diff))
(r/'loop-head-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
