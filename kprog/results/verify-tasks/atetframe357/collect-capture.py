from pathlib import Path
import subprocess,time,json,datetime
R=Path('/workspaces/kprog-raw/atetframe357')
archive=R/'atetframe357-diagnostic-result.tar.gz'
while not archive.exists():
 time.sleep(5)
 if (R/'capture-stop').exists():raise SystemExit(0)
for name in ['analyze.py','map-capture.py','analyze-heads.py']:
 p=subprocess.run(['python3',str(R/name)],stdin=subprocess.DEVNULL,capture_output=True,text=True)
 (R/(name+'.stdout')).write_text(p.stdout);(R/(name+'.stderr')).write_text(p.stderr)
 if p.returncode:
  (R/'capture-analysis.json').write_text(json.dumps(dict(state='analysis step failed',step=name,exit=p.returncode))+'\n');raise SystemExit(p.returncode)
(R/'capture-analysis.json').write_text(json.dumps(dict(state='complete',evidence=str(R/'measured-loop-evidence.json'),time=datetime.datetime.now(datetime.timezone.utc).isoformat()))+'\n')
