from pathlib import Path
from elftools.elf.elffile import ELFFile
import struct,json
p=Path('/workspaces/kprog-raw/atetframe173/gen/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA/trusted_arm64.bpf.o')
records=[]
with p.open('rb') as f:
 for s in ELFFile(f).iter_sections():
  if not s['sh_flags'] & 4:continue
  for i,(op,regs,off,imm) in enumerate(struct.iter_unpack('<BBhi',s.data())):
   kind=op&7;dst=regs&15;src=regs>>4
   if off<0 and ((kind==1 and src==10) or (kind in [2,3] and dst==10)):
    records.append(dict(section=s.name,instruction=i,offset=off))
frame=-min((r['offset'] for r in records),default=0)
payload=dict(frame_bytes=frame,first_beyond_512=next((r for r in records if r['offset'] < -512),None),deepest=next((r for r in records if r['offset']==-frame),None))
Path('/workspaces/kprog-raw/atetframe173/frame.json').write_text(json.dumps(payload,indent=2)+'\n')
print(json.dumps(payload))
