import json,struct,bisect
from pathlib import Path
from elftools.elf.elffile import ELFFile
RAW=Path('/workspaces/kprog-raw/copyhelper56'); rows=json.loads((RAW/'frame-evidence.json').read_text())
for r in rows:
 with open(r['B'],'rb') as f:
  e=ELFFile(f); b=e.get_section_by_name('.BTF').data(); h=struct.unpack_from('<HBBIIIII',b); ss=b[h[3]+h[6]:h[3]+h[6]+h[7]]
  def st(o):return ss[o:ss.find(b'\0',o)].decode(errors='replace')
  ex=e.get_section_by_name('.BTF.ext').data(); eh=struct.unpack_from('<HBBIIIIIII',ex); p=eh[3]+eh[6]; end=p+eh[7]; sz=struct.unpack_from('<I',ex,p)[0]; p+=4; sec_lines={}
  while p<end:
   sec,n=struct.unpack_from('<II',ex,p); p+=8; ls=[]
   for _ in range(n):
    io,fn,ln,lc=struct.unpack_from('<IIII',ex,p);p+=sz;ls.append(dict(index=io//8,file=st(fn),line=st(ln),line_number=lc>>10,column=lc&1023))
   sec_lines[st(sec)]=ls
  for fun in r['functions']:
   ls=sec_lines.get(fun['section'],[]); ix=[l['index'] for l in ls]; peak=[]
   for off,accesses in fun['slots'].items():
    if int(off)>-480:continue
    a=accesses[0]; at=bisect.bisect_right(ix,a[0])-1
    peak.append(dict(offset=int(off),access_count=len(accesses),first_access=a,source=ls[at] if at>=0 else None))
   fun['peak_slots']=peak
  reloc_calls=[]
  for sec in e.iter_sections():
   if sec['sh_type'] not in ('SHT_REL','SHT_RELA'):continue
   target=e.get_section(sec['sh_info']); sym=e.get_section(sec['sh_link']); data=target.data()
   if not target['sh_flags']&4:continue
   for rel in sec.iter_relocations():
    off=rel['r_offset']; op=data[off]
    if op==0x85:
     s=sym.get_symbol(rel['r_info_sym']); reloc_calls.append(dict(section=target.name,index=off//8,symbol=s.name,symbol_type=s['st_info']['type'],target_section=s['st_shndx'],target_value=s['st_value']))
  r['call_relocations']=reloc_calls
 print(r['request'].split('post-')[-1],[(x['name'],[(p['offset'],p['source']['line'][:100] if p['source'] else '') for p in x['peak_slots']]) for x in r['functions']], 'reloc_calls',len(reloc_calls))
(RAW/'frame-evidence.json').write_text(json.dumps(rows,indent=2)+'\n')
