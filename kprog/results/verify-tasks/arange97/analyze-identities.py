from pathlib import Path
import gzip,re,json,collections
R=Path('/workspaces/kprog-raw/arange97');pcpat=re.compile(r'^(\d+): \([a-f0-9]+\)');tok=re.compile(r'(?<!\w)(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
def parse(s):
 ms=list(tok.finditer(s));return {m[1].removesuffix('_w'):s[m.end():ms[j+1].start() if j+1<len(ms) else len(s)].strip() for j,m in enumerate(ms)}
def ident(s):
 m=re.search(r'\bid=(\d+)',s);return m[1] if m else None
prev=None;state={};hist=collections.Counter();samples=[]
with gzip.open(R/'diagnostic/full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  m=pcpat.match(line)
  if not m:continue
  pc=int(m[1]);d=parse(line.split(';',1)[1] if ';' in line else '')
  if pc==152607 and prev==152606:
   live=state.get('R5','');saved=d.get('fp-304','');a,b=ident(live),ident(saved)
   kind='shared_id' if a is not None and a==b else 'distinct_ids' if a is not None and b is not None else 'missing_id'
   hist[kind]+=1
   if len(samples)<4:samples.append(dict(live_R5=live,saved_fp304=saved,relation=kind))
  prev=pc;state=d
result=dict(source_commit='44acc5696bd21b681327a10145b2588813623409',request='post-3JT6pR',adjacent_B=[152606,152607],histogram=dict(hist),samples=samples,interpretation='Adjacent executed records only: B152606 copies R5 to R4, then B152607 reads fp-304 without changing R5/R4. Counts describe the captured suffix; distinct scalar IDs alone do not prove numerical inequality.')
(R/'adjacent-identities.json').write_text(json.dumps(result,indent=2)+'\n');print('adjacent live/saved identities',dict(hist))
