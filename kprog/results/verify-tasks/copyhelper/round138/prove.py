import importlib.util,sys,json,time
from pathlib import Path
r=Path('/var/tmp/kprog-worktrees/kprog-copyhelper138');sys.path[:0]=[str(r/'kprog'),str(r/'kprog/x86/micro-prog')]
s=importlib.util.spec_from_file_location('cursorcheck',r/'kprog/x86/micro-prog/generate_micro_sim_proofs.py');isa=importlib.util.module_from_spec(s);sys.modules[s.name]=isa;s.loader.exec_module(isa)
from verifier_shaping import x86_stack_reload_bounds,x86_cursor_reconstruction
insns,functions,end,_=isa.parse_native_linked_program('trusted_x86',Path('/workspaces/kprog-raw/copyhelper125/gen/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp'))
states={};edges=set();isa.check_definedness([*insns,*(i for b in functions.values() for i in b)],{},end,isa,packet_abi=True,incoming_states=states,cfg_edges=edges)

ri={r:n for n,r in enumerate(dict.fromkeys(x[0] for x in isa.REGS.values()))}

from collections import defaultdict
from dataclasses import asdict
parents=defaultdict(set)
for p,q in edges: parents[q].add(p)
by={i.addr:i for i in insns}
def definitions(pc,reg):
 todo=list(parents[pc]);seen=set();result=[]
 while todo:
  p=todo.pop()
  if p in seen:continue
  seen.add(p);i=by.get(p)
  if i is None:result.append({'pc':hex(p),'unknown':True});continue
  e=i.effects
  if e is None or dict(e.writes).get(reg,0):
   result.append({'pc':hex(p),'text':i.raw,'effects':asdict(e) if e else None});continue
  todo.extend(parents[p])
 return sorted(result,key=lambda r:int(r['pc'],16))
result=[]
for pc in [0x4284,0x446f,0x47d5]:
 ss=[(c,s) for (c,p),s in states.items() if p==pc]
 vals=[]
 for ctx,st in ss:
  off=st.aliases[ri['X86_RSP']]
  vals.append({'context':list(ctx),'dst_tag_mask':st.tags[ri['X86_R13']], 'src_tag_mask':st.tags[ri['X86_R14']] if pc==0x4284 else st.cell_tags.get(off+32) if type(off) is int else None,'rsp_alias':str(off),'stack_source_offset':off+32 if type(off) is int and pc!=0x4284 else None})
 n=next(n for n,i in enumerate(insns) if i.addr==pc);i=insns[n];nxt=insns[n+1]
 kill=bool(i.effects and nxt.effects and not nxt.effects.flags_read and i.effects.flags_written & ~nxt.effects.flags_written==0)
 result.append({'pc':hex(pc),'instruction':i.raw,'effects':asdict(i.effects) if i.effects else None,'states':vals,'next':{'pc':hex(nxt.addr),'instruction':nxt.raw,'effects':asdict(nxt.effects) if nxt.effects else None},'flags_killed_on_normal_successor':kill,'all_path_scalar_proven':bool(vals) and all(v['dst_tag_mask']==1 and v['src_tag_mask']==1 for v in vals),'lowering':'retained','reaching_r13_definitions':definitions(pc,'X86_R13'),'reaching_r14_definitions':definitions(pc,'X86_R14') if pc==0x4284 else None})
Path('/workspaces/kprog-raw/copyhelper138/site-proof.json').write_text(json.dumps(result,indent=2)+'\n')
for r in result:print(r['pc'],'contexts',len(r['states']),'tags',r['states'],'flags_killed',r['flags_killed_on_normal_successor'],'r13_defs',len(r['reaching_r13_definitions']))
