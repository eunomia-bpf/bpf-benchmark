from pathlib import Path
import collections,re,gzip,tarfile,json
R=Path('/workspaces/kprog-raw/agenerr65');A=R/'agenerr65-diagnostic-result.tar.gz';out=R/'diagnostic';out.mkdir(exist_ok=True)
with tarfile.open(A) as t:
 for m in t:
  assert m.isfile() and '/' not in m.name
  (out/m.name).write_bytes(t.extractfile(m).read());(out/m.name).chmod(m.mode)
p=out/'full-state.log.gz';counts=collections.Counter();inst={};pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
with gzip.open(p,'rt',errors='replace') as f:
 for l in f:
  m=pat.match(l)
  if m:
   n=int(m[1]);counts[n]+=1;inst.setdefault(n,l.strip().split(';')[0].strip())
targets=list(range(29811,29819))+list(range(21255,21268))+[19521,19755,20278,20669,21010];top=list(dict(counts.most_common(12)+[(n,counts[n]) for n in targets]).items());samples={n:[] for n,c in top};seen={n:set() for n,c in top};tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
with gzip.open(p,'rt',errors='replace') as f:
 for l in f:
  m=pat.match(l)
  if not m or int(m[1]) not in samples:continue
  n=int(m[1]);state=l.split(';',1)[1].strip() if ';' in l else ''
  if state and state not in seen[n] and len(seen[n])<80:seen[n].add(state);samples[n].append(state)
report={'diagnostic_only':True,'captured_instruction_visits':sum(counts.values()),'distinct_instructions':len(counts),'top':[]}
for n,c in top:
 values=collections.defaultdict(set)
 for state in samples[n]:
  matches=list(tokens.finditer(state))
  for i,m in enumerate(matches):values[m[1]].add(state[m.end():matches[i+1].start() if i+1<len(matches) else len(state)].strip())
 differing={k:sorted(v) for k,v in values.items() if len(v)>1}
 report['top'].append({'B':n,'visits':c,'instruction':inst.get(n,'not present in capture'),'sample_states':samples[n],'differing':differing})
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
print('capture visits',report['captured_instruction_visits'],'distinct',report['distinct_instructions'])
for v in report['top'][:5]:print('B'+str(v['B']),'visits',v['visits'],'differing',','.join(v['differing']))
