from pathlib import Path
import collections,re,gzip,tarfile,json,bisect
R=Path('/workspaces/kprog-raw/agenerr84');A=R/'agenerr84-diagnostic-result.tar.gz';out=R/'diagnostic';out.mkdir(exist_ok=True)
with tarfile.open(A) as t:
 for m in t:
  assert m.isfile() and '/' not in m.name
  p=out/m.name;p.write_bytes(t.extractfile(m).read());p.chmod(m.mode)
p=out/'full-state.log.gz';counts=collections.Counter();inst={};pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
with gzip.open(p,'rt',errors='replace') as f:
 for l in f:
  m=pat.match(l)
  if m:
   n=int(m[1]);counts[n]+=1;inst.setdefault(n,l.strip().split(';')[0].strip())
selection=list(dict(counts.most_common(20)+[(n,counts[n]) for n in range(23096,23120)]))
samples={n:[] for n in selection};seen={n:set() for n in selection};tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
with gzip.open(p,'rt',errors='replace') as f:
 for l in f:
  m=pat.match(l)
  if not m or int(m[1]) not in samples:continue
  n=int(m[1]);state=l.split(';',1)[1].strip() if ';' in l else ''
  if state and state not in seen[n] and len(seen[n])<80:seen[n].add(state);samples[n].append(state)
source=json.loads(Path('/workspaces/kprog-raw/agenerr83/source-mapping.json').read_text());rows=source['sections']['kprobe/trusted'];keys=[x['B'] for x in rows]
def mapping(n):
 if n>=source['main_length']:return {'section':'subprogram','B':n}
 j=bisect.bisect_right(keys,n)-1
 if j<0:return None
 x=rows[j];return {k:v for k,v in x.items() if k!='file'}
ranges=collections.Counter()
for n,c in counts.items():ranges[n//64*64]+=c
report={'diagnostic_only':True,'indexed_verdict_unchanged':True,'source_commit':source['source_commit'],'captured_instruction_visits':sum(counts.values()),'distinct_instructions':len(counts),'main_length':source['main_length'],'hottest_ranges':[{'B_start':n,'B_end':n+63,'visits':c,'source_start':mapping(n),'source_end':mapping(min(n+63,source['main_length']-1))} for n,c in ranges.most_common(16)],'top':[],'window':[]}
for n in selection:
 values=collections.defaultdict(set)
 for state in samples[n]:
  matches=list(tokens.finditer(state))
  for i,m in enumerate(matches):values[m[1]].add(state[m.end():matches[i+1].start() if i+1<len(matches) else len(state)].strip())
 differing={k:sorted(v) for k,v in values.items() if len(v)>1}
 entry={'B':n,'visits':counts[n],'instruction':inst.get(n),'sample_states':samples[n],'differing':differing,'source':mapping(n)}
 report['top' if n in dict(counts.most_common(20)) else 'window'].append(entry)
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
summary={k:v for k,v in report.items() if k not in ['top','window']}
for name in ['top','window']:summary[name]=[{k:v for k,v in x.items() if k not in ['sample_states','differing']}|{'differing_registers':list(x['differing'])} for x in report[name]]
(R/'analysis-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print('Captured visits',report['captured_instruction_visits'],'distinct',report['distinct_instructions'])
for x in report['top'][:8]:print('B',x['B'],'visits',x['visits'],'varying',','.join(x['differing']))
print('B23102 visits',counts[23102])
