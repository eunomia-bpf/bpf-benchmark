import sys
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xctxtr5/kprog/x86/micro-prog')
import generate_micro_sim_proofs as g
from x86_abi import EntryPointer
regs=(*dict.fromkeys(r[0] for r in g.REGS.values()),'X86_XMM0')
def check(name,ops,expected):
 ins=[]
 for n,(op,args) in enumerate(ops):ins.append(g.NativeInsn(n+1,op+' '+','.join(args),op,tuple(args)))
 ins += [g.NativeInsn(len(ins)+1,'mov eax,0','mov',('eax','0')),g.NativeInsn(len(ins)+2,'ret','ret',())]
 states={};g.check_definedness(ins,{},999,g,packet_abi=False,incoming_states=states)
 val=states[((),len(ops)+1)].aliases[regs.index('X86_RBX')]
 assert (val==EntryPointer(80))==expected,(name,val)
 print(name,'passed')
base=[('add',('rdi','0x50')),('mov',('QWORD PTR [rsp-0x10]','rdi'))]
check('spill and disjoint byte',base+[('mov',('BYTE PTR [rsp-0x8]','0')),('mov',('rbx','QWORD PTR [rsp-0x10]'))],True)
check('partial stack overwrite',base+[('mov',('BYTE PTR [rsp-0xf]','0')),('mov',('rbx','QWORD PTR [rsp-0x10]'))],False)
check('partial register overwrite',base+[('mov',('rbx','QWORD PTR [rsp-0x10]')),('mov',('ebx','edi'))],False)
