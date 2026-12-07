from pathlib import Path
from collections import Counter,defaultdict
import gzip,re,json
R=Path('/workspaces/kprog-raw/atetframe333');fields=re.compile(r'\b(R\d+(?:_[A-Za-z]+)?|fp-\d+(?:_[A-Za-z]+)?)=')
insn=re.compile(r'^(\d+): \(');branch=re.compile(r'^from (\d+) to (\d+):\s*(.*)')
observed={};counts=Counter();values=defaultdict(lambda:defaultdict(set));samples=defaultdict(list)
targets={94603,94620,94621,94623,94624,94674}
def update(text):
 ms=list(fields.finditer(text))
 for i,m in enumerate(ms):
  observed[m[1]]=text[m.end():ms[i+1].start() if i+1<len(ms) else len(text)].strip()
with gzip.open(R/'diagnostic/full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  if m:=branch.match(line):observed={};update(m[3])
  m=insn.match(line)
  if m:
   b=int(m[1])
   if ';' in line:update(line.split(';',1)[1])
   if b in targets:
    counts[b]+=1
    for k,v in observed.items():values[b][k].add(re.sub(r'\b(?:ref_id|ref_obj_id|id)=\d+','id=*',re.sub(r'\s+refs=[^ ]+','',v)))
    if len(samples[b])<3:samples[b].append(dict(observed))
report=dict(request='post-BZEDvA',source_commit='c0fa419b47',method='Observed instruction annotations accumulated since the latest full from/to record; fields absent from an annotation retain the last observed value. Reference identifiers normalized only in difference counts.',sites=[])
for b in sorted(targets):
 report['sites'].append(dict(B=b,visits=counts[b],differing={k:dict(distinct=len(v),examples=sorted(v)[:4]) for k,v in values[b].items() if len(v)>1},samples=samples[b]))
(R/'observed-loop-states.json').write_text(json.dumps(report,indent=2)+'\n')
for site in report['sites']:print('B',site['B'],'visits',site['visits'],'differing',','.join(site['differing']))
