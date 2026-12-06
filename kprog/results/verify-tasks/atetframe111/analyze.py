from pathlib import Path
import struct,json,re,gzip,hashlib
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/atetframe111');key='arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ';B=R/'gen'/key/'trusted_arm64.bpf.o'
with B.open('rb') as f:
 e=ELFFile(f);frames={};excess=[]
 for sec in e.iter_sections():
  if not int(sec['sh_flags'])&4:continue
  offsets=[]
  for n in range(0,len(sec.data()),8):
   op,regs,off,imm=struct.unpack_from('<BBhi',sec.data(),n)
   if ((op&7 in (2,3) and regs&15==10) or (op&7==1 and regs>>4==10)):
    offsets.append(off)
    if off < -512:excess.append(dict(section=sec.name,B=n//8,offset=off))
  frames[sec.name]=dict(deepest_direct_access=min(offsets,default=0))
 (R/'emitted-frame.json').write_text(json.dumps(dict(sections=frames,below_fp512=excess),indent=2)+'\n')
 records=json.loads((R/'load-results.json').read_text()) if (R/'load-results.json').exists() else []
 if records and records[0]['status']=='refused':
  log=gzip.open(records[0]['log'],'rt',errors='replace').read();m=re.search(r'\t(?:refused)\tB(\d+)',(R/'vlog.txt').read_text());target=int(m[1]) if m else None
  if target is not None:
   btf=e.get_section_by_name('.BTF').data();ext=e.get_section_by_name('.BTF.ext').data();hlen=struct.unpack_from('<I',btf,4)[0];so,sl=struct.unpack_from('<II',btf,16);strings=btf[hlen+so:hlen+so+sl]
   def string(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
   eh=struct.unpack_from('<I',ext,4)[0];lo,ll=struct.unpack_from('<II',ext,16);p=eh+lo;end=p+ll;rs=struct.unpack_from('<I',ext,p)[0];p+=4;near=[]
   while p<end:
    sec,count=struct.unpack_from('<II',ext,p);p+=8
    for _ in range(count):
     insn,file,line,lc=struct.unpack_from('<IIII',ext,p);p+=rs
     if string(sec)=='kprobe/trusted' and insn//8<=target:near.append(dict(B=insn//8,file=string(file),line=lc>>10,statement=string(line)))
   record=max(near,key=lambda x:x['B']) if near else None;native_label=None
   if record and Path(record['file']).exists():
    for line in Path(record['file']).read_text().splitlines()[:record['line']]:
     if line.startswith('arm64_l_') and line.endswith(':'):native_label=line
   (R/'instruction-evidence.json').write_text(json.dumps(dict(request=key,source_commit=records[0]['source_commit'],B=target,line_record=record,native_label=native_label,summary=(R/'vlog.txt').read_text()),indent=2)+'\n')
old=Path('/workspaces/kprog-raw/atetframe108/gen')/key/'trusted_arm64.proof.o';new=B.with_name('trusted_arm64.proof.o')
(R/'native-proof-identity.json').write_text(json.dumps(dict(old_sha256=hashlib.sha256(old.read_bytes()).hexdigest(),new_sha256=hashlib.sha256(new.read_bytes()).hexdigest(),same=old.read_bytes()==new.read_bytes()),indent=2)+'\n')
print('Recorded emitted frame, source identity and available first-refusal mapping.')
