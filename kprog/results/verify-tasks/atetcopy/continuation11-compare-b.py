from pathlib import Path
from elftools.elf.elffile import ELFFile
import struct,json,hashlib
R=Path('/workspaces/kprog-raw/atetcopy/continuation11');result=[]
for name,base,proc,stack in [('accepted','atetcopy4/candidate12',9913749,'456+0'),('refused','continuation10/gen',16777217,'344')]:
 p=next((Path('/workspaces/kprog-raw/atetcopy')/base).glob('*post-3zovZd/trusted_arm64.bpf.o'))
 with p.open('rb') as f:
  e=ELFFile(f);secs=[s for s in e.iter_sections() if s['sh_flags']&4 and s['sh_size']]; code=next(s.data() for s in secs if s.name=='kprobe/trusted')
  stats=dict(retained_run=name,request='post-3zovZd',B_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),proof_sha256=hashlib.sha256(p.with_name('trusted_arm64.proof.o').read_bytes()).hexdigest(),main_code_slots=len(code)//8,executable_section_slots=[s['sh_size']//8 for s in secs],long_unconditional_jumps=0,subprogram_calls=0,conditional_branches=0,processed_instructions=proc,stack_depth=stack)
  i=0
  while i<len(code):
   op,regs,off,imm=struct.unpack_from('<BBhi',code,i)
   stats['long_unconditional_jumps']+=op==6
   stats['subprogram_calls']+=op==0x85 and regs>>4==1
   stats['conditional_branches']+=(op&7 in (5,6) and op&0xf0 not in (0,0x80,0x90))
   i+=16 if op==0x18 else 8
 result.append(stats)
(R/'B-structural-comparison.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
