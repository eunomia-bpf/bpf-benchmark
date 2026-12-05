import sys,json,re,subprocess
from pathlib import Path
r=Path('/workspaces/kprog-raw/xtetlimit41')
g=next(Path('/var/tmp/kprog-tmp/xtetlimit41/baseline').glob('*/generated'))
p=g/'trusted_x86.bpf.packed.mir'; f=g/'trusted_x86.bpf.allocated.mir'
subprocess.run(['llc-18','-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-start-before=prologepilog','-stop-after=prologepilog',str(p),'-o',str(f)],stdin=subprocess.DEVNULL,check=True)
s=f.read_text(); head,body=s.rsplit('body:             |',1)
defs=list(re.finditer(r'^  - \{ id: (\d+),.*?\}',head,re.M|re.S))
slots=[dict(id=int(m[1]),declaration=m[0]) for m in defs if re.search(r'offset: -52[08]\b',m[0])]
raw=p.read_text();_,pb=raw.rsplit('body:             |',1)
for slot in slots:
 decls=list(re.finditer(r'^  - \{ id: (\d+),.*?\}',raw.rsplit('body:             |',1)[0],re.M|re.S)); sid=int(decls[slot['id']][1]); slot['original_id']=sid; lines=pb.splitlines();refs=[i for i,l in enumerate(lines) if re.search(r'%stack\.'+str(sid)+r'(?!\d)',l)]
 slot['references']=[dict(line=i+1,text=lines[i],preceding=lines[max(0,i-7):i]) for i in refs]
 slot['reference_count']=len(refs)
d=dict(frames=re.findall(r'^  stackSize: +(\d+)$',s,re.M),slots=slots,mir=str(p),allocated=str(f))
r.joinpath('mir-slot-evidence.json').write_text(json.dumps(d,indent=2));print(json.dumps(dict(frames=d['frames'],slots=[dict(id=x['id'],references=x['reference_count']) for x in slots])))
