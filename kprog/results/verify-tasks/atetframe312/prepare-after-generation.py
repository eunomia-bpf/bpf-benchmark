from pathlib import Path
import subprocess,time,json,traceback
r=Path('/workspaces/kprog-raw/atetframe312')
def run(n):
 p=subprocess.run(['python3',str(r/n)],stdin=subprocess.DEVNULL,capture_output=True,text=True)
 (r/(n+'.stdout')).write_text(p.stdout);(r/(n+'.stderr')).write_text(p.stderr)
 if p.returncode:raise RuntimeError(n+' exit '+str(p.returncode))
try:
 while not (r/'generate.rc').exists():
  run('source-map.py');time.sleep(1)
 assert (r/'generate.rc').read_text().strip()=='0','generation failed'
 run('frame.py');run('check-frame-chain.py');run('prepare-candidate.py')
 (r/'prepare.done').write_text('complete\n')
except Exception:
 (r/'prepare.error').write_text(traceback.format_exc());raise
