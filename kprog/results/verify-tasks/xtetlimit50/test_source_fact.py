import importlib.util,sys,json
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit50');sys.path.insert(0,str(W/'kprog/x86/micro-prog'))
spec=importlib.util.spec_from_file_location('index_generator',W/'kprog/x86/micro-prog/generate_micro_sim_proofs.py');m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
G=Path('/workspaces/kprog-raw/xtetlimit49/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX')
a,fs,end,ro=m.parse_proof_object_program('trusted_x86',G)
all_i=a+[i for fn in fs.values() for i in fn]
values=m.indexed_loop_values(all_i)
r={'instructions':len(all_i),'facts':len(values),'store_values':values.get((0x1d30,'X86_RBX'))}
Path('/workspaces/kprog-raw/xtetlimit50/native-evidence.json').write_text(json.dumps(r,indent=2));print(r)




states={}
m.check_definedness(all_i,{},end,m,incoming_states=states,packet_abi=False)
regs=(*dict.fromkeys(r[0] for r in m.REGS.values()),'X86_XMM0')

from dataclasses import replace
from types import SimpleNamespace
i=next(i for i in all_i if i.addr==0x227b);v=next(v for (_,pc),v in states.items() if pc==i.addr)
f=m.incoming_scalar_word
checks=[f(i,[v],regs,280,[8]),not f(i,[],regs,280,[8]),not f(i,[replace(v,cell_tags={})],regs,280,[8]),not f(i,[replace(v,cell_tags={-216:65})],regs,280,[8]),not f(i,[v],regs,280,[]),not f(i,[v,replace(v,cell_tags={})],regs,280,[8]),not f(replace(i,mnemonic='add'),[v],regs,280,[8]),not f(replace(i,operands=('QWORD PTR [rsp+0x40]','rsi')),[v],regs,280,[8]),not f(replace(i,operands=('DWORD PTR [rsp+rcx*1+0x40]','esi')),[v],regs,280,[8])]
a=list(v.aliases);a[regs.index('X86_RSP')]=False;checks.append(not f(i,[replace(v,aliases=tuple(a))],regs,280,[8]))
assert all(checks),checks
print(len(checks),'source-fact boundaries passed')
print('measured stores',[hex(i.addr) for i in all_i if i.addr in [0x227b,0x230a] and f(i,[v for (_,pc),v in states.items() if pc==i.addr],regs,280,[8,9])])
