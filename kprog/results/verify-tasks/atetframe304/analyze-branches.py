from pathlib import Path
import gzip,re,json,collections,bisect
root=Path('/workspaces/kprog-raw/atetframe302');out=Path('/workspaces/kprog-raw/atetframe304')
counts=collections.Counter();safe=collections.Counter();forms=collections.defaultdict(lambda:collections.defaultdict(collections.Counter));targets=collections.defaultdict(collections.Counter);ops={}
tok=re.compile(r'\b(R\d+(?:_w)?|fp-\d+)=');pat=re.compile(r'^from (\d+) to (\d+): (.*)');ip=re.compile(r'^(\d+): \([^)]*\) (if .*?)(?:;|$)')
with gzip.open(root/'diagnostic/full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  m=ip.match(line)
  if m:ops[int(m[1])]=m[2].strip()
  m=pat.match(line)
  if not m:continue
  n,d,s=int(m[1]),int(m[2]),m[3];counts[n]+=1;targets[n][d]+=1
  if s=='safe':safe[n]+=1;continue
  ms=list(tok.finditer(s))
  for i,t in enumerate(ms):
   v=s[t.end():ms[i+1].start() if i+1<len(ms) else len(s)].strip();v=re.sub(r'\bid=\d+,?','',v)
   forms[n][t[1]][v]+=1
rows=json.loads((root/'source-map.json').read_text());keys=[r['B'] for r in rows]
def loc(n):return rows[max(0,bisect.bisect_right(keys,n)-1)]
result=[]
for n,c in counts.most_common(15):
 result.append(dict(B=n,P=loc(n)['P'],operation=ops.get(n),captured_resumes=c,safe=safe[n],targets=dict(targets[n]),differing_values={k:dict(v.most_common(6)) for k,v in forms[n].items() if len(v)>1},distinct_value_counts={k:len(v) for k,v in forms[n].items() if len(v)>1}))
d=dict(source_commit='4a96fb14c5f3dcf14a8592031a52cd507b42d255',scope='Captured resumed branch states from a rotating diagnostic; counts do not measure peak pending depth. Scalar ids normalized; concrete values and intervals preserved.',branches=result)
(out/'branch-evidence.json').write_text(json.dumps(d,indent=2)+'\n')
for r in result[:10]:print(r['B'],r['P'],r['captured_resumes'],'safe',r['safe'],r['operation'],'vary',r['distinct_value_counts'])
