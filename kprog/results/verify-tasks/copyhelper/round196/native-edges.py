import importlib.util,sys,json
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-copyhelper196');R=Path('/workspaces/kprog-raw/copyhelper196')
sys.path[:0]=[str(W/'kprog'),str(W/'kprog/x86/micro-prog')]
spec=importlib.util.spec_from_file_location('render_edges',W/'kprog/x86/micro-prog/generate_micro_sim_proofs.py');g=importlib.util.module_from_spec(spec);sys.modules[spec.name]=g;spec.loader.exec_module(g)
insns,*_=g.parse_native_linked_program('trusted_x86',Path('/workspaces/kprog-raw/copyhelper182/gen/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp'))
by={i.addr:i for i in insns};parents={}
for n,i in enumerate(insns):
 out=[]
 if i.mnemonic not in {'ret','jmp'} and n+1<len(insns):out.append(insns[n+1].addr)
 if i.mnemonic.startswith('j') and i.operands and g.has_direct_branch_target(i.operands[0]):out.append(g.branch_target(i.operands[0]))
 for pc in out:parents.setdefault(pc,set()).add(i.addr)
result={}
for target in (0x1375,0x15b8,0x15be,0x15dd):
 data={}
 for reg in ('X86_R13','X86_R10'):
  todo=list(parents.get(target,()));seen=set();defs=[];entries=[]
  while todo:
   pc=todo.pop()
   if pc in seen:continue
   seen.add(pc);i=by.get(pc)
   if i is None or i.effects is None:entries.append(hex(pc));continue
   if dict(i.effects.writes).get(reg,0):defs.append(dict(P=hex(pc),op=i.mnemonic,args=i.operands));continue
   ps=parents.get(pc,())
   if not ps:entries.append(hex(pc))
   todo.extend(ps)
  data[reg]=dict(definitions=sorted(defs,key=lambda v:int(v['P'],16)),unresolved_entries=entries)
 result[hex(target)]=data
(R/'native-edges.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({p:{reg:[v['P'] for v in d['definitions']] for reg,d in facts.items()} for p,facts in result.items()}))
