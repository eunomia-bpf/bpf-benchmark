import sys,json
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'kprog/x86/micro-prog'))
import generate_micro_sim_proofs as g
from x86_abi import EntryPointer
def check(asm):
 ins=[]
 for s in asm.splitlines():
  pc,raw=s.split(': ',1);op,_,args=raw.partition(' ')
  ins.append(g.NativeInsn(int(pc,16),raw,op,tuple(a.strip() for a in args.split(',')) if args else ()))
 states={}
 g.check_definedness(ins,{},None,g,packet_abi=False,incoming_states=states)
 regs=list(dict.fromkeys(r[0] for r in g.REGS.values()))+['X86_XMM0']
 return {pc:{r:s.aliases[n] for n,r in enumerate(regs)} for (_,pc),s in states.items()}
prefix='0: sub rsp, 0x20\n1: mov QWORD PTR [rsp+0x10], rdi\n'
cases={
 'spill':(prefix+'2: mov r12, QWORD PTR [rsp+0x10]\n3: lea rbx, [r12+0x50]\n4: mov ecx, DWORD PTR [rbx]\n5: ret',4,'X86_RBX',EntryPointer(80)),
 'overlap':(prefix+'2: mov BYTE PTR [rsp+0x13], 0\n3: mov r12, QWORD PTR [rsp+0x10]\n4: ret',4,'X86_R12',False),
 'partial':('0: mov esi, edi\n1: mov r12, rsi\n2: ret',2,'X86_R12',False),
 'join':('0: mov r12, rdi\n1: test edi, edi\n2: je 5\n3: add r12, 8\n4: jmp 5\n5: ret',5,'X86_R12',None),
}
cases['unknown-store']=(prefix+chr(10).join(['2: mov rsi, rsp','3: add rsi, rax','4: mov QWORD PTR [rsi], 0','5: mov r12, QWORD PTR [rsp+0x10]','6: ret']),6,'X86_R12',False)
for name,(asm,pc,reg,want) in cases.items():
 got=check(asm)[pc][reg]
 if name=='join': assert not isinstance(got,EntryPointer),got
 else: assert type(got)==type(want) and got==want,(name,got,want)
 print(name,'ok')
