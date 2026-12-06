import json,struct,gzip,re
from pathlib import Path
from elftools.elf.elffile import ELFFile
base=Path('/workspaces/kprog-raw/atetframe66');output=[]
for d in json.loads((base/'load-results.json').read_text()):
 lines=gzip.open(d['log'],'rt',errors='replace').read().splitlines()
 err=next(i for i,l in enumerate(lines) if 'invalid mem access' in l or 'pointer arithmetic with <<=' in l)
 insn=int(re.match(r'(\d+):',lines[err-1])[1]);n=d['key'].split('-')[-1]
 with open(d['B'],'rb') as f:
  elf=ELFFile(f);btf=elf.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',btf);strings=btf[h[3]+h[6]:h[3]+h[6]+h[7]]
  def string(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
  ext=elf.get_section_by_name('.BTF.ext').data();eh=struct.unpack_from('<HBBIIIIIII',ext);pos=eh[3]+eh[6];end=pos+eh[7];size=struct.unpack_from('<I',ext,pos)[0];pos+=4;matches=[]
  while pos<end:
   sec,count=struct.unpack_from('<II',ext,pos);pos+=8;section=string(sec);best=None
   for _ in range(count):
    offset,file,source,lc=struct.unpack_from('<IIII',ext,pos);pos+=size
    if offset<=insn*8:best=dict(section=section,B=offset//8,file=string(file),source=string(source),line=lc>>10,column=lc&1023)
   if best:matches.append(best)
  sizes={s.name:s.data_size//8 for s in elf.iter_sections() if s['sh_flags']&4}
 evidence=dict(request=d['key'],app=d['app'],entry=d['entry'],source_commit=d['source_commit'],verify_commit=d['verify_commit'],verdict=d['status'],B=d['B'],log=d['log'],context=d['context'],first_refusal_B=insn,first_refusal=lines[err],instructions=lines[max(0,err-4):err],processed=[int(re.search(r'processed (\d+) insns',l)[1]) for l in lines if re.search(r'processed (\d+) insns',l)],line_mappings=matches,section_instructions=sizes,index_key=d['index']['key'])
 output.append(evidence);print(n, d['status'], 'B'+str(insn), 'processed', evidence['processed'])
Path('/workspaces/kprog-raw/atetframe68/instruction-evidence.json').write_text(json.dumps(output,indent=2)+'\n')
