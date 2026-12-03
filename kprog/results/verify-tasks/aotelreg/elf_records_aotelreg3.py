from pathlib import Path
from elftools.elf.elffile import ELFFile
import struct,json
root=Path('/workspaces/kprog-raw/aotelreg')
key='arm64_qemu_corpus_19700101_000003_251076-post-4PVpCs'
paths=[root/'candidate-aotelreg2/gen'/key/'trusted_arm64.bpf.o',Path('/workspaces/kprog-raw/ascalar/candidate4/gen')/key/'trusted_arm64.bpf.o',Path('/workspaces/kprog-raw/aotelidx/control-base/gen')/key/'trusted_arm64.bpf.o']
out=[]
for path in paths:
 with path.open('rb') as f:
  e=ELFFile(f); b=e.get_section_by_name('.BTF').data(); strs_off,strs_len=struct.unpack_from('<II',b,16);hdr=struct.unpack_from('<I',b,4)[0];strings=b[hdr+strs_off:hdr+strs_off+strs_len]
  ext=e.get_section_by_name('.BTF.ext').data();eh,fo,fl=struct.unpack_from('<III',ext,4);off=eh+fo;end=off+fl;rec=struct.unpack_from('<I',ext,off)[0];off+=4;info=[]
  while off<end:
   name,n=struct.unpack_from('<II',ext,off);off+=8;secname=strings[name:].split(b'\0',1)[0].decode();records=[]
   for _ in range(n):
    pos,tid=struct.unpack_from('<II',ext,off);off+=rec;records.append(dict(byte_offset=pos,type_id=tid))
   info.append(dict(section_index=e.get_section_index(secname),records=records))
  code=[]
  for i,s in enumerate(e.iter_sections()):
   if s['sh_flags']&4:
    data=s.data();calls=[];pseudo=[]
    for j in range(0,len(data),8):
     op,reg,ofs,imm=struct.unpack_from('<BBhi',data,j)
     if op==0x85 and reg>>4==1:calls.append(dict(index=j//8,target=j//8+imm+1))
     if op==0x18 and reg>>4==4:pseudo.append(dict(index=j//8,target=j//8+imm+1))
    funcs=[dict(byte_offset=z['st_value'],bytes=z['st_size']) for z in e.get_section_by_name('.symtab').iter_symbols() if z['st_info']['type']=='STT_FUNC' and z['st_shndx']==i]
    rel=e.get_section_by_name('.rel'+s.name)
    code.append(dict(section_index=i,instructions=len(data)//8,functions=funcs,pseudo_calls=calls,pseudo_function_addresses=pseudo,relocation_count=rel.num_relocations() if rel else 0))
  out.append(dict(artifact=str(path),func_info_record_bytes=rec,func_info=info,code=code))
p=root/'metadata-aotelreg3/elf-functions.json';p.write_text(json.dumps(out,indent=2)+'\n')
for x in out:
 print(Path(x['artifact']).parts[-4], 'func_info',sum(len(y['records']) for y in x['func_info']),'ELF functions',sum(len(y['functions']) for y in x['code']),'local calls',sum(len(y['pseudo_calls']) for y in x['code']),'function addresses',sum(len(y['pseudo_function_addresses']) for y in x['code']))
 print('sections',[(y['section_index'],y['instructions'],len(y['functions']),y['relocation_count']) for y in x['code']])
