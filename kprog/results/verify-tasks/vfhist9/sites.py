import sys,json,re,time
from pathlib import Path
sys.path.insert(0,"/var/tmp/kprog-worktrees/kprog-vfhist9/kprog")
import frame_webs
clique=json.loads(Path("/workspaces/kprog-raw/vfhist8/clique.json").read_text())
ids={w["web"] for w in clique["webs"]};records=[]
def trace(frame,event,arg):
 if frame.f_code.co_name=="pack_frame_webs" and event=="line" and frame.f_lineno==116:
  d=frame.f_locals;w=len(d["webs"])
  if w in ids:
   sites=[dict(block=n,index=i,store=st,off=off,width=width,instruction=d["blocks"][n]["lines"][i]) for n,i,st,off,width in d["group"]]
   records.append(dict(web=w,slot=d["slot"],sites=sites))
 return trace
print("start",flush=True)
sys.settrace(trace)
d=Path("/var/tmp/kprog-tmp/vfhist8/baseline.mir").read_text().split("\n---\n")
for doc in d:
 if "body:             |" in doc:frame_webs.pack_frame_webs(doc);break
sys.settrace(None)
Path("/workspaces/kprog-raw/vfhist9/clique-sites.json").write_text(json.dumps(records,indent=2))
print("done",len(records),flush=True)
