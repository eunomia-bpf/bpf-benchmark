import sys,gzip,json,subprocess,time
from pathlib import Path
sys.path.insert(0,"/var/tmp/kprog-worktrees/kprog-xframe69/kprog")
import verifier_shaping as v
r=Path("/workspaces/kprog-raw/xframe69");s=Path("/var/tmp/kprog-tmp/xframe69");start=time.time()
p=next(Path("/workspaces/kprog-raw/xframe67/mir").glob("*/*.before.mir.gz"))
with gzip.open(p,"rt") as f: text=f.read()
docs=text.split("\n---\n");del text
changes=[]
for i,d in enumerate(docs):
 if "body:             |" not in d:continue
 d,c=v.rematerialize_frame_values(d);changes.append(dict(stage="rematerialize",changes=c))
 (r/"reuse-progress.json").write_text(json.dumps(changes,indent=2))
 d,c=v.reuse_frame_storage(d);changes.append(dict(stage="reuse",changes=c));docs[i]=d
 (r/"reuse-progress.json").write_text(json.dumps(changes,indent=2))
(s/"reused.mir").write_text("\n---\n".join(docs));del docs,d
(r/"reuse-summary.json").write_text(json.dumps(dict(seconds=time.time()-start,changes=changes),indent=2))
command=["llc-18","-O1","-march=bpf","-mcpu=v4","-bpf-stack-size=4096","-start-before=prologepilog","-stop-after=prologepilog",str(s/"reused.mir"),"-o",str(s/"layout.mir")]
with (r/"layout.log").open("w") as log:q=subprocess.run(command,stdin=subprocess.DEVNULL,stdout=log,stderr=log)
(r/"layout.exit").write_text(str(q.returncode)+"\n")
if q.returncode:raise SystemExit(q.returncode)
import re
with (s/"layout.mir").open() as f:sizes=[int(m[1]) for l in f if (m:=re.match(r"  stackSize: +(\d+)",l))]
(r/"reuse-frames.json").write_text(json.dumps(dict(frames=sizes,seconds=time.time()-start),indent=2))
(r/"measurement.finished").write_text(str(time.time())+"\n")
