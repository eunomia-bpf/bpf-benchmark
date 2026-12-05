from pathlib import Path
import json,gzip,re,struct
from elftools.elf.elffile import ELFFile
from elftools.elf.relocation import RelocationSection
R=Path('/workspaces/kprog-raw/atetframe45');D=Path('/workspaces/repository/kprog/results/verify-tasks/atetframe49')
log=next((R/'results/atetframe45-001').glob('*.log.gz'));s=gzip.open(log,'rt',errors='replace').read();lines=s.splitlines()
processed=int(re.search(r'processed (\d+) insns',s)[1]);i=next(i for i,l in enumerate(lines) if 'invalid func unknown#-1' in l)
previous=[(j,l) for j,l in enumerate(lines[:i]) if re.match(r'^\d+: \(',l)];j,ins=previous[-1];idx=int(ins.split(':',1)[0]);offset=idx*8
facts=dict(request='post-JJoagQ',verdict='refused',source_commit='04a9690c128f971e6c52cd8a1426870d0919af4c',processed=processed,first_refusal_instruction=idx,checker_message=lines[i],instruction=ins,checker_context=lines[max(0,j-4):i+1],log=str(log))
with (R/'JJoagQ.map-ext.bpf.o').open('rb') as f:
 e=ELFFile(f);sec=e.get_section_by_name('kprobe/trusted');facts['instruction_bytes']=sec.data()[offset:offset+8].hex()
 rels=[]
 for rel in e.iter_sections():
  if not isinstance(rel,RelocationSection) or e.get_section(rel['sh_info']).name!=sec.name:continue
  symbols=e.get_section(rel['sh_link'])
  for r in rel.iter_relocations():
   if abs(r['r_offset']-offset)<=16:rels.append(dict(offset=r['r_offset'],type=r['r_info_type'],symbol=symbols.get_symbol(r['r_info_sym']).name))
 facts['relocations']=rels
 b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def name(n):return strings[n:strings.index(b'\0',n)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();magic,ver,flags,hlen,fo,fl,lo,ll=struct.unpack_from('<HBBIIIII',x)
 p=hlen+lo;end=p+ll;size=struct.unpack_from('<I',x,p)[0];p+=4
 found=[]
 while p<end:
  section,n=struct.unpack_from('<II',x,p);p+=8
  entries=[]
  for k in range(n):
   off,fn,ln,linecol=struct.unpack_from('<IIII',x,p);p+=size
   if name(section)==sec.name:entries.append(dict(offset=off,file=name(fn),line_text=name(ln),line=linecol>>10,column=linecol&1023))
  before=[v for v in entries if v['offset']<=offset]
  if before:found.append(max(before,key=lambda v:v['offset']))
 facts['P_mapping']=found
(D/'instruction-evidence.json').write_text(json.dumps(facts,indent=2)+'\n');(R/'atetframe49-instruction-evidence.json').write_text(json.dumps(facts,indent=2)+'\n')
print('verdict',facts['verdict'],'processed',processed,'first_refusal_instruction',idx)
print('P_mapping',found)
print('relocations',rels)
