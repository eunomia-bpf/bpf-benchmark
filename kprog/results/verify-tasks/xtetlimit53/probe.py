import importlib.util,sys,json
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit53');sys.path.insert(0,str(W/'kprog/x86/micro-prog'))
spec=importlib.util.spec_from_file_location('index_generator',W/'kprog/x86/micro-prog/generate_micro_sim_proofs.py');m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
G=Path('/workspaces/kprog-raw/xtetlimit49/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX')
a,fs,end,ro=m.parse_proof_object_program('trusted_x86',G)
all_i=a+[i for fn in fs.values() for i in fn]
values=m.indexed_loop_values(all_i)
r={'instructions':len(all_i),'facts':len(values),'store_values':values.get((0x1d30,'X86_RBX'))}
Path('/workspaces/kprog-raw/xtetlimit53/native-evidence.json').write_text(json.dumps(r,indent=2));print(r)





states={}; edges=set()
m.check_definedness(all_i,{},end,m,incoming_states=states,cfg_edges=edges,packet_abi=False)
regs=(*dict.fromkeys(r[0] for r in m.REGS.values()),'X86_XMM0')
result=[]
for i in all_i:
 if any(m.is_mem(op) for op in i.operands):
  for (ctx,pc),v in states.items():
   if pc!=i.addr: continue
   if i.mnemonic=='mov' and m.is_mem(i.operands[0]):
    base,ix,scale,disp=m.parse_mem_terms(i.operands[0]); disp=disp-(1<<64) if disp>=(1<<63) else disp
    origin=v.aliases[regs.index(base)] if base in regs else None
    if (type(origin) is int and -240<=origin+disp<=-184) or pc==0x1d30:
     result.append(dict(P=hex(pc),op=i.mnemonic,operands=i.operands,width=m.operand_width(i.operands[0]),origin=str(origin),index=ix,values=values.get((pc,ix)),constant=v.constants[regs.index(ix)] if ix in regs else None,tags={str(k):t for k,t in v.cell_tags.items() if -240<=k<=-184},source_tag=v.tags[regs.index(m.reg_info(i.operands[1])[0])] if m.reg_info(i.operands[1]) else 1))
Path('/workspaces/kprog-raw/xtetlimit53/reaching-stores-after.json').write_text(json.dumps(result,indent=2))
print('states',len(states),'stores',len(result))
for r in result: print(r)
