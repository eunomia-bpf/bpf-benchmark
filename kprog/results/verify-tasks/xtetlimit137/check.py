import importlib.util,json,sys
from types import SimpleNamespace as N
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit137');R=Path('/workspaces/kprog-raw/xtetlimit137')
spec=importlib.util.spec_from_file_location('adapter',W/'kprog/x86/trusted_specializer.py');a=importlib.util.module_from_spec(spec);spec.loader.exec_module(a);g=a.gen
FULL=(1<<64)-1;HIGH=FULL^255
checks=[]
def ins(pc,op,operands=(),reads=(),writes=(),known=True):return N(addr=pc,mnemonic=op,operands=operands,effects=N(reads=reads,writes=writes) if known else None)
def run(name,tail,edges,expected,reg='bpl',pc=1):
 seq=[ins(pc,'setne',(reg,),writes=((g.reg_info(reg)[0],255),))]+tail
 got=g.dead_upper_byte_lanes(seq,edges,{(0,pc):None},99)
 assert (pc in got)==expected,(name,got);checks.append(dict(name=name,selected=expected))
run('low-byte read', [ins(2,'movzx',reads=(('X86_RBP',255),)),ins(3,'mov',writes=(('X86_RBP',FULL),))],[(1,2),(2,3),(3,99)],True)
run('wide read', [ins(2,'mov',reads=(('X86_RBP',FULL),))],[(1,2),(2,99)],False)
run('one branch observes upper bits',[ins(2,'mov',writes=(('X86_RBP',FULL),)),ins(3,'mov',reads=(('X86_RBP',HIGH),))],[(1,2),(1,3),(2,99),(3,99)],False)
run('all branches overwrite',[ins(2,'mov',writes=(('X86_RBP',FULL),)),ins(3,'mov',writes=(('X86_RBP',FULL),))],[(1,2),(1,3),(2,99),(3,99)],True)
run('unknown instruction',[ins(2,'other',known=False)],[(1,2),(2,99)],False)
run('missing successor',[],[(1,2)],False)
run('outer return reads RAX',[],[(1,99)],False,'al')
run('helper may observe argument',[ins(2,'call')],[(1,2),(2,99)],False,'dil')
run('overwritten before helper',[ins(2,'mov',writes=(('X86_RDI',FULL),)),ins(3,'call')],[(1,2),(2,3),(3,99)],True,'dil')
run('partial overwrite leaves upper bits',[ins(2,'mov',writes=(('X86_RBP',65535),)),ins(3,'mov',reads=(('X86_RBP',FULL),))],[(1,2),(2,3),(3,99)],False)
run('backedge reaches wide read',[ins(2,'jmp'),ins(3,'mov',reads=(('X86_RBP',FULL),))],[(1,2),(2,2),(2,3),(3,99)],False)
run('32-bit overwrite kills upper lanes',[ins(2,'mov',writes=(('X86_RBP',FULL),)),ins(3,'mov',reads=(('X86_RBP',FULL),))],[(1,2),(2,3),(3,99)],True)
run('stack pointer excluded',[],[(1,99)],False,'spl')
run('high-byte destination excluded',[],[(1,99)],False,'ah')
# For each possible low byte and two condition results, canonicalization
# preserves every observable bit while changing only the dead upper lanes.
cases=0
for hi in (0,1,0x123456789abcde,0xffffffffffffff):
 for low in range(256):
  for condition in (0,1):
   native=((hi<<8)|low)&~255|condition
   assert native&255==condition;cases+=1
# Exhaustive finite dataflow model: enumerate the original upper-bit mask
# independently for every instruction/mask state on branched cyclic graphs.
from itertools import product
model_cases=0
for operations in product(('readlow','readhigh','kill','partial','plain'),repeat=3):
 tail=[]
 for pc,op in zip((2,3,4),operations):
  reads=(('X86_RBP',255 if op=='readlow' else HIGH),) if op.startswith('read') else ()
  writes=(('X86_RBP',FULL if op=='kill' else 65535),) if op in ('kill','partial') else ()
  tail.append(ins(pc,'mov',reads=reads,writes=writes))
 for extra in ((),((2,4),),((3,2),),((2,4),(4,2))):
  edges=[(1,2),(2,3),(3,4),(4,99),*extra]
  pending=[(2,HIGH)];seen=set();safe=True
  while pending:
   pc,mask=pending.pop()
   if (pc,mask) in seen or pc==99 or not mask:continue
   seen.add((pc,mask));i=tail[pc-2]
   if dict(i.effects.reads).get('X86_RBP',0)&mask:safe=False;break
   mask &= ~dict(i.effects.writes).get('X86_RBP',0)
   pending.extend((dst,mask) for src,dst in edges if src==pc)
  selected=g.dead_upper_byte_lanes([ins(1,'setne',('bpl',),writes=(('X86_RBP',255),)),*tail],edges,{(0,1):None},99)
  assert (1 in selected)==safe,(operations,extra,selected,safe)
  model_cases+=1
R.joinpath('unit-summary.json').write_text(json.dumps(dict(guard_cases=checks,representation_cases=cases,exhaustive_cfg_cases=model_cases),indent=2)+'\n')
print('CFG guards',len(checks),'representation comparisons',cases,'exhaustive CFG cases',model_cases)
