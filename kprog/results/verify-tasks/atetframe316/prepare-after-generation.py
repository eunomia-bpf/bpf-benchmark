from pathlib import Path
import subprocess,time,traceback,json
r=Path('/workspaces/kprog-raw/atetframe316')
try:
 while not (r/'generate.rc').exists():time.sleep(3)
 assert (r/'generate.rc').read_text().strip()=='0','generation failed'
 for name in ['source-map.py','frame.py','check-frame-chain.py','prepare-candidate.py']:
  with (r/(name+'.stdout')).open('w') as o,(r/(name+'.stderr')).open('w') as e:
   p=subprocess.run(['python3',str(r/name)],stdin=subprocess.DEVNULL,stdout=o,stderr=e)
  if p.returncode:raise RuntimeError(name+' exit '+str(p.returncode))
 (r/'prepare.done').write_text('complete\n')
except Exception:(r/'prepare.error').write_text(traceback.format_exc())
