from pathlib import Path
import sys,re,json,hashlib
out=[]
for arg in sys.argv[1:]:
 p=Path(arg);text=p.read_text();head,body=text.split('body:             |',1)
 slots=[]
 for line in head.splitlines():
  m=re.search(r'id: (\d+).*?offset: (-?\d+), size: (\d+)',line)
  if m: slots.append(tuple(map(int,m.groups())))
 direct=[int(x) for x in re.findall(r'\$r10, (-\d+)\b',body)]
 normalized=re.sub(r', debug-location !\d+','',body)
 normalized=re.sub(r' :: [^\n]*','',normalized)
 out.append(dict(path=str(p),bytes=p.stat().st_size,objects=len(slots),deepest_objects=sorted(slots,key=lambda r:r[1])[:8],minimum_direct_offset=min(direct,default=0),accesses_below_512=sum(x < -512 for x in direct),machine_sha256=hashlib.sha256(normalized.encode()).hexdigest(),blocks=len(re.findall(r'^  bb\.',body,re.M))))
print(json.dumps(out,indent=2))
