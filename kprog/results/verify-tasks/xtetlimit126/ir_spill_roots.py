"""Retain the source of the full-width incoming value that shares the deepest cell."""
from pathlib import Path
import re,json
R=Path('/workspaces/kprog-raw/xtetlimit126');j=json.loads((R/'backend-frame-evidence.json').read_text());g=Path(j['intermediates']);h,b=(g/'trusted_x86.bpf.greedy.mir').read_text().split('body:             |',1)
defs={};blocks={};n=None
for l in b.splitlines():
 m=re.match(r'  bb\.(\d+)',l)
 if m:n=int(m[1]);blocks[n]=l.strip()
 if '=' in l:
  for v in re.findall(r'%(\d+)(?:\.sub_\d+)?(?![\w.])',l.split('=',1)[0]):defs.setdefault(v,[]).append(dict(block=n,instruction=l.strip()))
refs=[]
for l in b.splitlines():
 m=re.match(r'  bb\.(\d+)',l)
 if m:n=int(m[1])
 if re.search(r'%stack\.252(?!\d)',l):refs.append(dict(block=n,instruction=l.strip()))
values={m[1] for x in refs if x['instruction'].startswith('STD ') for m in re.finditer(r'%(\d+)(?:\.sub_\d+)?(?![\w.])',x['instruction'])};retained={};pending=values
for depth in range(5):
 following=set()
 for v in pending-retained.keys():
  retained[v]=defs.get(v,[])
  following.update(x for d in retained[v] for x in re.findall(r'%(\d+)(?:\.sub_\d+)?(?![\w.])',d['instruction'].split('=',1)[-1]))
 pending=following-retained.keys()
result=dict(slot=252,references=refs,stored_values=sorted(values),virtual_definitions=retained,store_labels={x['block']:blocks.get(x['block']) for x in refs if x['instruction'].startswith('STD ')})
(R/'full-width-root-evidence.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(dict(slot=252,references=len(refs),stores=[x for x in refs if x['instruction'].startswith('STD ')],definitions=len(retained))))
