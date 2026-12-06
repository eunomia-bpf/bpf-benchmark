from pathlib import Path
import struct,json,bisect,collections,re
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/xlsframe93/diagnostic')
B=Path('/workspaces/kprog-raw/xlsframe92/gen/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v/trusted_x86.bpf.o')
with B.open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);ss=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(n):return ss[n:ss.index(b'\0',n)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);p=h[3]+h[6];end=p+h[7];size=struct.unpack_from('<I',x,p)[0];p+=4;info={}
 while p<end:
  name,num=struct.unpack_from('<II',x,p);p+=8;rows=[]
  for i in range(num):
   off,fil,line,col=struct.unpack_from('<IIII',x,p);p+=size;rows.append(dict(B=off//8,file=st(fil),line=col>>10,source=st(line)))
  info[st(name)]=rows
 base=e.get_section_by_name('kprobe/trusted').data_size//8
 def mapb(n):
  sec='.text' if n>=base else 'kprobe/trusted';i=n-base if n>=base else n;rows=info[sec];indices=[r['B'] for r in rows];return dict(B=n,section=sec,source=rows[bisect.bisect_right(indices,i)-1])
 counts=collections.Counter();inst={};pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
 with (R/'full-state.log').open('rt',errors='replace') as src:
  for line in src:
   m=pat.match(line)
   if m:
    n=int(m[1]);counts[n]+=1;inst.setdefault(n,line.strip().split(';')[0].strip())
 top=counts.most_common(12);samples={n:[] for n,c in top};seen={n:set() for n,c in top}
 with (R/'full-state.log').open('rt',errors='replace') as src:
  for line in src:
   m=pat.match(line)
   if not m or int(m[1]) not in samples:continue
   n=int(m[1]);state=line.split(';',1)[1].strip() if ';' in line else ''
   if state and state not in seen[n] and len(seen[n])<80:seen[n].add(state);samples[n].append(state)
 report=dict(diagnostic_only=True,indexed_verdict_unchanged=True,request='post-LSEu4v',source_commit='06793ca298',captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),hotspots=[])
 for n,c in top:report['hotspots'].append(dict(**mapb(n),visits=c,instruction=inst[n],sample_states=samples[n]))
 (R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
 small=dict(report);small['hotspots']=[{k:v for k,v in row.items() if k!='sample_states'} for row in report['hotspots']]
 (R/'summary.json').write_text(json.dumps(small,indent=2)+'\n')
 print('captured visits',report['captured_instruction_visits'],'distinct',report['distinct_instructions'])
 for row in small['hotspots'][:6]:print('B'+str(row['B']),'visits',row['visits'],'line',row['source']['line'])
