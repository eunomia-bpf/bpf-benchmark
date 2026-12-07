import json,struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
root=Path('/workspaces/kprog-raw/xtetlimit175');rows=[]
for line in (root/'pair-requests.tsv').read_text().splitlines():
 row=line.split('\t');key=row[0]+'-'+row[2];b=root/'gen'/key/'trusted_x86.bpf.o'
 if not b.exists():continue
 sections={}
 with b.open('rb') as f:
  elf=ELFFile(f)
  for s in elf.iter_sections():
   if not s['sh_flags']&4:continue
   frame=0
   for op,ds,off,imm in struct.iter_unpack('<BBhi',s.data()):
    dst,src=ds&15,ds>>4
    if (op&7)==1 and src==10 or (op&7) in (2,3) and dst==10:frame=max(frame,-off)
   sections[s.name]={'frame_bytes':frame,'instruction_slots':s.data_size//8}
 rows.append({'request':row[2],'sections':sections})
(root/'candidate2-frames.json').write_text(json.dumps(rows,indent=2)+'\n');print(json.dumps(rows))

assert all(v['frame_bytes'] <= 512 for row in rows for v in row['sections'].values()), 'frame exceeds 512 bytes'
