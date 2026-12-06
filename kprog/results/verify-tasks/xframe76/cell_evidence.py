import gzip,json,re,sys
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xframe75/kprog')
import verifier_shaping as v
p=next(Path('/workspaces/kprog-raw/xframe73/mir').glob('*/*.packed.mir.gz'))
s=gzip.open(p,'rt').read();d=next(d for d in s.split('\n---\n') if 'body:             |' in d);blocks=v.machine_blocks(d.split('body:             |',1)[1]);del s,d
out={}
for slot in [334,321,318,316]:
 rows=[]
 for n,b in blocks.items():
  for i,l in enumerate(b['lines']):
   if re.search(r'%stack\.'+str(slot)+r'(?!\d)',l):
    row=dict(block=n,index=i,instruction=l.strip())
    if l.lstrip().startswith('STD'):row['context']=[x.strip() for x in b['lines'][max(0,i-4):i]]
    rows.append(row)
 out[slot]=rows
 print(json.dumps(dict(slot=slot,references=len(rows),stores=sum(x['instruction'].startswith('ST') for x in rows),full_reads=sum('= LDD' in x['instruction'] for x in rows),store_examples=[x for x in rows if x['instruction'].startswith('STD')][:2])))
Path('/workspaces/kprog-raw/xframe76/next-cell-instructions.json').write_text(json.dumps(out,indent=2)+'\n')
