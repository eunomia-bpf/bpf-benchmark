from pathlib import Path
from elftools.elf.elffile import ELFFile
import collections,json,re,gzip,hashlib
D=Path('/workspaces/kprog-raw/xtetlimit70/diagnostic')
p=D/'full-state.log'
counts=collections.Counter();states=collections.defaultdict(collections.Counter);instructions={}
full=collections.defaultdict(collections.Counter);fields=collections.defaultdict(lambda:collections.defaultdict(collections.Counter))
pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
with p.open(errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if not m:
   z=re.match(r'^(380[2-6][0-9]): (R.*)',line)
   if z:
    n=int(z[1]);v=z[2].strip();full[n][v]+=1
    for key,value in re.findall(r'(R\d+(?:_w)?|fp-\d+)=([^ ]+(?: [^= ]+)*?)(?= (?:R\d+(?:_w)?|fp-\d+)=|$)',v):
     fields[n][key][re.sub(r'id=\d+,?','',value)]+=1
   continue
  n=int(m[1]);counts[n]+=1
  if 38020<=n<=38065:
   ins,sep,state=line.partition(';');instructions[n]=ins.strip()
   if sep:states[n][state.strip()]+=1
summary=dict(diagnostic_only=True,indexed_verdict_unchanged=True,source_commit='ccc2dd349e95626642b35380d7b1d10890d58e71',captured_visits=sum(counts.values()),distinct_instructions=len(counts),hotspots=counts.most_common(16),target=[])
for n in sorted(states):
 summary['target'].append(dict(B=n,visits=counts[n],distinct_states=len(states[n]),instruction=instructions[n],states=states[n].most_common(40)))
summary['full_state_counts']={str(n):dict(visits=sum(c.values()),distinct=len(c),varying_fields={k:v.most_common(32) for k,v in fields[n].items() if len(v)>1},sample=c.most_common(3)) for n,c in full.items()}
(D/'histogram.json').write_text(json.dumps(summary,indent=2)+'\n')
with p.open('rb') as src,gzip.open(str(p)+'.gz','wb',compresslevel=1) as out:
 import shutil;shutil.copyfileobj(src,out)
p.unlink()
print(json.dumps({k:v for k,v in summary.items() if k!='target'}))
