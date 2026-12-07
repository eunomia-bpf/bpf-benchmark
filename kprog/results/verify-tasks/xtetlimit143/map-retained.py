import json,struct,re,hashlib
from pathlib import Path
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/xtetlimit143');key='x86_kvm_corpus_20261201_164031_677736-post-13aOPX';G=Path('/workspaces/kprog-raw/xtetlimit142/candidate-gen')/key;C=Path('/var/tmp/kprog-tmp/xtetlimit143/trusted_x86.bpf.c')
lines=C.read_text().splitlines();site={};last=None
for n,line in enumerate(lines,1):
 m=re.match(r'x86_l_([0-9a-f]+):',line) or re.search(r'/\* 0x([0-9a-f]+):',line)
 if m:last='0x'+m[1]
 if last:site[n]=last
B=G/'trusted_x86.bpf.o';records=[]
with B.open('rb') as f:
 elf=ELFFile(f);btf=elf.get_section_by_name('.BTF').data();ext=elf.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIII',btf);strings=btf[h[3]+h[6]:h[3]+h[6]+h[7]]
 def string(off):return strings[off:strings.index(b'\0',off)].decode()
 e=struct.unpack_from('<HBBIIIIIII',ext);pos=e[3]+e[6];end=pos+e[7];size=struct.unpack_from('<I',ext,pos)[0];pos+=4
 while pos<end:
  sec,count=struct.unpack_from('<II',ext,pos);pos+=8;section=string(sec)
  for _ in range(count):
   offset,file,source,col=struct.unpack_from('<IIII',ext,pos);pos+=size
   if section!='kprobe/trusted':continue
   n=col>>10;text=string(source);path=string(file);row=dict(B=offset//8,file=path,line=n,text=text)
   if path.endswith('trusted_x86.bpf.c') and 0<n<=len(lines) and lines[n-1]==text:
    row['exact_line_text_match']=True
    if n in site:row['P']=site[n]
   records.append(row)
mapping=dict(request='post-13aOPX',source_commit='0b281a7ac0',B_sha256=hashlib.sha256(B.read_bytes()).hexdigest(),B_to_P=records,native=json.loads(Path('/workspaces/kprog-raw/xtetlimit140/native-btf-map.json').read_text())['native'])
(R/'native-btf-map.json').write_text(json.dumps(mapping,indent=2)+'\n')
heads={p:min(r['B'] for r in records if r.get('P')==p) for p in ['0x1cf5','0x1d1f','0x1d41','0x20b8']}
(R/'candidate-head-B.json').write_text(json.dumps(heads,indent=2)+'\n')
print('mapped_records',sum('P' in r for r in records),'heads',heads)
