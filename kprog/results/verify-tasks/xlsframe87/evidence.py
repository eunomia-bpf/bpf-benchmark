from pathlib import Path
import gzip,json,re,struct,hashlib
from elftools.elf.elffile import ELFFile
root=Path('/workspaces/kprog-raw/xlsframe87');old=Path('/workspaces/kprog-raw/xlsframe86')
log=old/'verdicts/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v.log.gz'
lines=gzip.open(log,'rt').readlines();j=next(i for i,l in enumerate(lines) if 'math between' in l)
selected=[]
for l in lines[:j+1]:
 m=re.match(r'^(\d+):',l)
 if m and int(m[1]) in [83244,83570,85809,85812,86112,86113,86114,86115,86116,86117]:selected.append(l.strip())
binary=old/'gen-v3/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v/trusted_x86.bpf.o'
with binary.open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIII',b);ss=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def string(off):return ss[off:ss.find(b'\x00',off)].decode(errors='replace')
 h=struct.unpack_from('<HBBIIIIIII',x);pos=h[3]+h[6];end=pos+h[7];size=struct.unpack_from('<I',x,pos)[0];pos+=4;btf=[]
 while pos<end:
  sec,n=struct.unpack_from('<II',x,pos);pos+=8
  for i in range(n):
   off,fn,ln,lc=struct.unpack_from('<IIII',x,pos);pos+=size
   if string(sec)=='kprobe/trusted' and off//8 in [85812,86112,86114]:btf.append(dict(B=off//8,line=lc>>10,source=string(ln)))
source=Path('/var/tmp/kprog-tmp/xlsframe87/trusted_x86.bpf.c').read_text().splitlines()
evidence=dict(request='post-LSEu4v',application='tracee',source_commit='e9cb255977ad62b8d76bf98b9105419dc458d613',binary=str(binary),sha256=hashlib.sha256(binary.read_bytes()).hexdigest(),verdict='refused',first_refusal=86117,processed=4948,P='0x8f8',instruction='movzx eax,BYTE PTR [rax+0x40]',btf=btf,source_context=[dict(line=i+1,text=source[i]) for i in range(2251,2256)],checker_evidence=selected,measured_cause='B83570 stores a zero tag into scalar-array offset 32. After bpf_probe_read_kernel, B85812 reloads that tag as an unconstrained u32. B86113 masks the low byte and B86114 can reach STACK tag 4, while R6 is an unbounded recovered scalar. The local discriminator analysis stops at CFG boundaries; preserving cross-block discriminator snapshots keeps the stored tag facts on the private frame.',frame=json.loads((old/'frames.log').read_text()),boundary='The indexed refusal remains attached to this B. No conclusion about a genuine P semantic defect is established by this diagnostic.')
(root/'instruction-evidence.json').write_text(json.dumps(evidence,indent=2)+'\n');print('Mapped B86117 to P0x8f8; measured scalar tag loss across CFG edges')
