from pathlib import Path
import json,struct,bisect,re,gzip
from elftools.elf.elffile import ELFFile
ROOT=Path('/workspaces/kprog-raw/copyhelper149/gen/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp')
ART=json.loads((ROOT/'artifacts.json').read_text())
source=gzip.open('/workspaces/kprog-raw/copyhelper150/diagnostic/reconstructed.bpf.c.gz','rt').read().splitlines()
with (ROOT/'trusted_x86.bpf.o').open('rb') as f:
 e=ELFFile(f); b=e.get_section_by_name('.BTF').data(); h=struct.unpack_from('<HBBIIIII',b); strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);p=h[3]+h[6];end=p+h[7];size=struct.unpack_from('<I',x,p)[0];p+=4;sections={}
 while p<end:
  name,num=struct.unpack_from('<II',x,p);p+=8;records=[]
  for _ in range(num):
   off,file,line,col=struct.unpack_from('<IIII',x,p);p+=size;records.append(dict(B=off//8,file=st(file),text=st(line),line=col>>10))
  sections[st(name)]=records
 main=next(s for s in sections if s!='.text');base=e.get_section_by_name(main).data_size//8
 offsets={name:[v['B'] for v in rows] for name,rows in sections.items()}
def mapb(n):
 sec='.text' if n>=base else main;idx=n-base if n>=base else n;rows=sections[sec];i=bisect.bisect_right(offsets[sec],idx)-1;r=dict(rows[max(i,0)]);r.update(B=n,section=sec)
 if r['file'].endswith('.c'):
  at=min(r['line'],len(source));r['P']=next((v.strip() for v in reversed(source[max(0,at-150):at]) if re.search(r'/\* 0x[0-9a-f]+:',v)),None)
 r['source_statement_matches']=(bool(source) and r['line']<=len(source) and source[r['line']-1].strip()==r['text'].strip())
 return r
if __name__=='__main__':
 import sys
 out={'source_commit':'986cdd419c7b3d1c03a59cfd46ad2abe04b64d7b','verify_commit':'986cdd419c7b3d1c03a59cfd46ad2abe04b64d7b','request':'post-fg2gAp','verdict':'refused','processed':16777217,'frame_bytes':512,'stop':mapb(67287),'neighbors':[mapb(i) for i in [67270,67280,67290,67300]]}
 Path('/workspaces/kprog-raw/copyhelper150/instruction-evidence.json').write_text(json.dumps(out,indent=2)+'\n')
 print('stop',json.dumps(out['stop']))
