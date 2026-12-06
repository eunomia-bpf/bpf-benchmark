from pathlib import Path
import struct,json,re,bisect,hashlib,subprocess
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/aframe185');G=Path('/workspaces/kprog-raw/aframe180/gen/arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r');lines=Path('/var/tmp/kprog-tmp/aframe185/reconstructed.bpf.c').read_text().splitlines();B=G/'trusted_arm64.bpf.o'
with B.open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);ss=b[h[3]+h[6]:h[3]+h[6]+h[7]];st=lambda i:ss[i:ss.index(b'\0',i)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();hh=struct.unpack_from('<HBBIIIIIII',x);o=hh[3]+hh[6];end=o+hh[7];sz=struct.unpack_from('<I',x,o)[0];o+=4;secs={}
 while o<end:
  name,num=struct.unpack_from('<II',x,o);o+=8;rows=[]
  for _ in range(num):
   off,fi,li,col=struct.unpack_from('<IIII',x,o);o+=sz;rows.append(dict(B=off//8,file=st(fi),text=st(li),line=col>>10))
  secs[st(name)]=rows
 main=next(s for s in secs if s!='.text');base=e.get_section_by_name(main).data_size//8
 comments=[]
 for i,line in enumerate(lines):
  p=re.search(r'/\* (0x[0-9a-f]+):\s*(.*?)\s*\*/',line)
  if p:comments.append((i+1,p[1],p[2]))
 allrows=[];bytecode={}
 for sec,rows in secs.items():
  code=e.get_section_by_name(sec).data();offset=base if sec=='.text' else 0
  for j in range(len(code)//8):
   opcode,regs,off,imm=struct.unpack_from('<BBhi',code,j*8);bytecode[j+offset]=dict(op=opcode,dst=regs&15,src=regs>>4,off=off,imm=imm)
  for j,row in enumerate(rows):
   row=dict(row);row['section']=sec;row['B']+=offset;row['endB']=rows[j+1]['B']+offset if j+1<len(rows) else offset+len(code)//8
   is_generated=row['file'].endswith('trusted_arm64.bpf.c')
   source=lines if is_generated else subprocess.check_output(['git','show','aa16b20cc8:'+('kprog/arm64/arm64_sim_local_bpf.h' if row['file'].endswith('arm64_sim_local_bpf.h') else 'kprog/formal/c/VerifierLoopShaping.h')],cwd='/workspaces/repository',stdin=subprocess.DEVNULL,text=True).splitlines()
   row['matches']=bool(row['line']) and row['line']<=len(source) and source[row['line']-1].strip()==row['text'].strip()
   if row['matches'] and is_generated:
    k=bisect.bisect_right([p[0] for p in comments],row['line'])-1
    if k>=0:row['P']=comments[k][1];row['native']=comments[k][2]
   allrows.append(row)
 targets=['0x133c','0x1508','0x166c','0x17ec','0x1ae8','0x1bc8']
 selected={p:[r for r in allrows if r.get('P')==p] for p in targets};stop=next(r for r in allrows if r['B']<=22095<r['endB'])
 check=dict(records=len(allrows),nonzero=sum(bool(r['line']) for r in allrows),matches=sum(r['matches'] for r in allrows),line_zero=sum(not r['line'] for r in allrows));check['mismatching_files']=dict(__import__('collections').Counter(r['file'] for r in allrows if r['line'] and not r['matches']));assert check['matches']==check['nonzero'],check
 out=dict(source_commit='aa16b20cc85dd01d59865685080d5d5ba25441ab',B=str(B),sha256=hashlib.sha256(B.read_bytes()).hexdigest(),main_size=base,source_check=check,stop=stop,selected=selected,allrows=allrows)
 (R/'source-map.json').write_text(json.dumps(out,indent=2)+'\n');(R/'bytecode.json').write_text(json.dumps(bytecode)+'\n')
 print('BTF source check',check);print('stop', {k:stop.get(k) for k in ['B','endB','line','P','native']})
 for p,rs in selected.items():print(p,'B ranges',[(r['B'],r['endB']) for r in rs[:6]],'records',len(rs))
