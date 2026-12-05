from pathlib import Path
import gzip,re,collections,json
R=Path('/workspaces/kprog-raw/agenerr65')
want={21255:['R1','fp-200'],21257:['R1','R9','fp-200'],21260:['R1','fp-200'],21261:['R1','R2'],21262:['R1','fp-264'],21263:['R2'],21264:['R2'],21267:['R2','fp-40'],21318:['R2','fp-40'],19521:['R7','fp-200'],19755:['R4','fp-200'],20278:['R4','fp-200'],20669:['R4','fp-200'],21010:['R4','fp-200']}
pat=re.compile(r'^(\d+): \(');tok=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
counts={n:{r:collections.Counter() for r in regs} for n,regs in want.items()}
with gzip.open(R/'diagnostic/full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if not m or int(m[1]) not in want or ';' not in line:continue
  n=int(m[1]);s=line.split(';',1)[1].strip();ms=list(tok.finditer(s))
  for i,t in enumerate(ms):
   r=t[1].removesuffix('_w')
   if r not in counts[n]:continue
   v=s[t.end():ms[i+1].start() if i+1<len(ms) else len(s)].strip()
   v=re.sub(r'id=\d+(?:-\d+)?,?','',v);v=re.sub(r' refs=\d+','',v)
   counts[n][r][v]+=1
out={'scope':'Printed register and slot updates in the allocated rotating capture; omitted updates are not reconstructed.','instructions':{str(n):{r:[{'form':v,'printed_updates':c} for v,c in xs.items()] for r,xs in rs.items()} for n,rs in counts.items()}}
(R/'interval-evidence.json').write_text(json.dumps(out,indent=2)+'\n')
for n,r in [(21260,'fp-200'),21264,'R2'] if False else [(21260,'fp-200'),(21264,'R2'),(21318,'fp-40')]:print('B',n,r,'interval forms',len(out['instructions'][str(n)][r]))
