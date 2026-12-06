from pathlib import Path
import collections,re,gzip,tarfile,json,hashlib
R=Path('/workspaces/kprog-raw/arange90');A=R/'arange90-diagnostic-result.tar.gz';out=R/'diagnostic';out.mkdir(exist_ok=True)
with tarfile.open(A) as t:
 for m in t:
  assert m.isfile() and '/' not in m.name
  dest=out/m.name
  with dest.open('xb') as f:
   import shutil
   shutil.copyfileobj(t.extractfile(m),f)
p=out/'full-state.log.gz';counts=collections.Counter();inst={};pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)');tokens=re.compile(r'(?<!\w)(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
with gzip.open(p,'rt',errors='replace') as f:
 for l in f:
  m=pat.match(l)
  if m:
   n=int(m[1]);counts[n]+=1;inst.setdefault(n,l.strip().split(';')[0].strip())
targets=list(dict.fromkeys([n for n,c in counts.most_common(20)]+list(range(149791,149806))))
values={n:collections.defaultdict(collections.Counter) for n in targets};samples={n:[] for n in targets}
with gzip.open(p,'rt',errors='replace') as f:
 for l in f:
  m=pat.match(l)
  if not m or int(m[1]) not in values:continue
  n=int(m[1]);state=l.split(';',1)[1].strip() if ';' in l else ''
  if state and len(samples[n])<8 and state not in samples[n]:samples[n].append(state)
  matches=list(tokens.finditer(state))
  for i,m in enumerate(matches):values[n][m[1]][state[m.end():matches[i+1].start() if i+1<len(matches) else len(state)].strip()]+=1
report={'diagnostic_only':True,'source_commit':'eaf526ff58727eeb7e8abb8d35c2873a2c442f69','request':'post-3JT6pR','captured_instruction_visits':sum(counts.values()),'distinct_instructions':len(counts),'top':[],'release_loop':[]}
for n in targets:
 dims={}
 for k,v in values[n].items():
  ints=[]
  for s in v:
   try:ints.append(int(s,0))
   except ValueError:pass
  dims[k]={'distinct':len(v),'most_common':v.most_common(8),'integer_min':min(ints) if ints else None,'integer_max':max(ints) if ints else None}
 row={'B':n,'visits':counts[n],'instruction':inst.get(n),'dimensions':dims,'sample_states':samples[n]}
 if n in dict(counts.most_common(20)):report['top'].append(row)
 if 149791<=n<=149805:report['release_loop'].append(row)
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
with (R/'instruction-visits.tsv').open('w') as f:
 f.write('instruction\tvisits\n')
 for n,c in counts.most_common():f.write(f'{n}\t{c}\n')
print('captured visits',sum(counts.values()),'distinct instructions',len(counts))
for v in report['top'][:6]:print('B'+str(v['B']),'visits',v['visits'],'dimensions',','.join(k+':'+str(x['distinct']) for k,x in v['dimensions'].items()))
(R/'analysis.done').write_text('complete\n')
