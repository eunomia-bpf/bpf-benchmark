import sys,subprocess,re,json
from pathlib import Path
d=Path(sys.argv[1]);records=[]
for p in sorted((d/'mir').glob('*/*.mir')):
 out=p.with_name('after.mir')
 subprocess.run(['llc-18','-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-start-before=prologepilog','-stop-after=prologepilog',str(p),'-o',str(out)],stdin=subprocess.DEVNULL,check=True)
 text=out.read_text()
 frames=[{'name':n,'stackSize':int(size)} for n,size in re.findall(r'\nname: +([^\n]+).*?\n  stackSize: +(\d+)',text,re.S)]
 rec=dict(post=p.parent.name,frames=frames);print(rec);records.append(rec)
 out.unlink()
(d/'frames.json').write_text(json.dumps(records,indent=2))
