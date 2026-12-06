from pathlib import Path
import collections,re,json,struct,bisect
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/xtetlimit67/diagnostic');B=Path(json.loads((R/'identity.json').read_text())['B'])
with B.open('rb') as f:
 e=ELFFile(f); b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);p=h[3]+h[6];end=p+h[7];size=struct.unpack_from('<I',x,p)[0];p+=4;sections={}
 while p<end:
  name,num=struct.unpack_from('<II',x,p);p+=8;rows=[]
  for _ in range(num):
   off,file,line,col=struct.unpack_from('<IIII',x,p);p+=size;rows.append(dict(B=off//8,file=st(file),text=st(line),line=col>>10))
  sections[st(name)]=rows
 main='kprobe/trusted';base=e.get_section_by_name(main).data_size//8
 sections=json.loads((R/'source-map.json').read_text())
 def mapb(n):
  sec='.text' if n>=base else main;idx=n-base if n>=base else n;rows=sections[sec];at=bisect.bisect_right([v['B'] for v in rows],idx)-1
  row=dict(rows[max(0,at)],B=n,section=sec)
  return row
counts=collections.Counter();inst={};pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)');tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
with (R/'full-state.log').open('rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if m:n=int(m[1]);counts[n]+=1;inst.setdefault(n,line.strip().split(';')[0].strip())
selected=set(n for n,c in counts.most_common(12))|set(range(37223,37239));samples={n:[] for n in selected};values={n:collections.defaultdict(collections.Counter) for n in selected}
with (R/'full-state.log').open('rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if not m or int(m[1]) not in selected:continue
  n=int(m[1]);state=line.split(';',1)[1].strip() if ';' in line else ''
  if state and state not in samples[n] and len(samples[n])<16:samples[n].append(state)
  matches=list(tokens.finditer(state))
  for i,m in enumerate(matches):
   v=state[m.end():matches[i+1].start() if i+1<len(matches) else len(state)].strip();c=values[n][m[1]]
   if v in c or len(c)<256:c[v]+=1
report=dict(identity=json.loads((R/'identity.json').read_text()),log_bytes=(R/'full-state.log').stat().st_size,captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),hotspots=[],near_stop=[])
for n in sorted(selected,key=lambda n:(-counts[n],n)):
 row=dict(mapb(n),visits=counts[n],instruction=inst.get(n),sample_states=samples[n],differing={k:c.most_common() for k,c in values[n].items() if len(c)>1})
 if n in dict(counts.most_common(12)):report['hotspots'].append(row)
 if 37223<=n<=37238:report['near_stop'].append(row)
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
print('captured',report['captured_instruction_visits'],'distinct',report['distinct_instructions'])
for row in report['hotspots'][:8]:print('B',row['B'],'visits',row['visits'],'varying',','.join(row['differing']))
