from pathlib import Path
import sys,json,collections,re
import os
root=Path(os.environ.get('KPROG_SOURCE','/workspaces/repository'));sys.path[:0]=[str(root/'kprog/arm64'),str(root/'kprog')]
import trusted_specializer as t
from verifier_shaping import arm64_dead_join_registers
p=Path('/workspaces/kprog-raw/agenerr169/candidate/arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz')
f,_=t.gen.parse_native_linked_program(t.gen.Bench('trusted_arm64','trace_ret_vfs_writev_tail','raw'),p)
body=next(iter(f.values()));by={i.addr:i for i in body};following={i.addr:j.addr for i,j in zip(body,body[1:])}
def regs(s):return {int(n) for n in re.findall(r'\b[xw](\d+)\b',s)}
def effects(i):
 op=i.mnemonic;args=', '.join(i.operands);used=regs(args);defined=set();edges=[following[i.addr]] if i.addr in following else []
 if op=='ret':return used,defined,[]
 if op=='bl':return set(range(31)),set(),edges
 if op in set('sub mov adrp adr add ldr ldrb ldrh ldrsb ldrsh ldrsw lsr asr lsl orr ands and cinv orn neg eor mvn ubfx sbfx ubfiz subs adds csel cset'.split()):
  defined=regs(i.operands[0]);used=regs(', '.join(i.operands[1:]))
 elif op=='ldp':defined=regs(', '.join(i.operands[:2]));used=regs(', '.join(i.operands[2:]))
 if '[' in args and (']!' in args or '],' in args):
  b=regs(args[args.index('['):].split(',')[0]);used|=b;defined|=b
 if op=='b' or op.startswith('b.') or op in {'cbz','cbnz','tbz','tbnz'}:
  target=t.gen.branch_target(i.operands[-1]);edges=([target] if target in by else [])+([] if op=='b' else edges)
 return used,defined,edges
out={'native_object':str(p/'trusted_arm64.proof.o'),'heads':{},'fields':{}}
exits=[]
for head in [0x44c8,0x4700,0x4938]:
 exits.extend([head+0x20,t.gen.branch_target(by[head+4].operands[-1])])
for pc in [0x44c8,0x4700,0x4938]:out['heads'][hex(pc)]={'conservative_dead_registers':arm64_dead_join_registers(f,isa=t.gen).get(pc)}
for field,r in [(-264,10),(-304,9),(-320,13),(-328,22),(-336,12),(-344,8)]:
 ent={'native_register':f'x{r}','exits':{}}
 for start in exits:
  q=collections.deque([(start,[start])]);seen=set();term=[]
  while q:
   pc,path=q.popleft()
   if pc in seen or pc not in by:continue
   seen.add(pc);i=by[pc];used,defined,edges=effects(i)
   kind='read' if r in used else 'overwrite' if r in defined else 'return' if i.mnemonic=='ret' else None
   if kind:term.append({'kind':kind,'P':hex(pc),'instruction':i.mnemonic+' '+', '.join(i.operands),'path':[hex(x) for x in path]})
   else:
    for n in edges:q.append((n,path+[n]))
  ent['exits'][hex(start)]=term
 out['fields'][str(field)]=ent
 print(field,f'x{r}',{k:','.join(sorted(set(v['kind'] for v in vs))) for k,vs in ent['exits'].items()})
Path('/workspaces/kprog-raw/agenerr172/native-field-paths.json').write_text(json.dumps(out,indent=2)+'\n')
