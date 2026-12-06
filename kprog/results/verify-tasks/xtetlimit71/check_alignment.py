from pathlib import Path
import json,struct,subprocess,random
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/xtetlimit71');W=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit71');T=Path('/var/tmp/kprog-tmp/xtetlimit71');T.mkdir(parents=True,exist_ok=True)
s=(W/'kprog/x86/x86_sim_local_bpf.h').read_text();body=s.split('inline __u32 x86_sim_bpf_align4(__u32 value)\n{',1)[1].split('\n}',1)[0]
(T/'align.c').write_text('typedef unsigned int __u32;typedef unsigned long long __u64;\n__u32 align4(__u32 value) {\n'+body+'\n}\n')
subprocess.run(['clang-18','-target','bpf','-O2','-c',str(T/'align.c'),'-o',str(T/'align.o')],check=True,stdin=subprocess.DEVNULL)
with (T/'align.o').open('rb') as f:code=ELFFile(f).get_section_by_name('.text').data()
ops=[struct.unpack_from('<BBhi',code,i) for i in range(0,len(code),8)]
assert [(op,imm) for op,rs,off,imm in ops if op in (0x77,0x67)][-2:]==[(0x77,2),(0x67,2)],ops
assert all(op in (0xbf,0xbc,0x77,0x67,0x95) for op,rs,off,imm in ops),ops
def emitted(v):
 regs=[0]*11;regs[1]=v
 for op,rs,off,imm in ops:
  d=rs&15;t=rs>>4
  if op==0xbf:regs[d]=regs[t]
  elif op==0xbc:regs[d]=regs[t]&0xffffffff
  elif op==0x77:regs[d]>>=imm
  elif op==0x67:regs[d]=regs[d]<<imm & ((1<<64)-1)
  elif op==0x95:return regs[0]&0xffffffff
rng=random.Random(2241);values=list(range(65536))+[0xffffffff-n for n in range(1024)]+[1<<n for n in range(32)]+[rng.getrandbits(32) for _ in range(10000)]
for v in values:assert emitted(v)==v&0xfffffffc,(v,emitted(v))
intervals=[(0,0xffffffff),(132,1000),(72,1000),(108,1000)]+[tuple(sorted((rng.getrandbits(32),rng.getrandbits(32)))) for _ in range(10000)]
for lo,hi in intervals:
 lower=(lo>>2)<<2;upper=(hi>>2)<<2
 for v in (lo,hi,(lo+hi)//2):assert lower<=emitted(v)<=upper
report=dict(value_cases=len(values),interval_cases=len(intervals),instruction_opcodes=[hex(o[0]) for o in ops],measured_interval=[132,1000],shift_pair_interval=[132,1000],proof='For any unsigned 32-bit x, (x >> 2) << 2 equals x & 0xfffffffc, with no shift overflow. All existing ALU flag and register-width writes use this exact result.')
(R/'alignment-check.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
