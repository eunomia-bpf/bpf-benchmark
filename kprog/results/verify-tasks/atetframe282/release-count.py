from pathlib import Path
import bisect, collections, gzip, json, re, struct
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/atetframe282')
B=R/'gen/arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ/trusted_arm64.bpf.o'
with B.open('rb') as f:
 e=ELFFile(f);code=e.get_section_by_name('kprobe/trusted').data()
 b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b)
 strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x)
 pos=h[3]+h[6];end=pos+h[7];size=struct.unpack_from('<I',x,pos)[0];pos+=4;rows=[]
 while pos<end:
  name,num=struct.unpack_from('<II',x,pos);pos+=8
  for _ in range(num):
   off,file,line,col=struct.unpack_from('<IIII',x,pos);pos+=size
   if st(name)=='kprobe/trusted':rows.append((off//8,st(file),col>>10,st(line)))
source=next(Path(row[1]) for row in rows if row[1].endswith('trusted_arm64.bpf.c'))
lines=source.read_text().splitlines();start=lines.index('arm64_l_1900:')+1
end=next(i+1 for i in range(start,len(lines)) if re.fullmatch(r'arm64_l_[0-9a-f]+:',lines[i]))
locs=[r[0] for r in rows];region=[];stores=[]
for i in range(len(code)//8):
 row=rows[bisect.bisect_right(locs,i)-1]
 if row[1]!=str(source) or not start<=row[2]<end:continue
 region.append(i);op,regs,off,imm=struct.unpack_from('<BBhi',code,i*8)
 if op==0x73 and off==11:stores.append(i)
assert region,'P0x1900 instruction mapping absent'
pat=re.compile(r'^(\d+):');tok=re.compile(r'\b(R\d+(?:_w)?|fp-\d+)=')
state={};visits=collections.Counter();snapshots={i:collections.Counter() for i in stores};forms={i:collections.defaultdict(collections.Counter) for i in stores}
full=R/'results/atetframe282-001/full-state.log.gz'
with gzip.open(full,'rt',errors='replace') as f:
 for line in f:
  if line.startswith('mark_precise:'):continue
  match=pat.match(line)
  if line.startswith('from '):state={};s=line.split(':',1)[1]
  elif match:s=line.split(';',1)[1] if ';' in line and '(' in line.split(':',1)[1][:8] else line.split(':',1)[1]
  else:continue
  ms=list(tok.finditer(s))
  for k,m in enumerate(ms):state[m[1].removesuffix('_w')]=s[m.end():ms[k+1].start() if k+1<len(ms) else len(s)].strip()
  if match:
   i=int(match[1]);visits[i]+=1
   if i in snapshots:
    snapshots[i][tuple(sorted(state.items()))]+=1
    for k,v in state.items():forms[i][k][v]+=1
out=dict(native_pc='0x1900',source=str(source),source_lines=[start,end],B_region=[min(region),max(region)],capture='Retained rotating capture; visits and reconstructed states describe captured records.',release_stores={str(i):dict(visits=visits[i],distinct_reconstructed_states=len(snapshots[i]),form_counts={k:len(v) for k,v in forms[i].items()}) for i in stores},region_visits=sum(visits[i] for i in region))
(R/'release-count.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,sort_keys=True))
