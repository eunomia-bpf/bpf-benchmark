import json,struct,sys,bisect
from pathlib import Path
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/arange72')
B=Path('/workspaces/kprog-raw/arange70/gen/arm64_qemu_corpus_19700101_000003_665543-post-3JT6pR/trusted_arm64.bpf.o')
def map_indices(indices):
 with B.open('rb') as f:
  e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
  def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
  x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);p=h[3]+h[6];end=p+h[7];size=struct.unpack_from('<I',x,p)[0];p+=4;sections={}
  while p<end:
   name,num=struct.unpack_from('<II',x,p);p+=8;rows=[]
   for _ in range(num):
    off,file,line,col=struct.unpack_from('<IIII',x,p);p+=size;rows.append({'local_B':off//8,'file':st(file),'text':st(line),'line':col>>10,'col':col&1023})
   sections[st(name)]=rows
  main=next(s for s in sections if s!='.text');base=e.get_section_by_name(main).data_size//8;out=[]
  for n in indices:
   sec='.text' if n>=base else main;idx=n-base if n>=base else n;rows=sections[sec];q=bisect.bisect_right([v['local_B'] for v in rows],idx)-1;r=dict(rows[q]);r.update(B=n,section=sec);out.append(r)
  return out
if __name__=='__main__':
 out=map_indices(map(int,sys.argv[1:]));(R/'source-map.json').write_text(json.dumps(out,indent=2)+'\n')
 for r in out:print('B'+str(r['B']),r['file'].rsplit('/',1)[-1]+':'+str(r['line']),r['text'][:300])
