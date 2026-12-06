import bisect,collections,gzip,json,re
from pathlib import Path
R=Path('/workspaces/kprog-raw/xtetlimit81')
M=json.loads(Path('/workspaces/kprog-raw/xtetlimit81/all-source-mappings.json').read_text()); M.sort(key=lambda x:x['B']); offsets=[x['B'] for x in M]
counts=collections.Counter(); states=collections.defaultdict(lambda:collections.defaultdict(collections.Counter)); instructions={}; paths=collections.Counter(); previous=None
pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)'); tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
with gzip.open('/workspaces/kprog-raw/xtetlimit81/diagnostic/full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if not m: continue
  n=int(m[1])
  if 38128<=n<=38180 or 39020<=n<=39055:
   counts[n]+=1; instructions.setdefault(n,line.split(';',1)[0].strip()); annotation=line.split(';',1)[1].strip() if ';' in line else ''
   matches=list(tokens.finditer(annotation))
   for i,t in enumerate(matches):
    v=annotation[t.end():matches[i+1].start() if i+1<len(matches) else len(annotation)].strip()
    v=re.sub(r'\bid=\d+,?','',v)
    states[n][t[1]][v]+=1
   if n in (36827,36828,36862,36868): paths[(previous,n)]+=1
  previous=n
rows=[]
for n in sorted(counts):
 m=M[max(0,bisect.bisect_right(offsets,n)-1)]
 rows.append(dict(B=n,visits=counts[n],instruction=instructions[n],P=m.get('P'),source_line=m.get('source_line'),source=m.get('line'),annotations={k:dict(v) for k,v in states[n].items()}))
report=dict(request='post-13aOPX',source_commit='35345fb57591c804642bc47fd850e4648bb2f5e1',capture='/workspaces/kprog-raw/xtetlimit81/diagnostic/full-state.log.gz',capture_bytes=1073741823,scope='Instruction annotations in retained bounded capture; absent fields are not whole-state evidence.',instructions=rows,transitions=[dict(previous=a,B=b,count=v) for (a,b),v in paths.items()])
(R/'store-state-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
print('analyzed',len(rows),'instructions; no loads')
for r in rows:
 if r['B'] in (38149,38150,38151,38153,38154,38157,38159,38177,38178,38180):print(r['B'],r['P'],r['visits'],{k:len(v) for k,v in r['annotations'].items()})
