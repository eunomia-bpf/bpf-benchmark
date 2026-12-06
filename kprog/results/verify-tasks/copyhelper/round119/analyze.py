import json,struct,hashlib,re,gzip,sys,collections
from pathlib import Path
from elftools.elf.elffile import ELFFile
obj=Path(sys.argv[1]);log=Path(sys.argv[2]);out=Path(sys.argv[3])
with obj.open('rb') as f:
 e=ELFFile(f);btf=e.get_section_by_name('.BTF').data();ext=e.get_section_by_name('.BTF.ext').data()
 h=struct.unpack_from('<HBBIIIII',btf);strings=btf[h[3]+h[6]:h[3]+h[6]+h[7]]
 def string(n):return strings[n:strings.index(b'\0',n)].decode(errors='replace')
 h=struct.unpack_from('<HBBIIIIIII',ext);pos=h[3]+h[6];end=pos+h[7];size=struct.unpack_from('<I',ext,pos)[0];pos+=4;maps={}
 while pos<end:
  name,n=struct.unpack_from('<II',ext,pos);pos+=8;rows=[]
  for _ in range(n):
   off,file,line,lc=struct.unpack_from('<IIII',ext,pos);pos+=size
   rows.append(dict(B=off//8,file=string(file),line=string(line),source_line=lc>>10))
  maps[string(name)]=rows
 s=gzip.open(log,'rt').read() if log.suffix=='.gz' else log.read_text()
 failure=re.search(r'(?m)^(\d+):.*BPF program is too large.*$',s)
 index=int(failure[1]) if failure else None
 data=e.get_section_by_name('kprobe/trusted').data();mapping=maps['kprobe/trusted']
 def at(b):
  rows=[x for x in mapping if x['B']<=b];m=rows[-1] if rows else None
  code,regs,off,imm=struct.unpack_from('<BBhi',data,b*8)
  return dict(B=b,code=hex(code),registers=regs,offset=off,immediate=imm,mapping=m)
 frame={};refs=[]
 for sec in e.iter_sections():
  if not int(sec['sh_flags'])&4:continue
  vals=[]
  for off in range(0,len(sec.data()),8):
   code,regs,delta,imm=struct.unpack_from('<BBhi',sec.data(),off)
   if (code&7 in (2,3) and regs&15==10 or code&7==1 and regs>>4==10) and delta<0:
    vals.append(-delta)
    if delta==-512 and sec.name=='kprobe/trusted':refs.append(at(off//8))
  frame[sec.name]=max(vals,default=0)
 result=dict(object=str(obj),object_sha256=hashlib.sha256(obj.read_bytes()).hexdigest(),log=str(log),frame_bytes=frame,processed=int(re.search(r'processed (\d+) insns',s)[1]),first_refusal_B=index,refusal_window=[at(i) for i in range(max(0,index-8),index+1)] if index is not None else [],frame512_reference_count=len(refs),frame512_references=refs)
 out.write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps({k:result[k] for k in ['frame_bytes','processed','first_refusal_B','frame512_reference_count']}))
 if result['refusal_window']:print(json.dumps(result['refusal_window'][-1]))
