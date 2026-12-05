from pathlib import Path
from elftools.elf.elffile import ELFFile
from collections import Counter
import bisect,gzip,json,re,struct
raw=Path('/workspaces/kprog-raw/copyhelper84'); obj=Path('/workspaces/kprog-raw/copyhelper81/gen-x86/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp/trusted_x86.bpf.o')
source=Path('/var/tmp/kprog-tmp/copyhelper83/source.c').read_text().splitlines();near=[];last=None
for line in source:
 m=re.search(r'/\* (0x[0-9a-f]+):',line)
 if m:last=m[1]
 near.append(last)
with obj.open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);p=h[3]+h[6];end=p+h[7];size=struct.unpack_from('<I',x,p)[0];p+=4;sections={}
 while p<end:
  name,num=struct.unpack_from('<II',x,p);p+=8;rows=[]
  for _ in range(num):
   off,file,line,col=struct.unpack_from('<IIII',x,p);p+=size;rows.append(dict(B=off//8,file=st(file),text=st(line),line=col>>10))
  sections[st(name)]=rows
 main=next(s for s in sections if s!='.text');base=e.get_section_by_name(main).data_size//8
cache={}
def mapping(n):
 if n in cache:return cache[n]
 sec='.text' if n>=base else main;idx=n-base if n>=base else n;rows=sections[sec];keys=[v['B'] for v in rows];at=bisect.bisect_right(keys,idx)-1
 if at<0:return None
 r=dict(rows[at]);r['B']=n;r['section']=sec;r['source_text_matches']=False
 if r['file'].endswith('.c') and 0<r['line']<=len(source):
  r['source_text_matches']=source[r['line']-1]==r['text'];r['P']=near[r['line']-1]
 cache[n]=r;return r
counts=Counter();pat=re.compile(r'^(\d+): \([a-f0-9]{2}\)')
with gzip.open('/workspaces/kprog-raw/copyhelper83/diagnostic/full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if m:counts[int(m[1])]+=1
wanted={hex(n) for n in [0x458b,0x458d,0x4591,0x4595,0x4598,0x459b,0x459e,0x45a0,0x45a2,0x4617,0x4619,0x461c,0x462a,0x462e,0x463b,0x463d,0x4641]}
groups={}
for n,count in counts.items():
 r=mapping(n)
 if r and r.get('P') in wanted and r['source_text_matches']:
  key=r['P'];g=groups.setdefault(key,dict(min_B=n,max_B=n,distinct_B=0,captured_visits=0,max_visits_per_B=0,example_line=r['line'],example_text=r['text']));g['min_B']=min(g['min_B'],n);g['max_B']=max(g['max_B'],n);g['distinct_B']+=1;g['captured_visits']+=count;g['max_visits_per_B']=max(g['max_visits_per_B'],count)
out=dict(object=str(obj),source='/var/tmp/kprog-tmp/copyhelper83/source.c',mapping='BTF debug text checked against reconstructed source; P is its preceding native instruction comment',groups=groups)
(raw/'loop-evidence.json').write_text(json.dumps(out,indent=2)+'\n')
for p,g in sorted(groups.items()):print(p,'B range',g['min_B'],g['max_B'],'distinct',g['distinct_B'],'visits',g['captured_visits'],'max/B',g['max_visits_per_B'])
