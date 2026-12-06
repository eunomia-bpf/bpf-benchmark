from pathlib import Path
from elftools.elf.elffile import ELFFile
import struct,gzip,re,json,bisect
R=Path('/workspaces/kprog-raw/xtetlimit137'); R.mkdir(exist_ok=True); P=Path('/workspaces/kprog-raw/xtetlimit137/candidate-gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX/trusted_x86.bpf.o')
with P.open('rb') as f:
 e=ELFFile(f); b=e.get_section_by_name('.BTF').data(); ext=e.get_section_by_name('.BTF.ext').data();code=e.get_section_by_name('kprobe/trusted').data(); base=len(code)//8
h=struct.unpack_from('<I',b,4)[0]; so,sl=struct.unpack_from('<II',b,16); strings=b[h+so:h+so+sl]
def string(off):return strings[off:strings.index(b'\0',off)].decode(errors='replace')
h=struct.unpack_from('<I',ext,4)[0];lo,ll=struct.unpack_from('<II',ext,16);buf=ext[h+lo:h+lo+ll];size=struct.unpack_from('<I',buf)[0];pos=4;records=[]
while pos<len(buf):
 sec,count=struct.unpack_from('<II',buf,pos);pos+=8
 for i in range(count):
  off,file,line,lc=struct.unpack_from('<IIII',buf,pos);pos+=size
  if string(sec) in ('kprobe/trusted','.text'):records.append(dict(B=off//8+(base if string(sec)=='.text' else 0),section=string(sec),file=string(file),text=string(line),line=lc>>10))
records.sort(key=lambda x:x['B']); keys=[r['B'] for r in records]
(R/'btf-source-records.json').write_text(json.dumps(records))


log=next((R/'candidate-load-post-13aOPX').glob('*.log.gz'))
text=gzip.open(log,'rt',errors='replace').read()
last=re.findall(r'^(\d+): \(',text,re.M)
refusal=int(last[-1])
r=records[bisect.bisect_right(keys,refusal)-1]
out=dict(B=refusal,source_record=r)
f=Path(r['file'])
if f.exists():
 lines=f.read_text().splitlines();out['source_context']=lines[max(0,r['line']-24):r['line']+1]
for q in reversed(records[:bisect.bisect_right(keys,refusal)]):
 if '0x' in q['text'] and ('/*' in q['text'] or 'x86_l_' in q['text']):out['preceding_native_record']=q;break
(R/'instruction-evidence.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k!='source_context'})[:1500])
