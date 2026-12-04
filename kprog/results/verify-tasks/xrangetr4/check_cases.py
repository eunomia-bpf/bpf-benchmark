import sys
from pathlib import Path
from dataclasses import replace
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xrangetr4/kprog/x86')
import trusted_specializer as a
from x86_abi import TAG_ABI,TAG_STACK
from verifier_shaping import x86_scalar_copy_loops,x86_stack_string_zero_tails
regs=list(dict.fromkeys(r[0] for r in a.gen.REGS.values()));ri={r:n for n,r in enumerate(regs)}
def run(body):
 ops=[('sub',('rsp','0x40')),('mov',('QWORD PTR [rsp+0x8]','rdi'))]+body+[('mov',('rax','QWORD PTR [rsp+0x8]')),('nop',()),('add',('rsp','0x40')),('ret',())]
 ins=[a.gen.NativeInsn(n,' '.join((op,*args)),op,('0x0',) if op=='call' else args,reloc_symbol=args[0] if op=='call' else None,end_addr=n+1) for n,(op,args) in enumerate(ops)]
 states={};a.gen.check_definedness(ins,{},999,a.gen,incoming_states=states,packet_abi=False)
 return states[((),len(ins)-3)].cell_tags
assert run([])[-56]==TAG_ABI
assert run([('mov',('QWORD PTR [rsp+0x18]','rsp'))])[-56]==TAG_ABI
assert run([('mov',('QWORD PTR [rdi]','rsp'))])[-56]==TAG_ABI
assert run([('mov',('BYTE PTR [rsp+0xb]','0x0'))])=={}
assert run([('mov',('BYTE PTR [rsp+rcx*1]','0x0'))])=={}
assert run([('add',('QWORD PTR [rsp+0x8]','0x1'))])=={}
assert run([('lea',('rdi','[rsp+0x18]')),('mov',('esi','0x8')),('call',('bpf_probe_read_kernel',))])[-56]==TAG_ABI
assert run([('lea',('rdi','[rsp+0x8]')),('mov',('esi','0x8')),('call',('bpf_probe_read_kernel',))])=={}
assert run([('lea',('rsi','[rsp+0x8]')),('lea',('rdx','[rsp+0x8]')),('call',('bpf_map_update_elem',))])[-56]==TAG_ABI
print('spill cases: exact, disjoint, external, overlap and unknown writes passed')
R=Path('/workspaces/kprog-raw/xrangetr3/baseline')
for post,pc,store,disp in [('post-1JRXvY',0x1718,0x140e,'0xa0'),('post-nQ2pqw',0x1244,0xf34,'0xd0')]:
 ins,_,ex,_=a.gen.parse_native_linked_program('trusted_x86',R/('x86_kvm_corpus_20261201_143829_608812-'+post))
 def folds(ins):
  states={};a.gen.check_definedness(ins,{},ex,a.gen,incoming_states=states,packet_abi=False)
  return x86_stack_string_zero_tails(ins,x86_scalar_copy_loops(ins,isa=a.gen),states,isa=a.gen)
 assert folds(ins)[pc][2]==63
 changed=[replace(i,operands=('QWORD PTR [rsp+'+disp+']','rax')) if i.addr==store else i for i in ins]
 assert pc not in folds(changed)
 print(post,'zero interval established; overlapping source overwrite discards fact')
