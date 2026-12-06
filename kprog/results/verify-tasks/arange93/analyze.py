from pathlib import Path
import collections,re,gzip,tarfile,json,time
R=Path('/workspaces/kprog-raw/arange93')
A=R/'arange93-diagnostic-result.tar.gz'
D=R/'diagnostic';D.mkdir(exist_ok=True)
with tarfile.open(A) as t:
 for m in t:
  assert m.isfile() and '/' not in m.name
  p=D/m.name
  with t.extractfile(m) as f,p.open('wb') as g:
   import shutil;shutil.copyfileobj(f,g)
counts=collections.Counter();instructions={};states=collections.defaultdict(collections.Counter)
values=collections.defaultdict(lambda:collections.defaultdict(collections.Counter))
pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
with gzip.open(D/'full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if not m:continue
  n=int(m[1]);counts[n]+=1
  if 151866<=n<=151978:
   instructions.setdefault(n,line.split(';')[0].strip())
   state=line.split(';',1)[1].strip() if ';' in line else ''
   states[n][state]+=1
   matches=list(tokens.finditer(state))
   for i,v in enumerate(matches):
    key=v[1]
    if key.startswith('fp-') and key not in ('fp-208','fp-208_w'):continue
    value=state[v.end():matches[i+1].start() if i+1<len(matches) else len(state)].strip()
    values[n][key][value]+=1
region=[]
for n in sorted(instructions):
 region.append(dict(B=n,visits=counts[n],instruction=instructions[n],distinct_states=len(states[n]),sample_states=states[n].most_common(6),values={k:dict(v) for k,v in values[n].items()}))
report=dict(diagnostic_only=True,source_commit='334bc791b2f8b8341658e5397dd199238af77f3f',request='post-3JT6pR',P='0xb64',captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),top=counts.most_common(15),region=region)
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
(R/'instruction-counts.json').write_text(json.dumps(dict(sorted(counts.items())))+'\n')
(R/'analysis.done').write_text(str(time.time())+'\n')
print('captured',report['captured_instruction_visits'],'distinct',len(counts),'region',len(region))
for row in region:
 if row['B'] in (151869,151871,151923,151926,151927,151978):
  print('B',row['B'],'visits',row['visits'],'distinct_states',row['distinct_states'],'fp208',row['values'].get('fp-208',{}))
