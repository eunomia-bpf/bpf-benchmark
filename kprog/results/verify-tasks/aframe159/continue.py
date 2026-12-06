from pathlib import Path
import os,select,subprocess
r=Path('/workspaces/kprog-raw/aframe159')
pid=int((r/'generation.pid').read_text())
try:
 fd=os.pidfd_open(pid)
 select.select([fd],[],[])
 os.close(fd)
except ProcessLookupError:pass
assert (r/'generation.rc').read_text().strip()=='0','generation failed: see generation.log'
with (r/'load-next.log').open('xb') as f:
 p=subprocess.run(['python3',str(r/'load-next.py')],stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
p.check_returncode()
if (r/'retained-action.txt').exists():
 with (r/'finalize.log').open('xb') as f:
  subprocess.run(['python3',str(r/'finalize.py')],stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,check=True)
(r/'continue.done').write_text('comparison and first-load dispatch complete\n')
