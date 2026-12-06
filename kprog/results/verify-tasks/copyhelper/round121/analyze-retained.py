import bisect,collections,gzip,json,re,struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
r=Path(__file__).parent
old=Path('/workspaces/kprog-raw/copyhelper120/diagnostic')
d=json.loads((old/'histogram.json').read_text())
with Path(d['object']).open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIII',b);s=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(n):return s[n:s.index(b'\0',n)].decode(errors='replace')
 h=struct.unpack_from('<HBBIIIIIII',x);p=h[3]+h[6];end=p+h[7];size=struct.unpack_from('<I',x,p)[0];p+=4;rows=[]
 while p<end:
  name,n=struct.unpack_from('<II',x,p);p+=8
  for _ in range(n):
   off,_,line,lc=struct.unpack_from('<IIII',x,p);p+=size
   if st(name)=='kprobe/trusted':rows.append((off//8,st(line),lc>>10))
positions=[row[0] for row in rows]
counts=collections.Counter();groups=collections.Counter();precise=collections.Counter();processed=[]
pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\)')
with gzip.open(old/'full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if m:
   n=int(m[1]);counts[n]+=1
   _,source,ln=rows[max(0,bisect.bisect_right(positions,n)-1)]
   if '__x86_qword_4752' in source:groups[(ln,source.strip())]+=1
  elif line.startswith('mark_precise:') and 'before 125842:' in line:
   mask=line.split(' before ')[0].split('frame0:')[-1].strip();precise[mask]+=1
  elif line.startswith('processed '):processed.append(line.strip())
normalized=[]
for entry in d['hotspots']+d['refusal_site']:
 if not entry['differing']:continue
 domains={k:sorted(set(re.sub(r'id=\d+,?','',v) for v in values)) for k,values in entry['differing'].items()}
 normalized.append(dict(B=entry['B'],visits=entry['visits'],source=entry['mapping'],domains=domains))
report=dict(retained_source_commit=d['source_commit'],retained_object=d['object'],retained_object_sha256=d['object_sha256'],capture_exit=(old/'exit').read_text().strip(),analysis_exit=(old/'analyze.exit').read_text().strip(),captured_visits=sum(counts.values()),captured_distinct_instructions=len(counts),capture_scope='Retained rotating full-state log; counts describe captured records.',processed=processed,top_instructions=counts.most_common(20),qword_source_visits=[dict(source_line=k[0],source=k[1],visits=v) for k,v in groups.most_common()],residual_branch=dict(B=125842,proof_P='0x4776',visits=counts[125842]),normalized_domain_samples=normalized,precision_dependencies_at_residual_branch=precise.most_common(20))
(r/'measured.json').write_text(json.dumps(report,indent=2)+'\n')
print('captured visits',report['captured_visits'],'distinct',report['captured_distinct_instructions'])
print('qword source visit groups',len(groups),'residual branch visits',counts[125842])
print('precision dependency records',sum(precise.values()),'distinct masks',len(precise))
print('processing summary',processed)
