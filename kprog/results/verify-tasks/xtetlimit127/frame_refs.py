import bisect,json,struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/xtetlimit127')
P=Path('/workspaces/kprog-raw/xtetlimit127')/'gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX/trusted_x86.bpf.o'
if not P.exists(): P=next(P.parent.glob('attempt-*/trusted_x86.bpf.o'))
with P.open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIII',b);st=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def string(n):return st[n:st.index(0,n)].decode()
 hdr=struct.unpack_from('<HBBIIIIIII',x);start=hdr[3]+hdr[6];limit=start+hdr[7];size,=struct.unpack_from('<I',x,start);pos=start+4;records=[]
 while pos<limit:
  sec,n=struct.unpack_from('<II',x,pos);pos+=8
  for i in range(n):
   off,fn,line,lc=struct.unpack_from('<IIII',x,pos);pos+=size
   if string(sec)=='kprobe/trusted':records.append((off//8,string(fn),lc>>10,string(line)))
 code=e.get_section_by_name('kprobe/trusted').data();keys=[r[0] for r in records];deep=[]
 for n,(op,ds,off,imm) in enumerate(struct.iter_unpack('<BBhi',code)):
  dst,src=ds&15,ds>>4
  if off<=-512 and ((op&7==1 and src==10) or (op&7 in (2,3) and dst==10)):
   r=records[max(0,bisect.bisect_right(keys,n)-1)];deep.append(dict(B=n,offset=off,opcode=op,source_file=r[1],line=r[2],source=r[3]))
(R/'deep-frame-references.json').write_text(json.dumps(deep,indent=2)+'\n')
print('deep frame references',len(deep))
for r in deep[:7]: print(r['B'],r['offset'],r['source'][:130])
