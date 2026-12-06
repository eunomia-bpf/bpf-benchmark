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






from dataclasses import replace
states={}
native_returns=set()
m.check_definedness(all_i,{},end,m,incoming_states=states,return_sites=native_returns,packet_abi=False)
values=m.indexed_loop_values(all_i,{a[0].addr,*(fn[0].addr for fn in fs.values() if fn)}|native_returns)
regs=(*dict.fromkeys(r[0] for r in m.REGS.values()),'X86_XMM0')
i=next(i for i in all_i if i.addr==0x1d30); ss=[v for (_,pc),v in states.items() if pc==i.addr]
f=m.incoming_scalar_word
checks={}
checks['all incoming paths scalar']=all(v.cell_tags.get(-216)==v.cell_tags.get(-208)==1 for v in ss)
checks['all four indices eligible']=f(i,ss,regs,280,[8,9],values)
checks['unproven index excluded']=not f(i,ss,regs,280,[8,9])
checks['missing word excluded']=not f(i,ss,regs,280,[8],values)
checks['tagged word excluded']=not f(i,[replace(ss[0],cell_tags={-216:1,-208:65})],regs,280,[8,9],values)
checks['missing path fact excluded']=not f(i,ss+[replace(ss[0],cell_tags={})],regs,280,[8,9],values)
checks['out of bounds index excluded']=not f(i,ss,regs,280,[8,9],{(i.addr,'X86_RBX'):(0,4,8,12,16)})
checks['cross word excluded']=not f(i,ss,regs,280,[8,9],{(i.addr,'X86_RBX'):(6,)})
assert all(checks.values()), checks
report=dict(checks=checks,incoming_contexts=len(ss),P=hex(i.addr),indices=values[(i.addr,'X86_RBX')],cell_tags=[v.cell_tags for v in ss])
Path('/workspaces/kprog-raw/xtetlimit53/source-proof.json').write_text(json.dumps(report,indent=2))
print(len(checks),'source-proof checks passed', len(ss),'contexts')

transfer_checks={}
for label,store_src,expected in [('scalar','edx',1),('tagged','rdi',None)]:
 code=[('sub',('rsp','0x20')),('mov',('QWORD PTR [rsp]','0x0')),('mov',('eax','DWORD PTR [rdi]')),('mov',('edx','0x1')),('mov',(('DWORD' if label=='scalar' else 'QWORD')+' PTR [rsp+rax*1]',store_src)),('mov',('eax','0x0'))]
 code=[m.NativeInsn(n,op+' '+','.join(args),op,args) for n,(op,args) in enumerate(code)]
 st={};m.check_definedness(code,{},6,m,incoming_states=st,packet_abi=False)
 transfer_checks[label]=st[(),5].cell_tags.get(-32)==expected
assert all(transfer_checks.values()),transfer_checks
report['transfer_checks']=transfer_checks
Path('/workspaces/kprog-raw/xtetlimit53/source-proof.json').write_text(json.dumps(report,indent=2))
print('transfer checks',transfer_checks)
