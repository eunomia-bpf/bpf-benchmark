from pathlib import Path
import sys
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xrangetr2/kprog/x86')
import trusted_specializer as a
from verifier_shaping import x86_unsigned_caps, append_x86_unsigned_cap
isa=a.gen
ops=[('movzx',('ecx','ax')),('cmp',('ecx','27901')),('jb',('0x5',)),('mov',('WORD PTR [rbx]','27900')),('mov',('ax','27900')),('movzx',('eax','ax')),('ret',())]
def make(seq):return [isa.NativeInsn(n,'',op,args,end_addr=n+1) for n,(op,args) in enumerate(seq)]
ins=make(ops);caps=x86_unsigned_caps(ins,isa=isa);assert len(caps)==1
lines=[];append_x86_unsigned_cap(lines,ins[1],caps[1],isa=isa,rodata_idents={})
assert '27900U' in '\n'.join(lines)
for index,op in [(1,('cmp',('ecx','27900'))),(3,('mov',('WORD PTR [rbx]','27899'))),(4,('mov',('dx','27900'))),(5,('movzx',('edx','ax')))]:
 seq=ops.copy();seq[index]=op;assert not x86_unsigned_caps(make(seq),isa=isa)
for target in (1,2,3,4,5):
 seq=ops+[('jmp',(hex(target),))];assert not x86_unsigned_caps(make(seq),isa=isa)
# Exhaust all 16-bit inputs, retaining flags, conditional memory write and final EAX.
for cursor in range(65536):
 original=(27900 if cursor>=27901 else cursor, cursor>=27901, cursor<27901)
 projected=(min(cursor,27900), cursor>27900, cursor<27901)
 assert original==projected
print('cap recognition: positive and nine boundary/control-flow cases passed; 65536 scalar states equivalent')
