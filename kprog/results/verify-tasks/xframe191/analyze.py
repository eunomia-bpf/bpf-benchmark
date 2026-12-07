import bisect,gzip,json,re,struct,collections
from pathlib import Path
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/xframe191');G=Path('/workspaces/kprog-raw/xframe190/gen/x86_kvm_corpus_20261201_164031_677736-post-0s9h2j');B=G/'trusted_x86.bpf.o'
with B.open('rb') as f:
 e=ELFFile(f);code=e.get_section_by_name('kprobe/trusted').data();b=e.get_section_by_name('.BTF').data();ext=e.get_section_by_name('.BTF.ext').data()
h=struct.unpack_from('<I',b,4)[0];so,sl=struct.unpack_from('<II',b,16);strings=b[h+so:h+so+sl]
def string(off):return strings[off:strings.index(b'\0',off)].decode(errors='replace')
h=struct.unpack_from('<I',ext,4)[0];lo,ll=struct.unpack_from('<II',ext,16);buf=ext[h+lo:h+lo+ll];size=struct.unpack_from('<I',buf)[0];pos=4;records=[]
while pos<len(buf):
 sec,count=struct.unpack_from('<II',buf,pos);pos+=8
 for _ in range(count):
  off,file,line,lc=struct.unpack_from('<IIII',buf,pos);pos+=size
  if string(sec)=='kprobe/trusted':records.append(dict(B=off//8,file=string(file),text=string(line),line=lc>>10))
records.sort(key=lambda r:r['B']);keys=[r['B'] for r in records]
def source(i):
 k=bisect.bisect_right(keys,i)-1
 return records[k] if k>=0 else None
def op(i):return struct.unpack_from('<BBhi',code,i*8)
log=gzip.open(next(Path('/workspaces/kprog-raw/xframe190/verdicts').glob('*.log.gz')),'rt').read().splitlines()
rows=[]
for n,line in enumerate(log):
 if re.match(r'31(?:1[89][0-9]|20[0-3]):',line):
  m=re.match(r'(\d+):',line);i=int(m[1]);rows.append(dict(B=i,op=op(i),source=source(i),checker=line))
(R/'refusal-evidence.json').write_text(json.dumps(rows,indent=2)+'\n')
for row in rows[-16:]:print(row['checker'][:350], 'source',row['source'])
