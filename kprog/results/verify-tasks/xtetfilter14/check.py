exec(open('/workspaces/kprog-raw/xtetfilter14/trace.py').read().split('s=t.gen.render_program')[0])
from dataclasses import replace
import verifier_shaping as v
pos=next(n for n,i in enumerate(ins) if i.addr==0x2224)
def bound(seq,incoming=()):return v.x86_loop_length_bound(seq,isa=t.gen,incoming=incoming)(pos,'X86_RDX')
assert bound(ins)==16
assert bound(ins,(0x220c,)) is None
assert bound(ins,(0x2213,)) is None
for addr,operands in [(0x2208,('eax','0x3')),(0x2215,('rdx','[rax*4-0x4]')),(0x2215,('rdx','[rax*8+0x7fffffff]'))]:
 seq=[replace(i,operands=operands) if i.addr==addr else i for i in ins];assert bound(seq) is None,(addr,bound(seq))
fill=v.x86_bounded_fill_calls(ins,isa=t.gen)[0x2224]
assert 'bpf_for' in fill and 'X86_SIM_L_STORE_ADDR_TAGGED' in fill and 'X86_SIM_TAG_STACK' in fill
assert 'X86_SIM_L_HELPER_REGISTER_CLOBBERS' in fill
print('bound=16; 5 alternate-entry/arithmetic mutations declined; stack tags/call effects retained')
