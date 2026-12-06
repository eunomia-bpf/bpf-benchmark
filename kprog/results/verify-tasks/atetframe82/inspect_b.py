import json,struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
r=Path('/workspaces/kprog-raw/atetframe82');p=r/'gen/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA/trusted_arm64.bpf.o'
rows=[]
with p.open('rb') as f:
 elf=ELFFile(f)
 for section in elf.iter_sections():
  if not section['sh_flags'] & 4:continue
  data=section.data()
  for i in range(0,len(data),8):
   op,regs,off,imm=struct.unpack_from('<BBhi',data,i);dst=regs&15;src=regs>>4
   if op&7 in [1,2,3] and ((op&7==1 and src==10) or (op&7 in [2,3] and dst==10)):
    rows.append(dict(section=section.name,instruction=i//8,offset=off,opcode=op))
summary=dict(B=str(p),minimum_direct_offset=min((x['offset'] for x in rows),default=0),accesses_below_512=sum(x['offset'] < -512 for x in rows),direct_accesses=len(rows),first_below_512=next((x for x in rows if x['offset'] < -512),None))
(r/'generated-frame-accesses.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary))
