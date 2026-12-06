from pathlib import Path
import gzip,re,json,collections,hashlib,bisect,struct
from elftools.elf.elffile import ELFFile
raw=Path('/workspaces/kprog-raw/xframe106/diagnostic/full-state.log.gz')
out=Path('/workspaces/kprog-raw/xframe107')
old=json.loads(Path('/workspaces/kprog-raw/xframe106/diagnostic/histogram.json').read_text())
obj=Path(old['object'])
inst=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
state=re.compile(r'^(\d+): (R\d.*)')
tokens=re.compile(r'(?<!\S)(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
checkpoint=re.compile(r'mark_precise: frame0: .*first_idx (\d+)')
counts=collections.Counter(); texts={}; direct=collections.Counter(); parents=collections.Counter()
anchors={159803,159804,159811,159812,159813,159822,159827,159834}
values={n:collections.defaultdict(collections.Counter) for n in anchors}; parent_values={n:collections.defaultdict(collections.Counter) for n in anchors}
records=collections.Counter();first=None;tail=collections.deque(maxlen=4);lines=0
kinds=collections.Counter()
def add(n,s,kind):
 if n not in anchors:return
 records[(n,kind)]+=1
 matches=list(tokens.finditer(s))
 for i,m in enumerate(matches):
  value=s[m.end():matches[i+1].start() if i+1<len(matches) else len(s)].strip()
  values[n][m[1]][value]+=1
  if kind=='parent_state':parent_values[n][m[1]][value]+=1
with gzip.open(raw,'rt',errors='replace') as f:
 for line in f:
  lines+=1;tail.append(line.rstrip()[:500])
  m=inst.match(line)
  if m:
   n=int(m[1]);counts[n]+=1;texts.setdefault(n,line.strip().split(';')[0].strip())
   if ';' in line:add(n,line.split(';',1)[1].strip(),'inline_post_state')
   continue
  m=state.match(line)
  if m:
   n=int(m[1]);direct[n]+=1;add(n,m[2],'standalone_state');continue
  m=checkpoint.search(line)
  if m:first=int(m[1]);continue
  if 'parent state regs=' in line and first is not None:
   s=line.split(':',3)[-1].strip();parents[first]+=1;add(first,s,'parent_state');continue
with obj.open('rb') as f:
 elf=ELFFile(f);b=elf.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
 x=elf.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);p=h[3]+h[6];end=p+h[7];size=struct.unpack_from('<I',x,p)[0];p+=4;rows=[]
 while p<end:
  name,num=struct.unpack_from('<II',x,p);p+=8
  for _ in range(num):
   off,file,line,col=struct.unpack_from('<IIII',x,p);p+=size
   if st(name)=='kprobe/trusted':rows.append(dict(B=off//8,line=col>>10,text=st(line),file=st(file)))
 indexes=[r['B'] for r in rows]
 def mapb(n):return rows[bisect.bisect_right(indexes,n)-1]
 groups=collections.Counter()
 for n,c in counts.items():groups[(mapb(n)['file'],mapb(n)['line'])]+=c
 hot=[dict(B=n,visits=c,instruction=texts[n],source=mapb(n)) for n,c in counts.most_common(40)]
 states=[]
 for n in sorted(anchors):
  fields=[]
  for k,v in values[n].items():
   normalized=collections.Counter()
   for val,c in v.items():normalized[re.sub(r'id=\d+,?', '',val)]+=c
   fields.append(dict(field=k,unique=len(v),unique_without_ids=len(normalized),examples=[dict(value=x,count=c) for x,c in v.most_common(3)],normalized_examples=[dict(value=x,count=c) for x,c in normalized.most_common(3)]))
  states.append(dict(B=n,records={kind:c for (idx,kind),c in records.items() if idx==n},fields=fields))
 result=dict(request=old['request'],source_commit=old['source_commit'],object=str(obj),object_sha256=old['object_sha256'],capture=str(raw),capture_sha256=hashlib.sha256(raw.read_bytes()).hexdigest(),captured_lines=lines,captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),hotspots=hot,source_groups=[dict(file=loc[0],line=loc[1],visits=c,source=next(r for r in rows if (r['file'],r['line'])==loc)) for loc,c in groups.most_common(20)],standalone_states=direct.most_common(15),parent_states=parents.most_common(15),anchor_states=states,parent_field_values={str(n):{k:dict(v) for k,v in fields.items()} for n,fields in parent_values.items()},tail=list(tail),diagnostic_only=True,indexed_verdict_unchanged=True)
 (out/'mapped-states.json').write_text(json.dumps(result,indent=2)+'\n')
 print('visits',sum(counts.values()),'distinct',len(counts),'lines',lines)
 print('source groups',[(loc[1],c) for loc,c in groups.most_common(6)])
 for s in states:
  varying=[(x['field'],x['unique'],x['unique_without_ids']) for x in s['fields'] if x['unique']>1]
  print('B',s['B'],'records',s['records'],'varying',varying)
