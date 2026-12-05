import sys,re,gzip,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[4]));import verifier_shaping as v
records=json.load(gzip.open('/workspaces/repository/kprog/results/verify-tasks/copyhelper/round59/slot-trace.json.gz','rt'));out=[]
for req in ['fg2gAp','vGBOlO']:
 r=next(r for r in records if req in r['request']);blocks=v.machine_blocks(Path(r['source']).read_text().split('body:             |',1)[1]);parents={b:[] for b in blocks}
 for b,x in blocks.items():
  for q in x['successors']:parents[q].append(b)
 end=next(i for i,x in enumerate(blocks[21525]['lines']) if 'STD killed $r8, %stack.341' in x)
 todo=[(21525,end,(('r',8),('s',345),('s',347)))];seen=set();fail=[];leaves=[]
 while todo:
  b,end,operands=todo.pop();key=(b,end,operands)
  if key in seen:continue
  seen.add(key)
  if operands[0] in operands[1:]:leaves.append(dict(block=b,index=end,operands=operands));continue
  for i in range(end-1,-1,-1):
   line=blocks[b]['lines'][i];new=[];changed=False
   for op in operands:
    kind,n=op[:2];replacement=op
    if kind=='r' and n in v.register_effects(line)[1]:
     m=re.search(r'^\s*\$r'+str(n)+r' = (?:LDD %stack\.(\d+), 0|COPY (?:killed )?\$r(\d+))(?:,|$)',line)
     replacement=(('s',int(m[1])) if m[1] else ('r',int(m[2]))) if m else ('value',b,i,n)
    if kind=='s' and re.search(r'^\s*ST\w* .*%stack\.'+str(n)+r',',line):
     m=re.search(r'^\s*STD (?:killed )?\$r(\d+), %stack\.'+str(n)+r', 0(?:,|$)',line)
     replacement=('r',int(m[1])) if m else ('value',b,i,n)
    changed|=replacement!=op;new.append(replacement)
   if changed:todo.append((b,i,tuple(new)));break
  else:
   if not parents[b]:fail.append(dict(block=b,operands=operands))
   todo.extend((p,len(blocks[p]['lines']),operands) for p in parents[b])
 result=dict(request=r['request'],states=len(seen),proved=not fail,leaves=leaves,unresolved=fail)
 out.append(result);print(req,'membership',result['proved'],'states',len(seen),'equal frontiers',[(x['block'],x['index']) for x in leaves],'entry failures',len(fail))
Path('/workspaces/kprog-raw/copyhelper60/membership.json').write_text(json.dumps(out,indent=2))
