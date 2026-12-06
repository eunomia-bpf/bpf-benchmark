from pathlib import Path
from elftools.elf.elffile import ELFFile
import bisect,json,struct,subprocess
R=Path('/workspaces/kprog-raw/aframe126')
G=Path('/workspaces/kprog-raw/aframe125/gen-specialized/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY')
with (G/'trusted_arm64.bpf.o').open('rb') as f:
 e=ELFFile(f); b=e.get_section_by_name('.BTF').data(); x=e.get_section_by_name('.BTF.ext').data()
 h=struct.unpack_from('<HBBIIIII',b); strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def string(off): return strings[off:strings.index(b'\0',off)].decode(errors='replace')
 eh=struct.unpack_from('<HBBIIIIIII',x); pos=eh[3]+eh[6]; end=pos+eh[7]; size=struct.unpack_from('<I',x,pos)[0];pos+=4; maps=[]
 while pos<end:
  sec,n=struct.unpack_from('<II',x,pos);pos+=8
  for _ in range(n):
   insn,file,line,lc=struct.unpack_from('<IIII',x,pos);pos+=size
   if string(sec)=='kprobe/trusted': maps.append({'B':insn//8,'file':string(file),'text':string(line),'line':lc>>10,'column':lc&1023})
 maps.sort(key=lambda i:i['B']); stop=26400; index=bisect.bisect_right([m['B'] for m in maps],stop)-1
 near=maps[max(0,index-3):index+4]
 (R/'source-map.json').write_text(json.dumps(maps,indent=2)+'\n')
 (R/'stopping-map.json').write_text(json.dumps(near,indent=2)+'\n')
 for m in near: print(json.dumps({k:v for k,v in m.items() if k!='file'}))
src=Path(json.loads((G/'artifacts.json').read_text())['simulator_source'])
print('generated source exists:',src.exists())
if src.exists():
 lines=src.read_text().splitlines(); target=maps[index]['line']
 (R/'source-excerpt.txt').write_text('\n'.join(f'{i+1}: {lines[i]}' for i in range(max(0,target-14),min(len(lines),target+8)))+'\n')
 print('source excerpt saved',target)
r=subprocess.run(['aarch64-linux-gnu-objdump','-d',str(G/'trusted_arm64.proof.o')],capture_output=True,text=True,check=True,stdin=subprocess.DEVNULL)
(R/'native-disassembly.txt').write_text(r.stdout)
