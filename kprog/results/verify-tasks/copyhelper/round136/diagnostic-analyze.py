import bisect, collections, gzip, json, re, struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
R=Path(__file__).parent
identity=json.loads((R/'identity.json').read_text())
with open(identity['object'],'rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def string(n):return strings[n:strings.index(b'\0',n)].decode(errors='replace')
 ext=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',ext);pos=h[3]+h[6];end=pos+h[7];size=struct.unpack_from('<I',ext,pos)[0];pos+=4;rows=[]
 while pos<end:
  name,n=struct.unpack_from('<II',ext,pos);pos+=8
  for _ in range(n):
   off,file,text,line=struct.unpack_from('<IIII',ext,pos);pos+=size
   if string(name)=='kprobe/trusted':rows.append(dict(B=off//8,text=string(text),source_line=line>>10))
positions=[x['B'] for x in rows]
def mapping(b):return rows[max(0,bisect.bisect_right(positions,b)-1)]
counts=collections.Counter();samples={};insns={};pat=re.compile(r'^(\d+): \([a-f0-9]{2}\) (.*)')
with (R/'full-state.log').open(errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if not m:continue
  b=int(m[1]);counts[b]+=1;insns.setdefault(b,m[2].split(';')[0].strip())
  if ';' in line and b not in samples:samples[b]=line.split(';',1)[1].strip()[:800]
report=dict(identity=identity,captured_records=sum(counts.values()),distinct_instructions=len(counts),scope='Visit counts describe records in the rotating capture, without extrapolation.',top=[dict(B=b,visits=n,instruction=insns[b],mapping=mapping(b),sample_state=samples.get(b)) for b,n in counts.most_common(40)])
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
print('captured records',report['captured_records'],'distinct',report['distinct_instructions'])
for x in report['top'][:5]:print('B'+str(x['B']),'visits',x['visits'],'line',x['mapping']['source_line'],x['mapping']['text'][:160])
