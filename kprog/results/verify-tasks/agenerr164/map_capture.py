from pathlib import Path
import struct,json,gzip,re,collections,bisect
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/agenerr164');P=Path('/workspaces/kprog-raw/agenerr163/candidate/arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz/trusted_arm64.bpf.o')
with P.open('rb') as f:
 e=ELFFile(f); main_insns=e.get_section_by_name('kprobe/trusted').data_size//8; b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:];name=lambda o:strings[o:strings.index(b'\0',o)].decode(errors='replace');b=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',b);d=b[h[3]+h[6]:h[3]+h[6]+h[7]];size=struct.unpack_from('<I',d)[0];i=4;mapping={}
 while i<len(d):
  sec,n=struct.unpack_from('<II',d,i);i+=8;lines=[]
  for _ in range(n):
   off,fn,src,lc=struct.unpack_from('<IIII',d,i);i+=size;lines.append((off//8,name(fn),name(src),lc>>10))
  mapping[name(sec)]=lines
source=gzip.open(R/'candidate.c.gz','rt').read().splitlines()
def location(n):
 sec='kprobe/trusted' if n<main_insns else '.text';n0=n if n<main_insns else n-main_insns;lines=mapping[sec];k=bisect.bisect_right([v[0] for v in lines],n0)-1;off,fn,s,ln=lines[k];result=dict(B=n,section=sec,line=ln,text=s)
 if fn.endswith('.bpf.c'):
  c=source[max(0,ln-80):ln];comments=[v.strip() for v in c if '/* 0x' in v];result.update(P=comments[-1] if comments else None,context=source[max(0,ln-5):ln+2])
 return result

if __name__=='__main__':
 r=location(51793); (R/'first-refusal.json').write_text(json.dumps(r,indent=2)+'\n'); print('first-refusal', r['B'], r.get('P'), 'source line',r['line']); print('source',r['text'])
