from pathlib import Path
from elftools.elf.elffile import ELFFile
import bisect,collections,gzip,hashlib,json,re,struct
R=Path('/workspaces/kprog-raw/xframe111/diagnostic')
OLD=Path('/workspaces/kprog-raw/xframe108/gen/x86_kvm_corpus_20261201_164031_677736-post-0s9h2j/trusted_x86.bpf.o')
NEW=Path('/workspaces/kprog-raw/xframe109/gen/x86_kvm_corpus_20261201_164031_677736-post-0s9h2j/trusted_x86.bpf.o')
LOG=R/'full-state.log'
def mappings(obj):
 with obj.open('rb') as f:
  e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);ss=b[h[3]+h[6]:h[3]+h[6]+h[7]]
  def st(i):return ss[i:ss.index(b'\0',i)].decode(errors='replace')
  x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);a=h[3]+h[6];end=a+h[7];size=struct.unpack_from('<I',x,a)[0];a+=4;sections={}
  while a<end:
   n,num=struct.unpack_from('<II',x,a);a+=8;rows=[]
   for _ in range(num):
    off,fi,li,co=struct.unpack_from('<IIII',x,a);a+=size;rows.append(dict(index=off//8,text=st(li),file=st(fi),line=co>>10))
   name=st(n);sections[name]=(rows,len(e.get_section_by_name(name).data())//8)
  main=next(k for k in sections if k!='.text');base=sections[main][1]
 def resolve(n):
  sec='.text' if n>=base else main;rows,slots=sections[sec];bias=base if sec=='.text' else 0;i=bisect.bisect_right([r['index'] for r in rows],n-bias)-1
  if i<0:return dict(B=n,section=sec,text='',line=0,start_B=n,stop_B=n+1)
  return dict(rows[i],B=n,section=sec,start_B=rows[i]['index']+bias,stop_B=(rows[i+1]['index'] if i+1<len(rows) else slots)+bias)
 return resolve
OBJ=NEW
counts=collections.Counter();inst={};states=collections.defaultdict(collections.Counter)
pat=re.compile(r'^(\d+): \(([0-9a-f]{2})\) (.*)')
with LOG.open('rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if not m:continue
  n=int(m[1]);counts[n]+=1;inst.setdefault(n,line.split(';')[0].strip())
  if 154300<=n<=154360:
   state=line.split(';',1)[1].strip() if ';' in line else ''
   if len(states[n])<120 or state in states[n]:states[n][state]+=1
base_resolve=mappings(OBJ)
rendered=json.loads((R.parent/'source-map-lines.json').read_text())
def resolve(n):
 row=base_resolve(n);idx=row['line']-5
 if 0<=idx<len(rendered) and rendered[idx]['text'].strip()==row['text'].strip():
  row.update(P=hex(rendered[idx]['P']) if rendered[idx]['P'] is not None else None,rendered_line=idx+1,mapping='BTF source line minus 4; exact source text match')
 return row
groups=collections.Counter();rows={}
for n,c in counts.items():
 row=resolve(n);key=(row['section'],row['start_B'],row['stop_B']);groups[key]+=c;rows[key]=row
report=dict(request='post-0s9h2j',source_commit='1fedff088d37f96383e694c7ae533b759b6979f4',B_digest='49c36c92473b63b9379cd08ae298aa633f8b850c0f36874e3ad5258c116a3454',diagnostic_only=True,indexed_verdict_unchanged=True,captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),source_regions=[dict(rows[k],visits=c) for k,c in groups.most_common(16)],hotspots=[dict(resolve(n),visits=c,instruction=inst[n]) for n,c in counts.most_common(20)],selected_states={str(n):dict(c) for n,c in states.items()},sampling_scope='Trailing 1 GiB diagnostic capture; visits are captured records, not complete execution counts.')
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
print('captured visits',report['captured_instruction_visits'],'distinct',report['distinct_instructions'])
for row in report['source_regions'][:8]:print('B',row['start_B'],row['stop_B'],'visits',row['visits'],'source line',row['line'])
