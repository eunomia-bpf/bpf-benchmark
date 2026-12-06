from pathlib import Path
import collections,re,gzip,tarfile,json,struct,bisect,subprocess,hashlib
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/atetframe94');out=R/'diagnostic';out.mkdir(exist_ok=True)
with tarfile.open(R/'atetframe94-diagnostic-result.tar.gz') as t:
 for m in t:
  assert m.isfile() and '/' not in m.name,m.name
  with t.extractfile(m) as src,(out/m.name).open('wb') as dst:
   import shutil
   shutil.copyfileobj(src,dst)
identity=json.loads((out/'atetframe88-001-spark-identity.json').read_text())
assert identity['guest_memory']=='16G'
assert identity['input_archive_sha256']==hashlib.sha256((R/'atetframe88-001-input.tar.gz').read_bytes()).hexdigest()
for name,sha in identity['files'].items():assert hashlib.sha256((out/name).read_bytes()).hexdigest()==sha
B=Path('/workspaces/kprog-raw/atetframe86/recovery88/gen/arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ/trusted_arm64.bpf.o')
with B.open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def s(off):return strings[off:strings.find(b'\0',off)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);start=h[3]+h[6];end=start+h[7];size=struct.unpack_from('<I',x,start)[0];pos=start+4;rows=[]
 while pos<end:
  sec,n=struct.unpack_from('<II',x,pos);pos+=8
  for i in range(n):
   offset,file,line,lc=struct.unpack_from('<IIII',x,pos);pos+=size
   if s(sec)=='kprobe/trusted':rows.append(dict(B=offset//8,file=s(file),source=s(line),line=lc>>10,column=lc&1023))
rows.sort(key=lambda x:x['B']);indices=[r['B'] for r in rows]
line_map=json.loads((R/'generated-line-map.json').read_text())
def mapping(n):
 i=bisect.bisect_right(indices,n)-1
 if i<0:return None
 a=dict(rows[i]);line=a['line'];a['requested_B']=n
 if str(line) in line_map:
  a.update(line_map[str(line)])
  if 'P' in a:a['P_hex']=hex(a['P'])
 return a
counts=collections.Counter();inst={};pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)');verdict=[]
with gzip.open(out/'full-state.log.gz','rt',errors='replace') as f:
 for l in f:
  m=pat.match(l)
  if m:
   n=int(m[1]);counts[n]+=1;inst.setdefault(n,l.strip().split(';')[0].strip())
  if 'processed ' in l or 'too large' in l or 'BPF program is too' in l:verdict.append(l.strip()[-1000:])
loop=[]
for n,c in counts.items():
 a=mapping(n)
 if a and 0x18d0<=a.get('P',-1)<=0x1940:loop.append((n,c))
loop.sort(key=lambda x:-x[1]);top=list(dict(counts.most_common(12)+loop[:12]+[(n,counts[n]) for n in range(245462,245486) if n in counts]).items());samples={n:[] for n,c in top};seen={n:set() for n,c in top};tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=');numbers={n:collections.defaultdict(set) for n,c in top};pointers={n:collections.defaultdict(set) for n,c in top};state_pat=re.compile(r'^(\d+): (?!\()(.*)')
with gzip.open(out/'full-state.log.gz','rt',errors='replace') as f:
 for l in f:
  m=pat.match(l);sm=state_pat.match(l)
  if m:n=int(m[1]);state=l.split(';',1)[1].strip() if ';' in l else ''
  elif sm:n=int(sm[1]);state=sm[2].strip()
  else:continue
  if n not in samples:continue
  if state and state not in seen[n] and len(seen[n])<80:seen[n].add(state);samples[n].append(state)
  for reg,value in re.findall(r'\b(R\d+(?:_w)?)=(0x[0-9a-f]+|\d+)(?=[\s,;]|$)',state):numbers[n][reg].add(int(value,0))
  for reg,name,offset in re.findall(r'\b(R\d+(?:_w)?)=map_value\(map=([^,]+),[^)]*?off=(-?\d+)',state):pointers[n][reg+'@'+name].add(int(offset))
bins=collections.Counter()
for n,c in counts.items():bins[(n//256)*256]+=c
report={'hottest_B_ranges':[{'first':n,'last':n+255,'visits':c} for n,c in bins.most_common(8)],'diagnostic_only':True,'indexed_verdicts_unchanged':True,'identity':identity,'captured_instruction_visits':sum(counts.values()),'distinct_instructions':len(counts),'lookup_region_visits':sum(c for n,c in loop),'lookup_region_distinct_instructions':len(loop),'verdict_lines':list(dict.fromkeys(verdict)),'top':[]}
for n,c in top:
 values=collections.defaultdict(set)
 for state in samples[n]:
  matches=list(tokens.finditer(state))
  for i,m in enumerate(matches):values[m[1]].add(state[m.end():matches[i+1].start() if i+1<len(matches) else len(state)].strip())
 report['top'].append({'B':n,'visits':c,'instruction':inst[n],'mapping':mapping(n),'sample_states':samples[n],'differing':{k:sorted(v) for k,v in values.items() if len(v)>1},'pointer_offsets':{k:{'min':min(v),'max':max(v),'distinct':len(v)} for k,v in pointers[n].items()},'numeric_register_values':{k:{'min':min(v),'max':max(v),'distinct':len(v),'values':sorted(v)[:128]} for k,v in numbers[n].items()}})
pcounts=collections.Counter();invalid_mapping=collections.Counter()
for n,c in counts.items():
 a=mapping(n)
 if a and a.get('source_reconstructed_matches') and 'P' in a:pcounts[a['P']]+=c
 else:invalid_mapping[n]+=c
report['hottest_P']=[{'P':hex(n),'visits':c} for n,c in pcounts.most_common(16)]
report['unmatched_mapping_visits']=sum(invalid_mapping.values())
for item in report['hottest_B_ranges']:
 item['first_mapping']=mapping(item['first']);item['last_mapping']=mapping(item['last'])
report['source_commit']='5bf92eb91045bc314b24c0c92aa35f66d239cc0a'
report['verify_commit']='c65d03ba6587a59916d4e33853e8757c12664b10'
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
summary={k:v for k,v in report.items() if k!='top'};summary['hotspots']=[{k:v for k,v in a.items() if k not in ['sample_states','differing']} for a in report['top']]
(R/'analysis-summary.json').write_text(json.dumps(summary,indent=2)+'\n');(R/'analysis.done').write_text('complete\n')
print('captured visits',report['captured_instruction_visits'],'distinct B',report['distinct_instructions'],'lookup region visits',report['lookup_region_visits'])
for a in report['top'][:6]:print('B',a['B'],'visits',a['visits'],'P',(a['mapping'] or {}).get('P_hex'))
