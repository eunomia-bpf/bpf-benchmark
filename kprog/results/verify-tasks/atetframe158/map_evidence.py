from pathlib import Path
import struct,json,bisect,gzip,re
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/atetframe158');P=Path('/workspaces/kprog-raw/atetframe156');key='arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA';obj=P/'gen'/key/'trusted_arm64.bpf.o'
with obj.open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);s=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return s[i:s.index(b'\0',i)].decode(errors='replace')
 d=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',d);p=h[3]+h[6];end=p+h[7];size=struct.unpack_from('<I',d,p)[0];p+=4;rows=[]
 while p<end:
  name,num=struct.unpack_from('<II',d,p);p+=8
  for _ in range(num):
   off,file,line,col=struct.unpack_from('<IIII',d,p);p+=size
   if st(name)=='kprobe/trusted':rows.append(dict(B=off//8,file=st(file),text=st(line),line=col>>10,column=col&1023))
 code=e.get_section_by_name('kprobe/trusted').data();ins=[]
 for n in range(160167,160179):
  op,regs,off,imm=struct.unpack_from('<BBhi',code,n*8);idx=bisect.bisect_right([x['B'] for x in rows],n)-1
  ins.append(dict(B=n,op=hex(op),dst=regs&15,src=regs>>4,offset=off,imm=imm,source=rows[idx]))
log=P/'results/atetframe156-001'/(key+'.log.gz');lines=gzip.open(log,'rt',errors='replace').read().splitlines();stats=[x for x in lines if x.startswith(('processed ','stack depth ','BPF program is too large.'))]
out=dict(request=key,source_commit='be19082bf02d7673f3166349c5208fc8a11206cc',verify_commit='c65d03ba6587a59916d4e33853e8757c12664b10',verdict='refused',first_refusal_B=160173,statistics=stats,instructions=ins)
(R/'instruction-evidence.json').write_text(json.dumps(out,indent=2)+'\n');(R/'source-map.json').write_text(json.dumps(rows,indent=2)+'\n')
x=next(x for x in ins if x['B']==160173);print('refused; processed 16777217; B160173; source line',x['source']['line']);print(x['source']['text'][:250])
