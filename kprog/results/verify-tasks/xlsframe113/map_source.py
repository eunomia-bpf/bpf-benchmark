from pathlib import Path
from elftools.elf.elffile import ELFFile
import struct,json,bisect,gzip,re,hashlib
R=Path('/workspaces/kprog-raw/xlsframe113');O=Path('/workspaces/kprog-raw/xlsframe112/gen/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v');B=O/'trusted_x86.bpf.o';src=Path('/var/tmp/kprog-tmp/xlsframe113/candidate.c').read_text().splitlines()
with B.open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
 b=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',b);pos=h[3]+h[6];end=pos+h[7];size=struct.unpack_from('<I',b,pos)[0];pos+=4;sections={}
 while pos<end:
  sec,n=struct.unpack_from('<II',b,pos);pos+=8;rows=[]
  for _ in range(n):
   off,file,line,lc=struct.unpack_from('<IIII',b,pos);pos+=size;rows.append(dict(B=off//8,file=st(file),text=st(line),line=lc>>10))
  sections[st(sec)]=rows
 main='kprobe/trusted';base=e.get_section_by_name(main).data_size//8
labels={};native=None
for i,l in enumerate(src,1):
 m=re.search(r'/\* (0x[0-9a-f]+): (.*?) \*/',l)
 if m:native=dict(P=m[1],native=m[2])
 labels[i]=native
rows=[];matched=mismatch=0;relocated=0
text_lines={}
for i,l in enumerate(src,1):text_lines.setdefault(l.strip(),[]).append(i)
for sec,entries in sections.items():
 for r in entries:
  if sec=='.text':r['B']+=base
  if r['file'].endswith('/trusted_x86.bpf.c'):
   i=r['line'];same=0<i<=len(src) and src[i-1].strip()==r['text'].strip();r['source_line_matches']=same
   if same:
    matched+=1;r.update(labels[i] or {})
   else:
    choices=[j for j in text_lines.get(r['text'].strip(),[]) if abs(j-i)<=32]
    origins={json.dumps(labels[j],sort_keys=True) for j in choices}
    if choices and len(origins)==1:
     j=min(choices,key=lambda j:abs(j-i));r.update(labels[j] or {});r['reconstructed_line']=j;r['source_text_matches_nearby']=True;relocated+=1
    else:mismatch+=1
  rows.append(r)
rows.sort(key=lambda r:r['B']);report=dict(source_commit='e006bfb48db4c63c38a8ff28618195e61d31791e',native_sha256=json.loads((O/'artifacts.json').read_text())['native_sha256'],B_sha256=hashlib.sha256(B.read_bytes()).hexdigest(),generated_source_BTF_rows_matched=matched,generated_source_BTF_rows_relocated=relocated,generated_source_BTF_rows_mismatched=mismatch,rows=rows)
with gzip.open(R/'btf-native-map.json.gz','wt') as f:json.dump(report,f)
stop=373696;indices=[r['B'] for r in rows];s=rows[bisect.bisect_right(indices,stop)-1];lines=[]
with gzip.open('/workspaces/kprog-raw/xlsframe112/verdicts/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v.log.gz','rt',errors='replace') as f:
 for l in f:
  if l.startswith(str(stop)+':'):lines.append(l.strip().split(';')[0])
evidence=dict(request='post-LSEu4v',source_commit=report['source_commit'],B_sha256=report['B_sha256'],verdict='refused',processed=16777217,frame=472,rounded_chain=480,stop_B=stop,site=s,instruction=lines[-1:] or [],source_mapping='Exact BTF text at recorded line or within 32 lines with one native origin; nearest preceding native label; unmatched rows stay unmapped',generated_source_BTF_rows_matched=matched,generated_source_BTF_rows_relocated=relocated,generated_source_BTF_rows_mismatched=mismatch)
(R/'instruction-evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
print(json.dumps({k:v for k,v in evidence.items() if k not in ['site','instruction']}));print('Stop site:',json.dumps(s));print('Instruction:',lines[-1:])
