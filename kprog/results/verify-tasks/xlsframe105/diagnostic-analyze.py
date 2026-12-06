from pathlib import Path
import collections,re,json,struct,bisect
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/xlsframe105/diagnostic')
B=Path('/workspaces/kprog-raw/xlsframe104/gen/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v/trusted_x86.bpf.o')
with B.open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
 b=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',b);pos=h[3]+h[6];end=pos+h[7];size=struct.unpack_from('<I',b,pos)[0];pos+=4;sections={}
 while pos<end:
  sec,n=struct.unpack_from('<II',b,pos);pos+=8;rows=[]
  for _ in range(n):
   off,file,line,lc=struct.unpack_from('<IIII',b,pos);pos+=size;rows.append(dict(B=off//8,file=st(file),text=st(line),line=lc>>10))
  sections[st(sec)]=rows
 main=next(s for s in sections if s!='.text');base=e.get_section_by_name(main).data_size//8
source=Path('/var/tmp/kprog-tmp/xlsframe105/candidate.c').read_text().splitlines()
def native_mapping(r):
 if not r.get('file','').endswith('/trusted_x86.bpf.c') or r.get('line',0)<=0:return {}
 at=r['line']-1
 if at>=len(source) or source[at]!=r['text']:return dict(mapping='source-line mismatch')
 for j in range(at,max(-1,at-150),-1):
  m=re.search(r'/\* (0x[0-9a-f]+): (.*?) \*/',source[j])
  if m:return dict(P=m[1],native=m[2],mapping='matching statement and nearest native label')
 return {}
counts=collections.Counter();examples={};pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
p=R/'full-state.log'
with p.open('rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if m:
   n=int(m[1]);counts[n]+=1;examples.setdefault(n,line.strip())
report=dict(diagnostic_only=True,indexed_verdict_unchanged=True,request='post-LSEu4v',source_commit='66ab8949cccc66107a51afd11b54959ec195cae8',log_bytes=p.stat().st_size,captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),hotspots=[])
for n,c in counts.most_common(20):
 sec='.text' if n>=base else main;idx=n-base if n>=base else n;rows=sections[sec];at=bisect.bisect_right([r['B'] for r in rows],idx)-1
 mapping=dict(rows[at]) if at>=0 else {};mapping['B']=n;mapping.update(native_mapping(mapping))
 report['hotspots'].append(dict(**mapping,visits=c,example=examples[n]))
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='hotspots'}))
for h in report['hotspots'][:6]:print(json.dumps({k:v for k,v in h.items() if k not in ['file','example']}))
