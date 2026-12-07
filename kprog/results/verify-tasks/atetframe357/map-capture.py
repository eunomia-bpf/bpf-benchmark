from pathlib import Path
import json,struct,bisect
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/atetframe357')
obj=Path('/workspaces/kprog-raw/atetframe349/gen/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA/trusted_arm64.bpf.o')
hist=json.loads((R/'histogram.json').read_text())
mapdata=json.loads(Path('/workspaces/kprog-raw/atetframe349/next-source-pc-map.json').read_text())
with obj.open('rb') as f:
 e=ELFFile(f);sec=e.get_section_by_name('kprobe/trusted');ins=list(struct.iter_unpack('<BBhi',sec.data()))
 b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def string(i):return strings[i:strings.index(b'\0',i)].decode()
 x=e.get_section_by_name('.BTF.ext').data();eh=struct.unpack_from('<HBBIIIIIII',x);pos=eh[3]+eh[6];end=pos+eh[7];size=struct.unpack_from('<I',x,pos)[0];pos+=4;infos=[]
 while pos<end:
  name,num=struct.unpack_from('<II',x,pos);pos+=8
  for _ in range(num):
   off,filename,line,col=struct.unpack_from('<IIII',x,pos);pos+=size
   if string(name)=='kprobe/trusted':infos.append(dict(B=off//8,file=string(filename),source=string(line),line=col>>10,column=col&1023))
 infos.sort(key=lambda r:r['B'])
 for row in hist['top']:
  n=row['B'];i=bisect.bisect_right([r['B'] for r in infos],n)-1;src=infos[i] if i>=0 else None
  row.update(source=src,P=None)
  if src and src['file']==mapdata.get('source'):
   label=next((r for r in reversed(mapdata['labels']) if r['line']<=src['line']),None)
   if label:row['P']=label['P']
  row['backward_edges']=[dict(B=k,target=k+1+off) for k,(op,reg,off,imm) in enumerate(ins) if (op&7) in (5,6) and off<0 and op not in (0x85,0x95) and k+1+off<=n<=k][-12:]
hist.update(request='post-BZEDvA',source_commit='0a6b92a808781935cac4ca749f3f079494408a46',diagnostic_only=True,indexed_verdict_unchanged=True)
(R/'measured-loop-evidence.json').write_text(json.dumps(hist,indent=2)+'\n')
for r in hist['top'][:5]:print('B'+str(r['B']),'visits',r['visits'],'P',r['P'],'backedges',len(r['backward_edges']))
