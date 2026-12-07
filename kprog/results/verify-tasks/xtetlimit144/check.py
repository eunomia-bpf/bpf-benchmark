import importlib.util,sys,json,collections,random
from pathlib import Path
from types import SimpleNamespace as N
W=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit144');R=Path('/workspaces/kprog-raw/xtetlimit144')
spec=importlib.util.spec_from_file_location('adapter',W/'kprog/x86/trusted_specializer.py');a=importlib.util.module_from_spec(spec);spec.loader.exec_module(a);g=a.gen
F=(1<<64)-1;reg='X86_RBP';rng=random.Random(144);checks=0
for case in range(2000):
 ins={};succ={}
 for pc in range(6):
  effects=N(reads=((reg,rng.choice((0,255,65535,F))),),writes=((reg,rng.choice((0,255,65535,F))),)) if rng.randrange(9) else None
  ins[pc]=N(addr=pc,mnemonic=rng.choice(('mov','mov','call')),effects=effects)
  succ[pc]=set(rng.sample(range(8),rng.randrange(3)))
 start=rng.randrange(6);todo=[(start,F^255)];seen=set();safe=True
 while todo:
  pc,mask=todo.pop()
  if not mask or (pc,mask) in seen:continue
  seen.add((pc,mask))
  if pc==7:continue
  i=ins.get(pc)
  if i is None or i.effects is None or dict(i.effects.reads).get(reg,0)&mask:safe=False;break
  mask&=~dict(i.effects.writes).get(reg,0)
  if mask and not succ[pc]:safe=False;break
  todo.extend((p,mask) for p in succ[pc])
 assert g.upper_byte_bits_dead(ins,succ,(start,),reg,7)==safe,(case,start)
 checks+=1
# A read at the join, unknown edge, caller argument and outer RAX result block it.
for mnemonic,reads,writes,reg,children,expected in [('mov',65535,0,'X86_RBP',{1},False),('mov',255,0,'X86_RBP',{1},True),('mov',0,0,'X86_RBP',{2},False),('call',0,0,'X86_RDI',{1},False),('mov',0,0,'X86_RAX',{1},False),('mov',0,F,'X86_RAX',{1},True)]:
 ins={0:N(mnemonic=mnemonic,effects=N(reads=((reg,reads),),writes=((reg,writes),)))}
 assert g.upper_byte_bits_dead(ins,{0:children},(0,),reg,1)==expected
 checks+=1
d=json.loads(Path('/workspaces/kprog-raw/xtetlimit141/native-analysis.json').read_text())
ins={i['P']:N(addr=i['P'],mnemonic=i['op'],effects=N(**i['effects']) if i['effects'] else None) for i in d['insns']};succ=collections.defaultdict(set)
for p,q in d['edges']:succ[p].add(q)
proof=[]
for pc in [0x1cf5,0x1d1f,0x1d41,0x20b8]:
 assert g.upper_byte_bits_dead(ins,succ,(pc,),'X86_RBP',d['exit_addr'])
 proof.append(dict(P=hex(pc),register='X86_RBP',dead_mask='0xffffffffffffff00',proved=True))
(R/'unit-summary.json').write_text(json.dumps(dict(random_cfgs=2000,boundary_checks=6,total=checks,native_join_proofs=proof),indent=2)+'\n')
print('Source-effects proof checks:',checks,'; native RBP heads:',len(proof))
