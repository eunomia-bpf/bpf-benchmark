from pathlib import Path
import time,os,signal,json,subprocess
R=Path('/workspaces/kprog-raw/xspill')
while True:
 p=R/'post-EFJCpH-options.json'
 try:done=p.exists() and len(json.loads(p.read_text()))==8
 except json.JSONDecodeError:done=False
 if done:break
 time.sleep(3)
root=int((R/'probe.pid').read_text())
children=[]
for p in Path('/proc').iterdir():
 if not p.name.isdigit():continue
 try:parent=int((p/'stat').read_text().split(') ')[1].split()[1])
 except (OSError,ValueError,IndexError):continue
 if parent==root:children.append(int(p.name))
if children:
 print('Existing primary probe continues with active children',children,flush=True)
else:
 try:os.kill(root,signal.SIGTERM)
 except ProcessLookupError:pass
 with (R/'probe-resumed.log').open('w') as f:
  p=subprocess.Popen(['taskset','-c','8-19','python3',str(R/'probe.py')],stdout=f,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,start_new_session=True)
 (R/'probe.pid').write_text(str(p.pid)+'\n');(R/'probe-restarted.txt').write_text('Primary measurement resumed from completed option records; stable JnVyYp BC; frame-accounting cap 65536 for MIR only.\n')
 print('Primary probe resumed',p.pid,flush=True)
