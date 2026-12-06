from pathlib import Path
import gzip,re,json,collections
R=Path('/workspaces/kprog-raw/aframe132')
want={19070,19117,25908,25942,25948,25954,25958,25961,26152,26201}
counts=collections.Counter();states={n:[] for n in want};inst={}
with gzip.open('/workspaces/kprog-raw/aframe131/diagnostic/full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  m=re.match(r'^(\d+): \(',line)
  if not m or int(m[1]) not in want:continue
  n=int(m[1]);counts[n]+=1;inst.setdefault(n,line.split(';')[0].strip())
  st=line.split(';',1)[1].strip() if ';' in line else ''
  st=re.sub(r'id=\d+','id=*',st)
  if st not in states[n] and len(states[n])<6:states[n].append(st)
x=[dict(B=n,visits=counts[n],instruction=inst.get(n),normalized_sample_states=states[n]) for n in sorted(want)]
(R/'state-split-evidence.json').write_text(json.dumps(x,indent=2)+'\n')
print('recorded',len(x),'branch sites',sum(counts.values()),'visits')
