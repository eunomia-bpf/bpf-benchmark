import importlib.util,sys,json
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit49');sys.path.insert(0,str(W/'kprog/x86/micro-prog'))
spec=importlib.util.spec_from_file_location('index_generator',W/'kprog/x86/micro-prog/generate_micro_sim_proofs.py');m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
G=Path('/workspaces/kprog-raw/xtetlimit48/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX')
a,fs,end,ro=m.parse_proof_object_program('trusted_x86',G)
all_i=a+[i for fn in fs.values() for i in fn]
values=m.indexed_loop_values(all_i)
r={'instructions':len(all_i),'facts':len(values),'store_values':values.get((0x1d30,'X86_RBX'))}
Path('/workspaces/kprog-raw/xtetlimit49/native-evidence.json').write_text(json.dumps(r,indent=2));print(r)


from types import SimpleNamespace
load=next(i for i in all_i if i.addr==0x2248)
store=next(i for i in all_i if i.addr==0x1d30)
regs=['X86_R14','X86_RCX','X86_RSP','X86_RBX']
def state(alias=False,tags=(65,1,17,1),constants=(None,None,None,None)):
 return SimpleNamespace(aliases=(alias,False,-280,False),tags=tags,constants=constants)
f=m.scalar_word_selection;words=list(range(35));n=0
assert f(load,[state()],regs,280,words,{})==[];n+=1
assert f(load,[state(tags=(1,1,17,1))],regs,280,words,{})==[];n+=1
assert f(load,[state(tags=(81,1,17,1))],regs,280,words,{}) is None;n+=1
assert f(load,[state(alias=None)],regs,280,words,{}) is None;n+=1
assert f(load,[state(tags=())],regs,280,words,{}) is None;n+=1
assert f(load,[],regs,280,words,{}) is None;n+=1
assert f(load,[state(),state(alias=-280,constants=(None,1,None,None))],regs,280,words,{})==[4];n+=1
assert f(load,[state(),state(tags=(81,1,17,1))],regs,280,words,{}) is None;n+=1
assert f(store,[state()],regs,280,words,{(0x1d30,'X86_RBX'):(0,4,8,12)})==[8,9];n+=1
assert f(load,[state(tags=(65,17,17,1))],regs,280,words,{}) is None;n+=1
print(n,'external-base and mixed-context boundaries passed')
