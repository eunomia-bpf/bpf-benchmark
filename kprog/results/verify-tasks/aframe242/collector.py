from pathlib import Path
import time,subprocess,os,signal
R=Path('/workspaces/kprog-raw/aframe242');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
archive=R/'aframe242-diagnostic-result.tar.gz';deadline=time.monotonic()+1200
try:
 while not archive.exists() and time.monotonic()<deadline:time.sleep(10)
 if archive.exists():
  with (R/'analysis.log').open('w') as f:
   p=subprocess.run(['python3',str(R/'analyze.py')],stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
  (R/'analysis.exit').write_text(str(p.returncode)+'\n')
 else:(R/'collector-timeout').write_text('20-minute archive collection deadline reached\n')
 subprocess.run(['python3',str(R/'report.py')],stdin=subprocess.DEVNULL,check=True)
 msg=R/'collection-message.txt';msg.write_text('Record processing-loop instruction counter collection for post-HZ4h1r\n')
 with (R/'collection-commit.log').open('w') as f:
  p=subprocess.run(['bash',str(C/'csub/commit.sh'),'aframe242-collection',str(msg),*[str(x.relative_to('/workspaces/repository')) for x in sorted(Path('/workspaces/repository/kprog/results/verify-tasks/aframe242').iterdir()) if x.is_file()]],stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
 (R/'collector.done').write_text('commit exit '+str(p.returncode)+'\n')
finally:
 pid=int((R/'server.pid').read_text());cmd=Path(f'/proc/{pid}/cmdline')
 if cmd.exists() and str(R/'server.py').encode() in cmd.read_bytes():os.kill(pid,signal.SIGTERM)
