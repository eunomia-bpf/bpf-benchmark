from pathlib import Path
import time,subprocess,os,signal,traceback
R=Path('/workspaces/kprog-raw/aframe237');deadline=time.monotonic()+1200
try:
 while not (R/'aframe237-setup3-diagnostic-result.tar.gz').exists():
  if time.monotonic()>deadline:(R/'collection3-timeout').write_text('20-minute collection deadline reached\n');break
  time.sleep(10)
 if (R/'aframe237-setup3-diagnostic-result.tar.gz').exists():
  with (R/'analysis3.log').open('w') as f:subprocess.run(['python3',str(R/'analyze.py')],stdout=f,stderr=subprocess.STDOUT,check=True,stdin=subprocess.DEVNULL)
except Exception:(R/'collection3-error.txt').write_text(traceback.format_exc())
finally:
 pid=int((R/'server.pid').read_text())
 try:
  if str(R/'server.py').encode() in Path(f'/proc/{pid}/cmdline').read_bytes():os.kill(pid,signal.SIGTERM)
 except FileNotFoundError:pass
 subprocess.run(['python3',str(R/'report.py')],stdin=subprocess.DEVNULL)
 (R/'complete3-message.txt').write_text('Record instruction diagnostic collection and coverage\n')
 repo=Path('/workspaces/repository');dest=repo/'kprog/results/verify-tasks/aframe237'
 paths=[str(p.relative_to(repo)) for p in sorted(dest.iterdir()) if p.is_file()]
 args=['/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh','aframe237',str(R/'complete3-message.txt'),*paths]
 with (R/'complete3-commit.log').open('w') as f:subprocess.run(args,cwd=str(repo),stdout=f,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL)
 (R/'collect3.done').write_text('complete\n')
