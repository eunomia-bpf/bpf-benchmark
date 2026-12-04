exec(open('/workspaces/kprog-raw/xctxtr3/check-analysis.py').read().split('for name,')[0])
from dataclasses import replace
def helper(offset):
 asm=prefix+chr(10).join(['2: mov rdx, rdi',f'3: lea rdi, [rsp+{offset}]','4: mov esi, 8','5: call 0','6: mov r12, QWORD PTR [rsp+0x10]','7: ret'])
 ins=[]
 for s in asm.splitlines():
  pc,raw=s.split(': ',1);op,_,args=raw.partition(' ')
  i=g.NativeInsn(int(pc,16),raw,op,tuple(a.strip() for a in args.split(',')) if args else ())
  ins.append(replace(i,reloc_symbol='bpf_probe_read_kernel') if op=='call' else i)
 states={};g.check_definedness(ins,{},None,g,packet_abi=False,incoming_states=states)
 regs=list(dict.fromkeys(r[0] for r in g.REGS.values()))+['X86_XMM0']
 return states[(),7].aliases[regs.index('X86_R12')]
assert helper('0')==EntryPointer(0)
assert helper('0x10') is False
print('helper disjoint write preserves and overlap clears: ok')
