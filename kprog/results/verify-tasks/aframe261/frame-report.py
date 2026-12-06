import subprocess,re,json
from pathlib import Path
r=Path('/workspaces/kprog-raw/aframe261');t=Path('/var/tmp/kprog-tmp/aframe261');src=t/'final-ordered.mir';dst=t/'final-frames.mir'
assert src.exists(), 'read final-ordered.mir from generation before measuring frames'
cmd=['llc-18','-O2','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-start-before=prologepilog','-stop-after=prologepilog',str(src),'-o',str(dst)]
with (r/'frame-build.log').open('w') as log:subprocess.run(cmd,stdin=subprocess.DEVNULL,stdout=log,stderr=log,check=True)
frames={};edges={}
for doc in dst.read_text().split('\n---\n'):
 name=re.search(r'^name:\s+[\'\"]?([^\s\'\"]+)',doc,re.M);size=re.search(r'^  stackSize:\s+(\d+)',doc,re.M)
 if not name or not size:continue
 n=name[1];z=int(size[1]);frames[n]=dict(bytes=z,rounded_bytes=(z+31)//32*32);edges[n]=[a or b for a,b in re.findall(r'CALL[^\n]*@(?:"([^\"]+)"|([\w.$]+))',doc)]
assert frames, 'no machine frame records'
def chain(n,seen=()):
 assert n not in seen, 'recursive machine call graph'
 return frames[n]['rounded_bytes']+max([chain(m,(*seen,n)) for m in edges[n] if m in frames] or [0])
report=dict(functions=frames,calls=edges,maximum_rounded_chain=max(chain(n) for n in frames))
if len(frames)>1:assert any(m in frames for ns in edges.values() for m in ns), 'machine calls require inspection'
(r/'frame-report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report));assert report['maximum_rounded_chain']<=512
