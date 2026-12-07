import json,struct,hashlib
from pathlib import Path
from elftools.elf.elffile import ELFFile
raw=Path('/workspaces/kprog-raw/copyhelper234')
out=Path('/workspaces/kprog-raw/copyhelper235')
records=[]
for rid in ['post-fg2gAp','post-vGBOlO']:
 key='x86_kvm_corpus_20261201_164031_677736-'+rid
 art=json.loads((raw/'gen'/key/'artifacts.json').read_text())
 obj=Path(art['simulator_object'])
 with obj.open('rb') as f:
  elf=ELFFile(f);btf=elf.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',btf);strings=btf[h[3]+h[6]:h[3]+h[6]+h[7]]
  def s(off):return strings[off:strings.index(b'\0',off)].decode(errors='replace')
  ext=elf.get_section_by_name('.BTF.ext').data();eh=struct.unpack_from('<HBBIIIII',ext)
  line_data=ext[eh[3]+eh[6]:eh[3]+eh[6]+eh[7]];size=struct.unpack_from('<I',line_data)[0];pos=4;lines={}
  while pos<len(line_data):
   sec,n=struct.unpack_from('<II',line_data,pos);pos+=8;rows=[]
   for i in range(n):
    offset,file,text,lc=struct.unpack_from('<IIII',line_data,pos);pos+=size
    rows.append(dict(offset=offset,file=s(file),text=s(text),line=lc>>10,column=lc&1023))
   lines[s(sec)]=rows
  frames={};deep=[]
  for section in elf.iter_sections():
   if not int(section['sh_flags'])&4:continue
   stack=[];data=section.data()
   for off in range(0,len(data),8):
    op,regs,disp,imm=struct.unpack_from('<BBhi',data,off)
    if ((op&7 in (2,3) and regs&15==10) or (op&7==1 and regs>>4==10)) and disp<0:
     stack.append((off,op,regs,disp,imm))
   depth=max((-r[3] for r in stack),default=0);frames[section.name]=depth
   for off,op,regs,disp,imm in stack:
    if -disp!=depth:continue
    source=next((r for r in reversed(lines.get(section.name,[])) if r['offset']<=off),None)
    deep.append(dict(section=section.name,B=off//8,opcode=hex(op),dst=regs&15,src=regs>>4,offset=disp,immediate=imm,source=source))
  record=dict(request=rid,candidate='e30b196c1083f42cdf34b363159f857eddead02c',object=str(obj),object_sha256=hashlib.sha256(obj.read_bytes()).hexdigest(),frames=frames,rounded_chain_bytes=sum((n+31)//32*32 for n in frames.values()),deepest_stack_accesses=deep,comparison=(raw/'loads'/(key+'.bsame.txt')).read_text().strip(),status='frame-over-512',new_loads=0,new_claims=0)
  records.append(record)
(out/'stack-evidence.json').write_text(json.dumps(records,indent=2)+'\n')
for r in records:print(json.dumps(dict(request=r['request'],frames=r['frames'],rounded_chain=r['rounded_chain_bytes'],deepest_access_count=len(r['deepest_stack_accesses']),first=r['deepest_stack_accesses'][0])))
