from pathlib import Path
import gzip,re,json,collections,hashlib
raw=Path('/workspaces/kprog-raw/xtetlimit63'); cap=Path('/workspaces/kprog-raw/xtetlimit61/diagnostic')
pat=re.compile(r'^(\d+): \(([0-9a-f]{2})\) (.*)'); statepat=re.compile(r'^(\d+): (R\d|frame\d)'); regpat=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
counts=collections.Counter(); ops={}; variants=collections.defaultdict(lambda:collections.defaultdict(collections.Counter))
ranges=[(35511,35615),(33214,33227),(37422,37525)]; selected=set(n for a,b in ranges for n in range(a,b+1))
with gzip.open(cap/'full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if m:
   n=int(m[1]);
   if n not in selected:continue
   counts[n]+=1;ops.setdefault(n,line.split(';')[0].strip())
   if ';' not in line:continue
   state=line.split(';',1)[1].strip()
  else:
   m=statepat.match(line)
   if not m or int(m[1]) not in selected:continue
   n=int(m[1]);state=line.split(': ',1)[1].strip()
  state=re.sub(r'\bid=\d+,?','',state); matches=list(regpat.finditer(state))
  for i,m in enumerate(matches):
   if m[1].startswith('fp') and not any(m[1].startswith('fp-'+str(o)) for o in [96,104,16,24,32]):continue
   val=state[m.end():matches[i+1].start() if i+1<len(matches) else len(state)].strip()
   variants[n][m[1]][val]+=1
out={'source_capture':str(cap/'full-state.log.gz'),'counts':dict(counts),'instructions':ops,'states':{n:dict(v) for n,v in variants.items()},'state_scope':'Inline and full-state records are separate samples and may overlap.'}
(raw/'read-states.json').write_text(json.dumps(out,indent=2)+'\n')
for a,b in ranges:print(a,b,'visits',sum(counts[n] for n in range(a,b+1)), 'instructions',sum(counts[n]>0 for n in range(a,b+1)))
for n in [35511,35540,35558,35583,35600,35603,35605,35607,35610,35612,35614]:
 print(n,'visits',counts[n], 'instruction',ops.get(n))
