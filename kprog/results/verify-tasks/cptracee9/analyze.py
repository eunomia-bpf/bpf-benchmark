from pathlib import Path
import collections,re,json,gzip,shutil
R=Path(__file__).parent
counts=collections.Counter();edges=collections.Counter();text={};samples=collections.defaultdict(list)
pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
last=None
with (R/'full-state.log').open(errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if not m:continue
  n=int(m[1]);counts[n]+=1;text.setdefault(n,line.split(';')[0].strip())
  if last is not None:edges[last,n]+=1
  last=n
top=counts.most_common(20);hot={n for n,c in top}
with (R/'full-state.log').open(errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if m and int(m[1]) in hot:
   n=int(m[1]);s=line.split(';',1)[-1].strip()
   if len(samples[n])<80 and s not in samples[n]:samples[n].append(s)
report=dict(request='post-3EJcuD',candidate_commit='c3570c071e9b665a471324fb9d0866654c207acf',diagnostic_only=True,indexed_verdict_unchanged=True,captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),instruction_visits=dict(counts),hotspots=[dict(B=n,visits=c,instruction=text[n],incoming=[dict(B=a,visits=v) for (a,b),v in edges.items() if b==n],states=samples[n]) for n,c in top])
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
print('captured',report['captured_instruction_visits'],'distinct',len(counts))
for n,c in top[:6]:print('B'+str(n),'visits',c)
p=R/'full-state.log'
if p.stat().st_size>104857600:
 with p.open('rb') as a,gzip.open(str(p)+'.gz','wb') as b:shutil.copyfileobj(a,b)
 p.unlink()
