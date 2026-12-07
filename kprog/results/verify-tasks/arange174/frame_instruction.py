from pathlib import Path
from elftools.elf.elffile import ELFFile
import struct,json
p=Path('/workspaces/kprog-raw/arange173/gen/arm64_qemu_corpus_19700101_000003_665543-post-fSeJSO/trusted_arm64.bpf.o')
with p.open('rb') as f:
 e=ELFFile(f);s=e.get_section_by_name('kprobe/trusted');data=s.data();depth=0;first=None
 for pc in range(0,len(data),8):
  op,regs,off,imm=struct.unpack_from('<BBhi',data,pc)
  if (op&7) in (1,2,3):
   base=(regs>>4) if (op&7)==1 else (regs&15)
   if base==10 and -off>depth:depth=-off;first=dict(instruction=pc//8,opcode=op,registers=regs,offset=off,immediate=imm)
 out=dict(frame_bytes=depth,first_deepest_access=first,entry='trusted_arm64_arm64_sim_xdp',helper_frames=[])
 try:
  dwarf=e.get_dwarf_info()
  for cu in dwarf.iter_CUs():
   line=dwarf.line_program_for_CU(cu)
   if not line:continue
   previous=None
   for entry in line.get_entries():
    state=entry.state
    if state is None:continue
    if state.address>first['instruction']*8 and previous is not None:
     fe=line['file_entry'][previous.file if line.header.version >= 5 else previous.file-1];out['source']=dict(line=previous.line,column=previous.column,file=fe.name.decode(errors='replace'));break
    previous=state
   if 'source' in out:break
 except Exception as ex:out['source_error']=str(ex)
Path('/workspaces/kprog-raw/arange174/frame-instruction.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
