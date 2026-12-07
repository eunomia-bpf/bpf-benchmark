from pathlib import Path
import os,signal,subprocess,time
R=Path('/workspaces/kprog-raw/agenerr130');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
archive=R/'agenerr130-diagnostic-result.tar.gz';deadline=time.monotonic()+1200
while not archive.exists() and time.monotonic()<deadline:time.sleep(10)
if archive.exists():
 with (R/'analysis.log').open('w') as f:
  p=subprocess.run(['python3',str(R/'analyze.py')],stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
 (R/'analysis.exit').write_text(str(p.returncode)+'\n')
 pid=int((R/'server.pid').read_text());cmd=Path(f'/proc/{pid}/cmdline')
 if cmd.exists() and str(R/'server.py').encode() in cmd.read_bytes():os.kill(pid,signal.SIGTERM)
 (R/'server-stopped').write_text(str(pid)+'\n')
else:(R/'collector-timeout').write_text('20-minute deadline reached; retain the existing relay request and remote outputs.\n')
while not (R/'initial-commit.done').exists() and time.monotonic()<deadline:time.sleep(1)
subprocess.run(['python3',str(R/'report.py')],stdin=subprocess.DEVNULL,check=True)
msg=R/'collection-message.txt';msg.write_text('Record whole-run instruction-counter collection for post-xKDiTz\n')
paths=[str(p.relative_to('/workspaces/repository')) for p in sorted(Path('/workspaces/repository/kprog/results/verify-tasks/agenerr130').iterdir()) if p.is_file()]
with (R/'collection-commit.log').open('w') as f:
 p=subprocess.run(['bash',str(C/'csub/commit.sh'),'agenerr130-collection',str(msg),*paths],stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
(R/'collector.done').write_text('commit exit '+str(p.returncode)+'\n')
