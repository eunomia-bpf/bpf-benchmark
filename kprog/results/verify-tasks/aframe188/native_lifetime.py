import sys,json,re,collections,os
from pathlib import Path
W=Path(os.environ.get('KPROG_SOURCE','/workspaces/repository'));sys.path[:0]=[str(W/'kprog'),str(W/'kprog/arm64')];import trusted_specializer as a
R=Path('/workspaces/kprog-raw/aframe188');req=Path('/workspaces/kprog-raw/aframe185/requests.tsv').read_text().rstrip('\n').split('\t');functions,_=a.gen.parse_native_linked_program(a.gen.Bench('trusted_arm64',req[3],'raw'),Path('/workspaces/kprog-raw/aframe180/gen')/(req[0]+'-'+req[2]));body=next(v for v in functions.values() if any(i.addr==0x133c for i in v));by={i.addr:i for i in body};nxt={i.addr:j.addr for i,j in zip(body,body[1:])}
def regs(ops):return {int(n) for n in re.findall(r'\b[xw](\d+)\b',','.join(ops))}
def effects(i):
 op=i.mnemonic;args=i.operands;use=regs(args);define=set();edges=[nxt[i.addr]] if i.addr in nxt else []
 if op=='ret':edges=[];use=set(range(31))
 elif op=='bl':
  if a.gen.is_helper_symbol(i.reloc_symbol) or a.gen.is_kfunc_symbol(i.reloc_symbol):use=set(range(8));define=set(range(19))|{30}
  else:use=set(range(31))
 elif op in a.gen.GPR_WRITE_OPS:
  count=2 if op=='ldp' else 1;define=regs(args[:count]);use=regs(args[count:])
 if any(']!' in arg or (arg.startswith('[') and not arg.endswith(']')) for arg in args):use|=regs(args)
 if op=='b' or op.startswith('b.') or op in {'cbz','cbnz','tbz','tbnz'}:
  target=a.gen.branch_target(args[-1]);edges=([target] if target in by else [])+([] if op=='b' else edges)
 return use,define,edges
out=[]
for reg in [25]:
 todo=[0x133c];seen=set();reads=[];defs=[]
 while todo:
  pc=todo.pop()
  if pc in seen:continue
  seen.add(pc);i=by[pc];use,define,edges=effects(i)
  if reg in use:reads.append(i)
  if reg in define:defs.append(i);continue
  todo.extend(edges)
 conv=lambda v:[dict(P=hex(i.addr),mnemonic=i.mnemonic,operands=i.operands) for i in sorted(v,key=lambda i:i.addr)]
 out.append(dict(register=reg,entry='0x133c',reachable_before_definition=len(seen),reads=conv(reads),definitions=conv(defs)))
(R/'native-x25-lifetime.json').write_text(json.dumps(out,indent=2)+'\n')
for x in out:print('x25 reads',x['reads'],'definitions',len(x['definitions']))
