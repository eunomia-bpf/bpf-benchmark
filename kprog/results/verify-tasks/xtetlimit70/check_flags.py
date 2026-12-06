"""Check the emitted zero flag on sign boundaries and 32-bit equality operands."""
import json,os,random,re,struct,subprocess
from pathlib import Path
from elftools.elf.elffile import ELFFile
W=Path(os.environ['KPROG_PROOF_ROOT']);T=Path('/var/tmp/kprog-tmp/xtetlimit70');T.mkdir(parents=True,exist_ok=True)
s=(W/'kprog/x86/x86_sim_local_bpf.h').read_text();body=s.split('inline __u8 x86_sim_bpf_zero_flag(__u64 value)\n{',1)[1].split('\n}',1)[0]
(T/'zero.c').write_text('typedef unsigned long long __u64;typedef unsigned char __u8;\n__u8 flag(__u64 value) {\n'+body+'\n}\n')
subprocess.run(['clang-18','-target','bpf','-O2','-c',str(T/'zero.c'),'-o',str(T/'zero.o')],check=True,stdin=subprocess.DEVNULL)
with (T/'zero.o').open('rb') as f:code=ELFFile(f).get_section_by_name('.text').data()
ops=[struct.unpack_from('<BBhi',code,i) for i in range(0,len(code),8)]
assert [x[0] for x in ops]==[0xbf,0x87,0x4f,0x77,0xa7,0x95],ops
assert ops[3][3]==63 and ops[4][3]==1
mask=(1<<64)-1
def emitted(v):
 regs=[0]*11;regs[1]=v
 for op,rs,off,imm in ops:
  d=rs&15;s=rs>>4
  if op==0xbf:regs[d]=regs[s]
  elif op==0x87:regs[d]=-regs[d]&mask
  elif op==0x4f:regs[d]|=regs[s]
  elif op==0x77:regs[d]>>=imm
  elif op==0xa7:regs[d]^=imm
  elif op==0x95:return regs[0]
values=list(range(65536))+[1<<n for n in range(64)]+[(1<<n)-1 for n in range(1,65)]+[mask-(1<<n) for n in range(64)]
rng=random.Random(2264);values += [rng.getrandbits(64) for _ in range(10000)]
for v in values:assert emitted(v)==int(v==0),v
pairs=[(0,0),(0,1),(0xffffffff,0xffffffff),(0x80000000,0x7fffffff)] + [(rng.getrandbits(32),rng.getrandbits(32)) for _ in range(10000)]
for a,b in pairs:assert emitted(a^b)==int(a==b),(a,b)
base_report=dict(value_cases=len(values),equality_cases=len(pairs),instruction_opcodes=[hex(x[0]) for x in ops],proof='For nonzero unsigned v, v or -v has bit 63 set; for zero it is zero. Shift 63 and xor 1 yields the exact zero flag.')

body=(W/'kprog/x86/x86_sim_local_bpf.h').read_text().split('inline __u8 x86_sim_bpf_invert_flag(__u64 flag)\n{',1)[1].split('\n}',1)[0]
(T/'invert.c').write_text('typedef unsigned long long __u64;typedef unsigned char __u8;\n__u8 invert(__u64 flag) {\n'+body+'\n}\n')
subprocess.run(['clang-18','-target','bpf','-O2','-c',str(T/'invert.c'),'-o',str(T/'invert.o')],check=True,stdin=subprocess.DEVNULL)
with (T/'invert.o').open('rb') as f:inverse_code=ELFFile(f).get_section_by_name('.text').data()
inverse_ops=[struct.unpack_from('<BBhi',inverse_code,i) for i in range(0,len(inverse_code),8)]
assert all(op in (0xbf,0xa7,0x57,0x95) for op,rs,off,imm in inverse_ops),inverse_ops
assert any(op==0xa7 and imm==1 for op,rs,off,imm in inverse_ops)
def inverse(v):
 regs=[0]*11;regs[1]=v
 for op,rs,off,imm in inverse_ops:
  d=rs&15;t=rs>>4
  if op==0xbf:regs[d]=regs[t]
  elif op==0xa7:regs[d]^=imm
  elif op==0x57:regs[d]&=imm
  elif op==0x95:return regs[0]
for v in values:assert inverse(emitted(v))==int(v!=0)
for a,b in pairs:assert inverse(emitted(a^b))==int(a!=b)
byte_cases=0
for v in [0,1]:
 for shift in [0,8]:
  for word in [0,mask,0x123456789abcdef0]+[rng.getrandbits(64) for _ in range(10000)]:
   candidate=(word&~(255<<shift))|(inverse(v)<<shift)
   expected=(word&~(255<<shift))|(int(v==0)<<shift)
   assert candidate==expected;byte_cases+=1
base_report.update(inverse_opcodes=[hex(x[0]) for x in inverse_ops],composed_value_cases=len(values),composed_equality_cases=len(pairs),byte_preservation_cases=byte_cases)
print(json.dumps(base_report))
