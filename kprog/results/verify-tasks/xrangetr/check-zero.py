from pathlib import Path
from types import SimpleNamespace
from collections import deque
import sys
sys.path.insert(0,str((Path(sys.argv[1]) if len(sys.argv)>1 else Path('/workspaces/repository'))/'kprog/x86'))
import trusted_specializer as a
from verifier_shaping import x86_scalar_copy_loops
from verifier_shaping import x86_stack_string_zero_tails as f
isa=a.gen
regs=list(dict.fromkeys(r[0] for r in isa.REGS.values()));ri={r:n for n,r in enumerate(regs)}
def check(prefix,expected,*,source=-16,sp=-32,unknown=False,entry=False):
 ops=prefix+[('lea',('rcx','[rsp+0x10]')),('xor',('edx','edx'))]
 start=len(ops)
 ops += [('cmp',('rdx','0xfff')),('je',(hex(start+8),)),('lea',('rax','[rdx+0x1]')),('movzx',('esi','BYTE PTR [rcx+rdx*1]')),('mov',('BYTE PTR [rdi+rdx*1]','sil')),('mov',('rdx','rax')),('test',('sil','sil')),('jne',(hex(start),)),('ret',())]
 ins=[isa.NativeInsn(n,'',op,args,end_addr=n+1) for n,(op,args) in enumerate(ops)]
 states={}
 for i in ins:
  aliases=[False]*len(regs);tags=[1]*len(regs);constants=[None]*len(regs)
  for reg,at in [('X86_RSP',sp),('X86_RCX',source)]:aliases[ri[reg]]=at;tags[ri[reg]]=1<<4
  if unknown:aliases[ri['X86_RBX']]=None;tags[ri['X86_RBX']]=511
  states[((),i.addr)]=SimpleNamespace(aliases=aliases,tags=tags,constants=constants)
 if entry:states[((1,),0)]=states[((),0)]
 copies=x86_scalar_copy_loops(ins,isa=isa)
 folds=f(ins,copies,states,isa=isa)
 assert bool(folds)==expected,(prefix,expected,copies,folds)
 return 1
checks=0
zero=('mov',('DWORD PTR [rsp+0x10]','0x2e2e2e'))
checks+=check([zero],True)
checks+=check([('mov',('DWORD PTR [rsp+0x10]','0x2e2e2e2e'))],False)
checks+=check([zero,('mov',('DWORD PTR [rsp+0x10]','0x11111111'))],False)
checks+=check([zero,('mov',('BYTE PTR [rbx]','al'))],False,unknown=True)
checks+=check([zero,('mov',('BYTE PTR [rbx]','al'))],True)
checks+=check([zero,('mov',('QWORD PTR [rsp+0x18]','1'))],True)
checks+=check([zero],False,entry=True)
checks+=check([zero],False,source=0)
checks+=check([zero],False,sp=-8)
# A branch that bypasses the store cannot create a must-zero fact.
checks+=check([('test',('eax','eax')),('je',('0x3',)),zero],False)
# A zero byte written on the taken branch of a source copy is retained.
checks+=check([('mov',('BYTE PTR [rsp+0x10]','al')),('test',('al','al')),('je',('0x4',)),('mov',('BYTE PTR [rsp+0x13]','0'))],True)
# An alternate entry to the TEST must not infer the preceding store.
checks+=check([('test',('eax','eax')),('je',('0x3',)),('mov',('BYTE PTR [rsp+0x10]','al')),('test',('al','al')),('je',('0x6',)),('mov',('BYTE PTR [rsp+0x13]','0'))],False)
print('zero-tail source, alias, joins, frame lifetime and alternate-entry checks',checks)
