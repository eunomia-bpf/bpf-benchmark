from pathlib import Path
from elftools.elf.elffile import ELFFile
import struct,gzip,re,json,bisect
R=Path('/workspaces/kprog-raw/xframe114'); P=Path('/workspaces/kprog-raw/xframe112/gen/x86_kvm_corpus_20261201_164031_677736-post-0s9h2j/trusted_x86.bpf.o')
with P.open('rb') as f:
 e=ELFFile(f); b=e.get_section_by_name('.BTF').data(); ext=e.get_section_by_name('.BTF.ext').data();code=e.get_section_by_name('kprobe/trusted').data()
h=struct.unpack_from('<I',b,4)[0]; so,sl=struct.unpack_from('<II',b,16); strings=b[h+so:h+so+sl]
def string(off):return strings[off:strings.index(b'\0',off)].decode(errors='replace')
h=struct.unpack_from('<I',ext,4)[0];lo,ll=struct.unpack_from('<II',ext,16);buf=ext[h+lo:h+lo+ll];size=struct.unpack_from('<I',buf)[0];pos=4;records=[]
while pos<len(buf):
 sec,count=struct.unpack_from('<II',buf,pos);pos+=8
 for i in range(count):
  off,file,line,lc=struct.unpack_from('<IIII',buf,pos);pos+=size
  if string(sec)=='kprobe/trusted':records.append(dict(B=off//8,file=string(file),text=string(line),line=lc>>10))
records.sort(key=lambda x:x['B']); keys=[r['B'] for r in records]
seq=[]; last=None; ins=[]
log='/workspaces/kprog-raw/xframe112/verdicts/x86_kvm_corpus_20261201_164031_677736-post-0s9h2j.log.gz'
for line in gzip.open(log,'rt',errors='replace'):
 m=re.match(r'^(\d+):',line)
 if not m:continue
 n=int(m[1]);i=bisect.bisect_right(keys,n)-1
 if i<0:continue
 r=records[i]
 if (r['line'],r['text'])!=last:
  seq.append(dict(B=n,source=r,log=line.strip()));last=(r['line'],r['text'])
 ins.append(dict(B=n,source_line=r['line'],log=line.strip()))
(R/'retained-source-trace.json').write_text(json.dumps(seq,indent=2)+'\n')
(R/'retained-instruction-trace.json').write_text(json.dumps(ins,indent=2)+'\n')
(R/'btf-source-records.json').write_text(json.dumps(records,indent=2)+'\n')
interesting=[r for r in seq if 'ret_addr' in r['source']['text'] or 'X86_SIM_X86_CALL' in r['source']['text'] or 'STACK_SP()' in r['source']['text']]
for r in interesting[-20:]:print(r['B'],r['source']['line'],r['source']['text'].strip())
print('trace groups',len(seq),'instructions',len(ins))
