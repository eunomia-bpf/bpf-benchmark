import sys,json,re,subprocess,time
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-vfhist11/kprog')
import frame_webs
from frame_webs import pack_frame_webs
import gzip
original_place=frame_webs.place_frame_webs
def capture(webs,neighbors):
 with gzip.open("/workspaces/kprog-raw/vfhist11/interference.json.gz","wt") as f:json.dump(dict(webs=webs,neighbors=neighbors),f)
 print(json.dumps(dict(stage="placement",webs=len(webs))),flush=True)
 return original_place(webs,neighbors)

scratch=Path('/var/tmp/kprog-tmp/vfhist11'); raw=Path('/workspaces/kprog-raw/vfhist11')
s=Path('/var/tmp/kprog-tmp/vfhist8/baseline.mir');docs=s.read_text().split('\n---\n'); records=[]
for i,d in enumerate(docs):
 if 'body:             |' not in d:continue
 t=time.time();docs[i],r=pack_frame_webs(d);r['seconds']=time.time()-t;records.append(r)
 print(json.dumps({k:r[k] for k in ['web_count','extent','live_bytes','seconds','rematerialized'] if k in r}),flush=True)
p=scratch/'webs.mir';p.write_text('\n---\n'.join(docs))
(raw/'webs.json').write_text(json.dumps([{k:v for k,v in r.items() if k not in ['placement','slots']} for r in records],indent=2)+'\n')
f=scratch/'webs.frame.mir'
p=subprocess.run(['llc-18','-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-start-before=prologepilog','-stop-after=prologepilog',str(p),'-o',str(f)],stdin=subprocess.DEVNULL,capture_output=True,text=True)
(raw/'llc.log').write_text(p.stdout+p.stderr)
frames=list(map(int,re.findall(r'^  stackSize: +(\d+)',f.read_text(),re.M))) if f.exists() else []
(raw/'frames.json').write_text(json.dumps(dict(exit=p.returncode,frames=frames))+'\n');print(dict(exit=p.returncode,frames=frames),flush=True)
