import importlib.util,json,subprocess,sys
from pathlib import Path
root=Path(sys.argv[1])
p=root/'kprog/x86/micro-prog/generate_micro_sim_proofs.py'
sys.path.insert(0,str(p.parent));sys.path.insert(0,str(root/'kprog'))
s=importlib.util.spec_from_file_location('xpair6_isa',p)
isa=importlib.util.module_from_spec(s);sys.modules[s.name]=isa;s.loader.exec_module(isa)
from verifier_shaping import x86_scalar_facts
obj='/workspaces/kprog-raw/xpair3/candidate-gen/x86_kvm_corpus_20261201_143829_608812-post-8wjan3/trusted_x86.proof.o'
asm=subprocess.run(['objdump','-dr','-z','--insn-width=16','-Mintel',obj],capture_output=True,text=True,check=True,stdin=subprocess.DEVNULL).stdout
insns=isa.parse_asm_text(asm);facts=x86_scalar_facts(insns,isa=isa)
regions=[]
for start,end,add,guard,destination in [(0x1649,0x16a4,0x166f,0x167a,0x16a4),(0x2139,0x2194,0x215f,0x216a,0x2194)]:
 regions.append(dict(sum_pc=hex(add),guard_pc=hex(guard),destination_pc=hex(destination),cursor_interval=facts(add,'X86_RAX'),count_interval=facts(add,'X86_RBP'),instructions=[dict(pc=hex(i.addr),op=i.mnemonic,operands=i.operands) for i in insns if start<=i.addr<=end],native_cursor_cap=32000,native_unsigned_sum_cap=32000))
result=dict(native_object=obj,regions=regions,conclusion='Existing reaching-definition analysis returns no count interval. It does not establish non-wrapping addition; modular reconstruction remains required without a stronger proof.')
print(json.dumps(result,indent=2))
