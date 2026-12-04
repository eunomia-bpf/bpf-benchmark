from pathlib import Path
import subprocess,sys
W=Path('/var/tmp/kprog-worktrees/kprog-xregress8');R=Path('/workspaces/kprog-raw/xregress8');rev=sys.argv[1]
for p in (R/'snapshot-paths.txt').read_text().splitlines():
 out=subprocess.run(['git','-C',str(W),'show',rev+':'+p],capture_output=True)
 f=W/p
 if out.returncode==0:f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(out.stdout)
 elif f.exists():f.unlink()
(R/'active-snapshot.txt').write_text(rev+'\n')
