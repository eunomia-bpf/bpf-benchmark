import sys,subprocess,struct
from pathlib import Path
from types import SimpleNamespace as N
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-copyhelper209/kprog')
import verifier_shaping as s
lines=[]
s.append_x86_bounded_pair_cursor(lines,N(addr=0x10b0,operands=('rcx','[rsp]')),dict(fields=dict(remaining=-192,base=-232),bound=4096),isa=N(append_step=lambda l,i:None,reg_info=lambda r:('X86_RCX',64,0)))
emitted='\n'.join(lines)
assert '%1 %%= 4097\\n\\t%0 += %1' in emitted
assert emitted.index('%%= 4097') < emitted.index('X86_SIM_L_STORE_REG_CELL')
for remaining in range(4097):
 for base in (0,1,(1<<64)-4097,(1<<64)-1):
  assert (base+remaining)%(1<<64)==(base+(remaining%4097))%(1<<64)
scratch=Path('/var/tmp/kprog-tmp/copyhelper209');scratch.mkdir(parents=True,exist_ok=True)
c=scratch/'projection.c';o=scratch/'projection.o'
c.write_text('void *f(void *pointer, unsigned long long remaining) { asm volatile("%1 %%= 4097\\n\\t%0 += %1" : "+&r"(pointer), "+&r"(remaining)); return pointer; }\n')
subprocess.run(['clang-18','-target','bpf','-O2','-c',str(c),'-o',str(o)],check=True,stdin=subprocess.DEVNULL)
from elftools.elf.elffile import ELFFile
with o.open('rb') as f:data=ELFFile(f).get_section_by_name('.text').data()
ins=[struct.unpack_from('<BBhi',data,n) for n in range(0,len(data),8)]
mod=next(n for n,i in enumerate(ins) if i[0]==0x97 and i[3]==4097)
assert ins[mod+1][0]==0x0f,ins
print('16388 modular identity cases passed; emitted BPF keeps immediate modulo and typed addition adjacent')
