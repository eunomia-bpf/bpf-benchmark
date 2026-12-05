import sys,gzip,json,inspect,time
from pathlib import Path
sys.path.insert(0,"/var/tmp/kprog-worktrees/kprog-xframe69/kprog")
import verifier_shaping as v
r=Path("/workspaces/kprog-raw/xframe69");start=time.time()
source=inspect.getsource(v.reuse_frame_storage)
source=source.replace("    for change in changed:head=head.replace(declarations[change['slot']],'',1)","    return dict(eligible=slots, sizes=sizes, colors=colors, mapping=mapping, full_degree_slots=[slots[i] for i,n in enumerate(neighbors) if n.bit_count()==len(slots)-1], degrees={slots[i]:n.bit_count() for i,n in enumerate(neighbors)}, max_live_entry=max(n.bit_count() for n in before.values()), max_live_exit=max(n.bit_count() for n in after.values()), peak_entry_blocks=sorted(before, key=lambda n:before[n].bit_count(), reverse=True)[:8])\n    for change in changed:head=head.replace(declarations[change['slot']],'',1)")
exec(source,v.__dict__)
p=next(Path("/workspaces/kprog-raw/xframe67/mir").glob("*/*.before.mir.gz"))
with gzip.open(p,"rt") as f:text=f.read()
for d in text.split("\n---\n"):
 if "body:             |" in d:report=v.reuse_frame_storage(d)
(r/"interference.json").write_text(json.dumps(dict(seconds=time.time()-start,report=report),indent=2)+"\n")
(r/"interference.finished").write_text(str(time.time())+"\n")
