import sys,subprocess,json
from pathlib import Path
from dataclasses import replace
sys.path[:0]=['kprog','kprog/x86/micro-prog']
import generate_micro_sim_proofs as g
from verifier_shaping import x86_scalar_condition_values
proof=next(Path('/workspaces/kprog-raw/xtetlimit28/gen').glob('*/trusted_x86.proof.o'))
ins=g.parse_asm_text(subprocess.check_output(['objdump','-drw','-Mintel',str(proof)],text=True))
selected=x86_scalar_condition_values(ins,isa=g)
assert 0x23d3 not in selected
assert {0x22ab,0x22f3,0x2337,0x22b4,0x22fc,0x233f} <= selected
for mode in ['branch','memory','wide','incoming','gap','symbol']:
 a=g.NativeInsn(1,'cmp eax,edx','cmp',('eax','edx'),end_addr=2)
 b=g.NativeInsn(2,'sete al','sete',('al',),end_addr=3)
 c=g.NativeInsn(3,'and al,cl','and',('al','cl'),end_addr=4)
 incoming=()
 if mode=='branch': b=replace(b,mnemonic='je',operands=('4',))
 if mode=='memory': c=replace(c,operands=('al','BYTE PTR [rcx]'))
 if mode=='wide': a=replace(a,operands=('rax','rdx'))
 if mode=='incoming': incoming=(2,)
 if mode=='gap': b=replace(b,addr=5)
 if mode=='symbol': a=replace(a,operands=('eax','unknown_symbol'))
 assert not x86_scalar_condition_values([a,b,c],isa=g,incoming=incoming),mode
rec={'selected_count':len(selected),'selected_measured_pcs':[hex(a) for a in sorted(selected) if 0x2280<=a<=0x2350],'address_bound_23d3_preserved':True,'exclusion_cases_passed':6}
Path('/workspaces/kprog-raw/xtetlimit30/selection-test.json').write_text(json.dumps(rec,indent=2))
print(json.dumps(rec))
