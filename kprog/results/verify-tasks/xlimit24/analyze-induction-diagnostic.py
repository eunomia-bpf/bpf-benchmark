from pathlib import Path
import re,json,collections,gzip,shutil
r=Path('/workspaces/kprog-raw/xlimit23/induction-diagnostic');p=r/'full-state.log';counts=collections.Counter();examples={};tails=collections.deque(maxlen=18)
with p.open('rb') as f:
 for b in f:
  line=b.replace(b'\0',b'').decode(errors='replace').strip();m=re.match(r'(\d+):',line)
  if m:
   n=int(m[1]);counts[n]+=1
   if len(examples.get(n,[]))<3:examples.setdefault(n,[]).append(line[:1800])
  if line:tails.append(line[:1800])
a=dict(request='post-g3rXmG',source_commit='3b159e0cf174cee45c858fe7694b3513203afb64',diagnostic=True,indexed_verdict_unchanged=True,log_level=6,capacity=1073741823,log_bytes=p.stat().st_size,records=sum(counts.values()),distinct_instructions=len(counts),hotspots=[dict(B=n,visits=c,examples=examples[n]) for n,c in counts.most_common(12)],tail=list(tails))
(r/'analysis-summary.json').write_text(json.dumps(a,indent=2)+'\n')
with p.open('rb') as f,gzip.open(r/'full-state.log.gz','wb',compresslevel=3) as g:shutil.copyfileobj(f,g)
(r/'analysis.done').write_text('complete\n')
