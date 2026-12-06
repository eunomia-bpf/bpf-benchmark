from pathlib import Path
import struct,bisect,re,json,hashlib,collections
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/aframe129')
obj=Path('/workspaces/kprog-raw/aframe127/gen-specialized/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY/trusted_arm64.bpf.o')
source=Path('/var/tmp/kprog-tmp/aframe129/post-TNNfTY.c').read_text().splitlines()
with obj.open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();head=struct.unpack_from('<HBBIIIIIII',x);p=head[3]+head[6];end=p+head[7];size=struct.unpack_from('<I',x,p)[0];p+=4;sections={}
 while p<end:
  name,num=struct.unpack_from('<II',x,p);p+=8;rows=[]
  for _ in range(num):
   off,file,line,col=struct.unpack_from('<IIII',x,p);p+=size;rows.append({'B':off//8,'file':st(file),'text':st(line),'line':col>>10})
  sections[st(name)]=rows
 main='kprobe/trusted';base=e.get_section_by_name(main).data_size//8
 bad=[];valid=0
 for rows in sections.values():
  for row in rows:
   if row['file'].endswith('trusted_arm64.bpf.c') and row['line']:
    at=row['line']-1
    if at>=len(source) or source[at].strip()!=row['text'].strip():bad.append({'line':row['line'],'B':row['B']})
    else:valid+=1
 # Mapping into reconstructed source is used only when all line texts agree.
 assert not bad,('source line mismatches',len(bad),bad[:3])
 (R/'mapping-validation.json').write_text(json.dumps({'matching_BTF_source_records':valid,'mismatches':0,'object_sha256':hashlib.sha256(obj.read_bytes()).hexdigest()},indent=2)+'\n')
 histogram=json.loads((R/'histogram.json').read_text()) if (R/'histogram.json').exists() else {'top':[]}
 wanted={v['B']:v for v in histogram['top']}
 wanted.setdefault(26400,{'B':26400});wanted.setdefault(25860,{'B':25860})
 out=[]
 for n,v in wanted.items():
  sec='.text' if n>=base else main;idx=n-base if n>=base else n;rows=sections[sec];q=bisect.bisect_right([a['B'] for a in rows],idx)-1;r=dict(rows[q]);r.update(B=n,source_B=r['B'],section=sec)
  if r['file'].endswith('trusted_arm64.bpf.c'):
   at=r['line'];r['P']=next((l.strip() for l in reversed(source[max(0,at-200):at]) if re.search(r'/\* 0x[0-9a-f]+:',l)),None)
  r['visits']=v.get('visits');r['instruction']=v.get('instruction');r['differing']=v.get('differing',{});out.append(r)
 (R/'instruction-evidence.json').write_text(json.dumps(out,indent=2)+'\n')
 print('validated BTF records',valid,'mapped indices',len(out))
 for r in out[:6]:print('B',r['B'],'visits',r['visits'],'P',r.get('P'))
