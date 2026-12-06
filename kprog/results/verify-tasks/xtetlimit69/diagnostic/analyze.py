from pathlib import Path
from elftools.elf.elffile import ELFFile
import collections,json,re,gzip,hashlib
D=Path('/workspaces/kprog-raw/xtetlimit69/diagnostic')
p=D/'full-state.log'
counts=collections.Counter();states=collections.defaultdict(collections.Counter);instructions={}
pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
with p.open(errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if not m:continue
  n=int(m[1]);counts[n]+=1
  if 36665<=n<=36690:
   ins,sep,state=line.partition(';');instructions[n]=ins.strip()
   if sep:states[n][state.strip()]+=1
summary=dict(diagnostic_only=True,indexed_verdict_unchanged=True,source_commit='299a72e667d6b8d599051863c4e98a94c02cab4c',captured_visits=sum(counts.values()),distinct_instructions=len(counts),hotspots=counts.most_common(16),target=[])
for n in sorted(states):
 summary['target'].append(dict(B=n,visits=counts[n],distinct_states=len(states[n]),instruction=instructions[n],states=states[n].most_common(40)))
(D/'histogram.json').write_text(json.dumps(summary,indent=2)+'\n')
with p.open('rb') as src,gzip.open(str(p)+'.gz','wb',compresslevel=1) as out:
 import shutil;shutil.copyfileobj(src,out)
p.unlink()
print(json.dumps({k:v for k,v in summary.items() if k!='target'}))
