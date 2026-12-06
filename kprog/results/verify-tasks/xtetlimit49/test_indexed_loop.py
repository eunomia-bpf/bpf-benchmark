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

from dataclasses import replace
assert values[(0x1d30,'X86_RBX')]==(0,4,8,12)
def mutate(pc,**kw):return [replace(i,**kw) if i.addr==pc else i for i in all_i]
def absent(body,entries=()):assert (0x1d30,'X86_RBX') not in m.indexed_loop_values(body,entries)
for pc in [0x16bc,0x16dd,0x16ff,0x1d41,0x1d30,0x1d38,0x1d3b]:absent(all_i,{pc})
absent(mutate(0x1d34,operands=('rbx','0x3')))
absent(mutate(0x16b5,mnemonic='ja'))
absent(mutate(0x16fc,operands=('r13','rdx')))
absent(mutate(0x1d1c,operands=('rcx','r12')))
absent(mutate(0x1d30,effects=replace(next(i.effects for i in all_i if i.addr==0x1d30),writes=(('X86_RBX',2**64-1),))))
print('13 indexed-loop proof boundary conditions passed')
for cap,expected in [(0,(0,)),(1,(0,4)),(3,(0,4,8,12))]:
 body=[replace(i,operands=(i.operands[0],hex(cap))) if i.addr in {0x16b1,0x16b7} else i for i in all_i]
 assert m.indexed_loop_values(body)[(0x1d30,'X86_RBX')]==expected
print('3 clamp/limit arithmetic boundaries passed')
from types import SimpleNamespace
store=next(i for i in all_i if i.addr==0x1d30)
regs=['X86_RSP','X86_RBX'];states=[SimpleNamespace(aliases=(-280,False),constants=(None,None))]
f=m.scalar_word_selection
assert f(store,states,regs,280,list(range(35)),values)==[8,9]
assert f(store,states,regs,280,list(range(35)),{}) is None
assert f(store,[SimpleNamespace(aliases=(None,False),constants=(None,None))],regs,280,list(range(35)),values) is None
print('3 numeric-cell selection boundaries passed')
