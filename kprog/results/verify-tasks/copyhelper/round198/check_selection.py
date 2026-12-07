import importlib.util,sys,json,bisect,re
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-copyhelper198');R=Path('/workspaces/kprog-raw/copyhelper198')
sys.path[:0]=[str(W/'kprog'),str(W/'kprog/x86/micro-prog')]
spec=importlib.util.spec_from_file_location('render_isa',W/'kprog/x86/micro-prog/generate_micro_sim_proofs.py');g=importlib.util.module_from_spec(spec);sys.modules[spec.name]=g;spec.loader.exec_module(g)
D=Path('/workspaces/kprog-raw/copyhelper182/gen/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp')
insns,functions,end,rodata=g.parse_native_linked_program('trusted_x86',D)
a=json.loads((D/'artifacts.json').read_text())


selected=g.x86_scalar_sign_word_stores
def select(*args,**kw):
 result=selected(*args,**kw)
 (R/"selected-stores.json").write_text(json.dumps({hex(k):v for k,v in result.items()},indent=2)+"\n")
 
 import dataclasses, copy
 if result:
  chosen=next(iter(result)); original_insn=next(i for i in args[0] if i.addr==chosen)
  partial=[dataclasses.replace(i, operands=('DWORD PTR [rsp+0x30]',i.operands[1])) if i.addr==chosen else i for i in args[0]]
  assert chosen not in selected(partial,*args[1:],**kw)
  altered=copy.deepcopy(args[1]); regs={r:n for n,r in enumerate(dict.fromkeys(x[0] for x in g.REGS.values()))}; source=g.reg_info(original_insn.operands[1])[0]
  for (_,pc),st in altered.items():
   if pc==chosen:
    tags=list(st.tags);tags[regs[source]]=83;st.tags=tuple(tags)
  assert chosen not in selected(args[0],altered,*args[2:],**kw)
 return result
g.x86_scalar_sign_word_stores=select
original=g.x86_scalar_progress_adds
def record(insns,states,edges,disjoint,memory,progress,**kw):
 ri={r:n for n,r in enumerate(dict.fromkeys(x[0] for x in g.REGS.values()))}
 out=[]
 for i in insns:
  if i.mnemonic=='mov' and i.operands[0]=='QWORD PTR [rsp+0x30]':
   ss=[s for (_,pc),s in states.items() if pc==i.addr]
   src=g.reg_info(i.operands[1]);out.append(dict(P=hex(i.addr),source=i.operands[1],contexts=len(ss),sp=list(set(str(s.aliases[ri['X86_RSP']]) for s in ss)),sp_tags=list(set(s.tags[ri['X86_RSP']] for s in ss)),location=str(memory['location'](i,i.operands[0])),tag=list(set(s.tags[ri[src[0]]] for s in ss)) if src else [],constant=list(set(str(s.constants[ri[src[0]]]) for s in ss)) if src else []))
 (R/'store-contexts.json').write_text(json.dumps(out,indent=2)+'\n')
 return original(insns,states,edges,disjoint,memory,progress,**kw)
g.x86_scalar_progress_adds=record
text=g.render_program('trusted_x86',insns,functions,kind='raw',exit_addr=end,rodata16=rodata,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in a['maps']],kernel_functions={})
print(json.dumps(json.loads((R/'store-contexts.json').read_text())))
