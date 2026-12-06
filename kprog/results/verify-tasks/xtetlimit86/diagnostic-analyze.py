from pathlib import Path
import bisect,collections,gzip,json,re,hashlib
R=Path('/workspaces/kprog-raw/xtetlimit86');D=R/'diagnostic'
records=json.loads((R/'B-source-map.json').read_text()); keys=[r['B'] for r in records]
pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
counts=collections.Counter();inst={};first={};last={};linecount=0;region=collections.Counter()
f=D/'full-state.log'
with f.open('rt',errors='replace') as stream:
 for line in stream:
  linecount+=1;m=pat.match(line)
  if not m:continue
  n=int(m[1]);counts[n]+=1;inst.setdefault(n,line.split(';',1)[0].strip())
  if ';' in line:
   state=line.split(';',1)[1].strip();first.setdefault(n,state);last[n]=state

def mapb(n):
 j=bisect.bisect_right(keys,n)-1
 rec=records[j].copy() if j>=0 else {};rec['B_source_record']=rec.pop('B',None);rec['B']=n
 if 'P' not in rec:
  k=j
  while k>=0 and 'P' not in records[k]:k-=1
  if k>=0:rec['preceding_native_source']=records[k]['P']
 return rec
for n,c in counts.items():
 rec=mapb(n);pc=rec.get('P',rec.get('preceding_native_source'))
 if pc and 0x1cf5<=int(pc,16)<=0x20fb:region[pc]+=c
hot=counts.most_common(20);samples={n:[] for n,_ in hot};seen={n:set() for n,_ in hot}
with f.open('rt',errors='replace') as stream:
 for line in stream:
  m=pat.match(line)
  if not m:continue
  n=int(m[1])
  if n in samples and ';' in line:
   state=line.split(';',1)[1].strip()
   if state and state not in seen[n] and len(samples[n])<24:seen[n].add(state);samples[n].append(state)
report=dict(diagnostic_only=True,indexed_verdict_unchanged=True,request='post-13aOPX',source_commit='b1449f073eb3d53a8a42f31df65578913d72d3d6',log_bytes=f.stat().st_size,log_lines=linecount,captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),native_region_visits=region.most_common(),hotspots=[])
for n,c in hot:report['hotspots'].append(mapb(n)|dict(visits=c,instruction=inst[n],first_state=first.get(n),last_state=last.get(n),sample_states=samples[n]))
tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
for h in report['hotspots']:
 values=collections.defaultdict(set)
 for state in h['sample_states']:
  matches=list(tokens.finditer(state))
  for j,m in enumerate(matches):values[m[1]].add(state[m.end():matches[j+1].start() if j+1<len(matches) else len(state)].strip())
 h['differing']={k:sorted(v) for k,v in values.items() if len(v)>1}
report['capture_scope']='retained rotating log window; visit counts describe captured records'
(D/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
summary={k:v for k,v in report.items() if k!='hotspots'};summary['hotspots']=[{k:v for k,v in h.items() if k not in ['first_state','last_state','sample_states','differing']} for h in report['hotspots']]
(R/'diagnostic-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
(R/'instruction-counts.json').write_text(json.dumps(dict(sorted(counts.items())),indent=2)+'\n')
print(json.dumps(dict(visits=report['captured_instruction_visits'],distinct=len(counts),top=[dict(B=h['B'],visits=h['visits'],P=h.get('P',h.get('preceding_native_source'))) for h in report['hotspots'][:6]])))
