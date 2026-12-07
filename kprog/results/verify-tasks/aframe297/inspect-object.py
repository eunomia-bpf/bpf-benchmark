import json,struct,subprocess,sys
from pathlib import Path
from elftools.elf.elffile import ELFFile
obj=Path(sys.argv[1]); dest=Path(sys.argv[2]); functions=[]
with obj.open('rb') as stream:
 e=ELFFile(stream);symbols=e.get_section_by_name('.symtab')
 for s in symbols.iter_symbols():
  if s['st_info']['type']!='STT_FUNC' or not isinstance(s['st_shndx'],int) or not s['st_size']:continue
  section=e.get_section(s['st_shndx']); data=section.data()[s['st_value']:s['st_value']+s['st_size']]
  frame=0;witness=None;derived={};calls=0
  for i in range(0,len(data),8):
   op,regs,off,imm=struct.unpack_from('<BBhi',data,i);dst,src=regs&15,regs>>4;value=0
   if op&7 in (1,2,3):
    base=src if op&7==1 else dst
    if base==10 and off<0:value=-off
   if op==0xbf:
    if src==10:derived[dst]=0
    elif src in derived:derived[dst]=derived[src]
    else:derived.pop(dst,None)
   elif op==0x07 and dst in derived:
    derived[dst]+=imm;value=max(value,-derived[dst])
   elif op==0x85:
    if src==1:calls+=1
    for r in range(6):derived.pop(r,None)
   elif op&7 in (0,1,4,7):derived.pop(dst,None)
   if value>frame:frame=value;witness=dict(instruction=i//8,opcode=op,offset=off,immediate=imm)
  functions.append(dict(name=s.name,frame=frame,rounded_frame=(frame+31)//32*32,direct_calls=calls,witness=witness))
 btf=e.get_section_by_name('.BTF').data()
 _,_,_,header,offset,length,_,_=struct.unpack_from('<HBBIIIII',btf)
 pos,end=header+offset,header+offset+length;types=[None]
 sizes={1:4,2:0,3:12,4:12,5:12,6:8,7:0,8:0,9:0,10:0,11:0,12:0,13:8,14:4,15:12,16:0,17:4,18:0,19:12}
 while pos<end:
  _,info,target=struct.unpack_from('<III',btf,pos);kind,count=(info>>24)&31,info&65535
  types.append(dict(kind=kind,target=target,count=count,pos=pos))
  pos+=12+sizes[kind]*(count if kind in (4,5,6,13,15,19) else 1)
 assert pos==end
 funcs=[]
 for i,t in enumerate(types[1:],1):
  if t['kind']!=12:continue
  target=t['target'];valid=0<target<len(types) and types[target]['kind']==13
  proto=types[target] if valid else None
  references=[]
  if proto:
   references=[proto['target']]+[struct.unpack_from('<II',btf,proto['pos']+12+n*8)[1] for n in range(proto['count'])]
  funcs.append(dict(id=i,prototype=target,valid=valid and all(0<=r<len(types) for r in references),references=references))
 assert funcs and all(f['valid'] for f in funcs)
helpers=[f for f in functions if 'native_region' in f['name']]
entries=[f for f in functions if 'native_region' not in f['name']]
assert len(helpers)==1 and len(entries)==1
chain=entries[0]['rounded_frame']+helpers[0]['rounded_frame']
result=dict(object=str(obj),functions=functions,rounded_chain=chain,limit=512,btf_types=len(types)-1,btf_functions=funcs,method='negative R10 accesses and R10-derived immediate addresses; single-helper direct call chain; 32-byte rounding')
dest.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(dict(frames=[f['frame'] for f in functions],rounded_chain=chain,btf_functions_valid=all(f['valid'] for f in funcs))))
