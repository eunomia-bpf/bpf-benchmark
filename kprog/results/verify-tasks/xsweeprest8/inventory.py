import collections,json,re,sys
from pathlib import Path
sys.path.insert(0,"/var/tmp/kprog-worktrees/kprog-xsweeprest8/kprog")
import verifier_shaping as v
base=Path("/var/tmp/kprog-tmp/xsweeprest7/retained-intermediates")
s=(base/"trusted_x86.bpf.packed.mir").read_text()
c=(base/"trusted_x86.bpf.c").read_text().splitlines()
locations={int(m[1]):int(m[2]) for m in re.finditer(r"!(\d+) = !DILocation\(line: (\d+)",s)}
native={};last=None
for i,l in enumerate(c,1):
 m=re.search(r"/\* 0x[0-9a-f]+:.*?\*/",l)
 if m:last=m[0]
 native[i]=last
d=next(d for d in s.split("\n---\n") if "body:             |" in d)
h,body=d.split("body:             |",1);blocks=v.machine_blocks(body)
slots=[int(n) for n in re.findall(r"^  - \{ id: (\d+),[^\n]*type: spill-slot, offset: 0, size: 8,",h,re.M)]
result=[]
for slot in slots:
 sites=[]
 for n,b in blocks.items():
  for i,l in enumerate(b["lines"]):
   if not re.search(r"%stack\."+str(slot)+r"(?!\d)",l):continue
   m=re.search(r"debug-location !(\d+)",l);line=locations.get(int(m[1])) if m else None
   sites.append(dict(block=n,index=i,operation="store" if l.lstrip().startswith("ST") else "reload",instruction=l.strip(),generated_line=line,native_instruction=native.get(line)))
 counts=collections.Counter(t["operation"] for t in sites)
 sources=collections.Counter(t["native_instruction"] for t in sites if t["native_instruction"])
 result.append(dict(slot=slot,bytes=8,counts=dict(counts),native_sources=[dict(instruction=k,references=v) for k,v in sources.most_common()],sites=sites))
Path("/workspaces/kprog-raw/xsweeprest8/private-spill-inventory.json").write_text(json.dumps(dict(request="post-MtIuQx",source_commit="64fe9a129d4e9ccd0e35ae0b7c33ab6f352c35fb",slots=result),indent=2))
for r in result:print(r["slot"],r["counts"],"sources",len(r["native_sources"]),r["native_sources"][:1])
