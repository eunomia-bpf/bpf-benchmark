from pathlib import Path
from elftools.elf.elffile import ELFFile
import bisect,gzip,json,re,struct
R=Path('/workspaces/kprog-raw/xtetlimit34/reuse'); key='x86_kvm_corpus_20261201_164031_677736-post-13aOPX';source=(Path('/workspaces/kprog-raw/xtetlimit34/trusted_x86.bpf.c')).read_text().splitlines();offsets=[];offset=None
for line in source:
 m=re.search(r'/\* (0x[0-9a-f]+):',line)
 if m:offset=m[1]
 offsets.append(offset)
with (R/'gen'/key/'trusted_x86.bpf.o').open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);p=h[3]+h[6];end=p+h[7];size=struct.unpack_from('<I',x,p)[0];p+=4;sections={}
 while p<end:
  name,num=struct.unpack_from('<II',x,p);p+=8;records=[]
  for _ in range(num):
   off,file,line,col=struct.unpack_from('<IIII',x,p);p+=size;ln=col>>10
   records.append(dict(B=off//8,file=st(file),text=st(line),line=ln,P=offsets[min(ln,len(offsets))-1] if st(file).endswith('.c') and ln else None))
  sections[st(name)]=records
 rows=sections['kprobe/trusted'];mapping=[]
 for n in [43027,43028,43029]:
  i=bisect.bisect_right([v['B'] for v in rows],n)-1;mapping.append(dict(rows[max(i,0)],B=n))
 with gzip.open(R/'load'/(key+'.log.gz'),'rt',errors='replace') as f:
  window=[line.strip() for line in f if re.match(r'4302[789]:',line) or 'invalid write to stack' in line or line.startswith('processed ')]
 result=dict(source_commit=(R/'source-commit.txt').read_text().strip(),request='post-13aOPX',status='refused',first_refusal_instruction=43028,processed=16777217,reason='BPF program is too large. Processed 16777217 insn',mapping=mapping,refusal_window=window)
 (R/'instruction-evidence.json').write_text(json.dumps(result,indent=2));print(json.dumps({'mapping':mapping,'reason':result['reason']})[:1700])
