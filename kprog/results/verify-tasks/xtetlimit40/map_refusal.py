from pathlib import Path
from elftools.elf.elffile import ELFFile
import struct,json,re,gzip,hashlib
r=Path('/workspaces/kprog-raw/xtetlimit40');B=next((r/'gen').glob('*/trusted_x86.bpf.o'));target=19902
with B.open('rb') as f:
 e=ELFFile(f);bt=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',bt);strings=bt[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(o):return strings[o:strings.index(b'\0',o)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();magic,v,flags,hl,fo,fl,lo,ll=struct.unpack_from('<HBBIIIII',x);p=hl+lo;sz=struct.unpack_from('<I',x,p)[0];p+=4;rows=[]
 while p<hl+lo+ll:
  sec,n=struct.unpack_from('<II',x,p);p+=8
  for i in range(n):
   off,file,line,lc=struct.unpack_from('<IIII',x,p);p+=sz
   if st(sec)=='kprobe/trusted':rows.append(dict(B=off//8,file=st(file),line=lc>>10,text=st(line)))
 mapping=[a for a in rows if target-3<=a['B']<=target+3]
 preceding=[a for a in rows if a['B']<=target and re.search(r'0x[0-9a-f]+',a['text'])]
 source=preceding[-1] if preceding else None
 d=e.get_section_by_name('kprobe/trusted').data();ins=[]
 for i in range(target-2,target+3):
  op,regs,off,imm=struct.unpack_from('<BBhi',d,i*8);ins.append(dict(B=i,op=hex(op),dst=regs&15,src=regs>>4,offset=off,immediate=imm))
 result=dict(source_commit=(r/'source-commit.txt').read_text().strip(),request='post-13aOPX',status='refused',processed=1947,first_refusal_instruction=target,mapping=mapping,nearest_native_line=source,instructions=ins,static_frame_bytes=528,rounded_frame_bytes=544,first_refusal='stack write at -520, width 8')
 (r/'refusal-mapping.json').write_text(json.dumps(result,indent=2));print(json.dumps(dict(B=target,source=source,frame=528,processed=1947)))
 def metrics(path):
  with path.open('rb') as f:
   e=ELFFile(f);slots=jumps=loads=0
   for sec in e.iter_sections():
    if sec['sh_flags']&4:
     data=sec.data();slots+=len(data)//8
     for i in range(0,len(data),8):
      op,regs,off,imm=struct.unpack_from('<BBhi',data,i)
      jumps+=(op&7 in (5,6) and op&0xf0 not in (0,0x80,0x90));loads+=(op&7==1 and regs>>4==10)
   return dict(bytecode_slots=slots,conditional_jumps=jumps,stack_loads=loads)
 old=next(Path('/workspaces/kprog-raw/xtetlimit39/gen').glob('*/trusted_x86.bpf.o'))
 comparison=dict(old_source_commit='b8d191805d',new_source_commit=result['source_commit'],before=metrics(old),after=metrics(B),B_sha256=hashlib.sha256(B.read_bytes()).hexdigest());(r/'bytecode-comparison.json').write_text(json.dumps(comparison,indent=2));print(json.dumps(comparison))
