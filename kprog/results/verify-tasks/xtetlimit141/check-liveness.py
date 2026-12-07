import importlib.util,sys,random,json
from types import SimpleNamespace as N
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit141');R=Path('/workspaces/kprog-raw/xtetlimit141')
spec=importlib.util.spec_from_file_location('adapter',W/'kprog/x86/trusted_specializer.py');a=importlib.util.module_from_spec(spec);spec.loader.exec_module(a);g=a.gen
F=(1<<64)-1;regs=('X86_RAX','X86_RBP');rng=random.Random(141);checks=0
for case in range(2000):
 seq=[];edges={(0,1),(0,2)}
 for pc in range(5):
  reads={};writes={}
  for r in regs:
   reads[r]=rng.choice((0,255,65535,F));writes[r]=rng.choice((0,255,65535,F))
  seq.append(N(addr=pc,mnemonic=rng.choice(('mov','mov','call')),effects=N(reads=tuple(reads.items()),writes=tuple(writes.items())) if rng.randrange(9) else None))
  for dst in rng.sample(range(6),rng.randrange(1,3)):edges.add((pc,dst))
 got=g.dead_join_registers(seq,edges,regs,5)
 for pc in {b for _,b in edges if b<5}:
  if sum(b==pc for _,b in edges)<2:continue
  for reg in regs:
   todo=[(pc,F)];seen=set();safe=True
   while todo:
    q,mask=todo.pop()
    if not mask or (q,mask) in seen:continue
    seen.add((q,mask))
    if q==5:
     if reg=='X86_RAX':safe=False;break
     continue
    i=seq[q]
    if i.effects is None or i.mnemonic=='call' or dict(i.effects.reads).get(reg,0)&mask:safe=False;break
    mask &= ~dict(i.effects.writes).get(reg,0)
    todo.extend((b,mask) for a,b in edges if a==q)
   assert (reg in got.get(pc,()))==safe,(case,pc,reg,got,safe)
   checks+=1
(R/'liveness-check.json').write_text(json.dumps(dict(random_cfgs=2000,register_cases=checks,seed=141))+'\n')
print('liveness checks',checks)
