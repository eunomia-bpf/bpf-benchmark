import sys
from pathlib import Path
from types import SimpleNamespace as NS
root=Path(sys.argv[1]);sys.path.insert(0,str(root/'kprog/x86/micro-prog'))
import generate_micro_sim_proofs as g
regs=(*dict.fromkeys(r[0] for r in g.REGS.values()),'X86_XMM0')
def state(sp=-128,ix=0):
 a=[None]*len(regs);c=[None]*len(regs)
 a[regs.index('X86_RSP')]=sp;c[regs.index('X86_RAX')]=ix
 return NS(aliases=a,constants=c)
def select(operand,states,saved=range(16)):
 return g.scalar_word_selection(NS(operands=operand),states,regs,128,saved)
cases=[
 (['DWORD PTR [rsp+0x40]'],[state()],range(16),[8]),
 (['DWORD PTR [rsp+0x44]'],[state()],range(16),[8]),
 (['DWORD PTR [rsp+0x48]'],[state()],range(16),[9]),
 (['DWORD PTR [rsp+0x4c]'],[state()],range(16),[9]),
 (['DWORD PTR [rsp+rax*4+0x40]'],[state(ix=1)],range(16),[8]),
 (['DWORD PTR [rsp+0x40]'],[state(),state(-120)],range(16),[8,9]),
 (['DWORD PTR [rsp+0x40]'],[state()],range(8),[]),
 (['DWORD PTR [rsp+0x40]'],[state(None)],range(16),None),
 (['DWORD PTR [rsp+0x40]'],[state(False)],range(16),None),
 (['DWORD PTR [rsp+rax*4]'],[state(ix=None)],range(16),None),
 (['DWORD PTR [rsp+0x40]'],[],range(16),None),
 (['rax'],[state()],range(16),None),
]
for operands,states,saved,expected in cases:
 actual=select(operands,states,saved)
 assert actual==expected,(operands,actual,expected)
print(f'{len(cases)} source-address selection cases passed')
