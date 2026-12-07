import bisect,collections,gzip,hashlib,json,re,struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/atetframe242');old=Path('/workspaces/kprog-raw/atetframe236')
rec=json.loads(Path('/workspaces/kprog-raw/atetframe231/load-results.json').read_text())[0]
source=Path('/var/tmp/kprog-tmp/atetframe236/post-JJoagQ.c').read_text().splitlines()
labels=[];last=None
for line in source:
 m=re.search(r'/\* (0x[0-9a-f]+): (.*?) \*/',line)
 if m:last={'P':m[1],'native':m[2]}
 labels.append(last)
with open(rec['B'],'rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);p=h[3]+h[6];end=p+h[7];size=struct.unpack_from('<I',x,p)[0];p+=4;sections={}
 while p<end:
  name,num=struct.unpack_from('<II',x,p);p+=8;rows=[]
  for _ in range(num):
   off,file,line,col=struct.unpack_from('<IIII',x,p);p+=size
   r={'B':off//8,'file':st(file),'text':st(line),'line':col>>10}
   if r['file'].endswith('.c') and 0<r['line']<=len(source):
    r['source_line_matches'] = source[r['line']-1].strip()==r['text'].strip()
    if r['source_line_matches']:r.update(labels[r['line']-1] or {})
   rows.append(r)
  sections[st(name)]=rows
 main=next(s for s in sections if s!='.text');base=e.get_section_by_name(main).data_size//8
 def loc(n):
  sec='.text' if n>=base else main;idx=n-base if n>=base else n;rows=sections[sec];q=bisect.bisect_right([r['B'] for r in rows],idx)-1
  return dict(rows[q],B=n,section=sec) if q>=0 else {'B':n,'section':sec}
 counts=collections.Counter();states=collections.defaultdict(collections.Counter);inst={};first=last=None;processed=[];endlines=[]
 pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)');statepat=re.compile(r'^(\d+): (R\d.*)')
 with gzip.open(old/'diagnostic/full-state.log.gz','rt',errors='replace') as f:
  for line in f:
   m=pat.match(line)
   if m:
    n=int(m[1]);counts[n]+=1;inst.setdefault(n,line.strip().split(';')[0]);first=n if first is None else first;last=n
   m=statepat.match(line)
   if m and (37808<=int(m[1])<=37815 or int(m[1]) in {43175,43174,40290,40293}):states[int(m[1])][m[2].strip()]+=1
   if 'processed ' in line or 'limit' in line.lower():processed.append(line.strip()[:300])
   endlines.append(line.strip()[:200]);endlines=endlines[-8:]
 grouped=collections.Counter()
 for n,count in counts.items():
  r=loc(n);grouped[(r['section'],r.get('P','header'),r.get('native',r['text']))]+=count
 group_sites={}
 for group,total in grouped.most_common(5):
  sites=[]
  for n,count in counts.items():
   r=loc(n)
   if (r['section'],r.get('P','header'),r.get('native',r['text']))==group:sites.append(dict(r,visits=count,instruction=inst[n]))
  group_sites[group[1]]=sorted(sites,key=lambda r:-r['visits'])[:5]
 selected=counts.most_common(8)+[(n,counts[n]) for n in [37808,37812,37815,40281,40290,40293]]
 report={'request':rec['key'],'source_commit':rec['source_commit'],'verify_commit':rec['verify_commit'],'B':rec['B'],'B_sha256':hashlib.sha256(Path(rec['B']).read_bytes()).hexdigest(),'diagnostic_identity':json.loads((old/'diagnostic/identity.json').read_text()),'captured_visits':sum(counts.values()),'distinct_instructions':len(counts),'first_B':first,'last_B':last,'capture_note':'Rotating 1073741823-byte log tail; captured visit counts cover this tail only. Header records retain header context.','top_source_groups':[dict(section=k[0],P=k[1],native=k[2],visits=v) for k,v in grouped.most_common(10)],'group_instruction_sites':group_sites,'selected':[dict(loc(n),visits=c,instruction=inst.get(n),state_records=sum(states[n].values()),unique_state_records=len(states[n]),state_samples=states[n].most_common(3)) for n,c in selected],'summary_lines':processed[-5:],'tail':endlines}
 (R/'instruction-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
 print('captured',report['captured_visits'],'distinct',report['distinct_instructions'],'first',first,'last',last)
 for r in report['top_source_groups'][:5]:print(r['P'],r['native'][:75],r['visits'])
 for n in [37808,37812,37815]:print('B'+str(n),'visits',counts[n])
