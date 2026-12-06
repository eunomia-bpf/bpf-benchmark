import json,struct,bisect,re
from pathlib import Path
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/atetframe139');obj=Path('/workspaces/kprog-raw/atetframe139/gen/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY/trusted_arm64.bpf.o')
summary=(R/'post-TNNfTY.context.vlog.txt').read_text(); match=re.search(r'\tB(\d+)\t',summary); n0=int(match.group(1)) if match else 0
with obj.open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();head=struct.unpack_from('<HBBIIIIIII',x);p=head[3]+head[6];end=p+head[7];size=struct.unpack_from('<I',x,p)[0];p+=4;sections={}
 while p<end:
  name,num=struct.unpack_from('<II',x,p);p+=8;records=[]
  for _ in range(num):
   off,file,line,col=struct.unpack_from('<IIII',x,p);p+=size;records.append(dict(B=off//8,file=st(file),text=st(line),line=col>>10,col=col&1023))
  sections[st(name)]=records
 main=next(s for s in sections if s!='.text');base=e.get_section_by_name(main).data_size//8
 out=[]
 for n in range(max(0,n0-3),n0+4):
  sec='.text' if n>=base else main;idx=n-base if n>=base else n;rows=sections[sec];q=bisect.bisect_right([v['B'] for v in rows],idx)-1;r=dict(rows[q]);r.update(B=n,section=sec);out.append(r)
 (R/'source-map.json').write_text(json.dumps(out,indent=2)+'\n')
 (R/'btf-rows.json').write_text(json.dumps(sections,indent=2)+'\n')
 print('Mapped',len(out),'instructions near B'+str(n0))
