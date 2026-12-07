import gzip,json,random
from pathlib import Path
raw=Path('/workspaces/kprog-raw/vfhist8');j=json.load(gzip.open(raw/'main-interference.json.gz','rt'));webs=j['webs'];adj=j['neighbors'];n=len(webs)
order=sorted(range(n),key=lambda w:(-webs[w]['size'],-adj[w].bit_count(),w));best=[];bestbytes=0
for start in order[:500]:
 clique=[start];candidates=adj[start]
 while candidates:
  indices=[];mask=candidates
  while mask:
   bit=mask&-mask;mask-=bit;indices.append(bit.bit_length()-1)
  w=max(indices,key=lambda w:(webs[w]['size'],(adj[w]&candidates).bit_count(),-w))
  clique.append(w);candidates &= adj[w]
 value=sum(webs[w]['size'] for w in clique)
 if value>bestbytes:best,bestbytes=clique,value
out=dict(bytes=bestbytes,web_count=len(best),webs=[dict(web=w,**webs[w]) for w in best])
(raw/'clique.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(dict(bytes=bestbytes,web_count=len(best))))
