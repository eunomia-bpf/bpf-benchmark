from pathlib import Path
from elftools.elf.elffile import ELFFile
import struct,json,hashlib,collections,bisect,re
R=Path('/workspaces/kprog-raw/atetframe205')
P=next(Path('/workspaces/kprog-raw/atetframe205/gen').glob('*/trusted_arm64.bpf.o'))
with P.open('rb') as f:
 e=ELFFile(f);sec=e.get_section_by_name('kprobe/trusted');ins=list(struct.iter_unpack('<BBhi',sec.data()))
 b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def string(i):return strings[i:strings.index(b'\x00',i)].decode()
 x=e.get_section_by_name('.BTF.ext').data();eh=struct.unpack_from('<HBBIIIIIII',x);p=eh[3]+eh[6];end=p+eh[7];size=struct.unpack_from('<I',x,p)[0];p+=4;infos=[]
 while p<end:
  name,n=struct.unpack_from('<II',x,p);p+=8
  for _ in range(n):
   off,filename,line,col=struct.unpack_from('<IIII',x,p);p+=size
   if string(name)=='kprobe/trusted':infos.append(dict(B=off//8,file=string(filename),source=string(line),line=col>>10,column=col&1023))
 infos.sort(key=lambda r:r['B']);positions=[r['B'] for r in infos]
 def access(n):
  op,regs,off,imm=ins[n];i=bisect.bisect_right(positions,n)-1
  return dict(B=n,opcode=op,registers=regs,offset=off,immediate=imm,source=infos[i] if i>=0 else None)
 direct=[(n,o) for n,(op,regs,o,imm) in enumerate(ins) if (op&7 in (2,3) and regs&15==10) or (op&7==1 and regs>>4==10)]
 out=dict(request='post-BZEDvA',source_commit='4d6f91b18c',object=str(P),sha256=hashlib.sha256(P.read_bytes()).hexdigest(),instructions=len(ins),deepest_direct_access=min(o for n,o in direct),first_beyond_512=(access(next(n for n,o in direct if o < -512)) if any(o < -512 for n,o in direct) else None),deepest_first_access=access(next(n for n,o in direct if o==min(o for n,o in direct))),out_of_frame_accesses=sum(o < -512 for n,o in direct),offset_histogram=dict(sorted(collections.Counter(o for n,o in direct if o < -512).items())))
mir_path=next(Path('/var/tmp/kprog-tmp/atetframe205/captured-paired').glob('*/1-*')); mir=mir_path.read_text().split('stack:',1)[1].split('body:',1)[0]
objects=[dict(id=int(a),kind=b,size=int(c)) for a,b,c in re.findall(r'id: (\d+),.*?type: ([\w-]+),.*?size: (\d+)',mir)]
out['ordered_mir_stack_objects']=dict(count=len(objects),bytes=sum(o['size'] for o in objects),kinds=dict(collections.Counter(o['kind'] for o in objects)))
(R/'frame-evidence.json').write_text(json.dumps(out,indent=2)+'\n')
print('request',out['request'],'frame',-out['deepest_direct_access'],'instructions',out['instructions'],'out-of-frame accesses',out['out_of_frame_accesses'])
for key in ['first_beyond_512','deepest_first_access']:
 v=out[key];
 if v is None: continue
 s=v['source'];print(key,'B'+str(v['B']),'offset',v['offset'],'source line',s['line'],s['source'][:120])
print('ordered MIR',out['ordered_mir_stack_objects'])

import subprocess
old=Path("/var/tmp/kprog-tmp/atetframe189/retained.bpf.o")
cp=subprocess.run(["python3","/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py",str(old),str(P)],capture_output=True,text=True,stdin=subprocess.DEVNULL)
(R/"post-BZEDvA.bsame.txt").write_text(cp.stdout);(R/"post-BZEDvA.bsame.stderr").write_text(cp.stderr);print(cp.stdout.strip())
