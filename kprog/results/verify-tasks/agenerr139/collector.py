from pathlib import Path
import datetime,os,signal,subprocess,time,traceback
R=Path('/workspaces/kprog-raw/agenerr139')
deadline=datetime.datetime.fromisoformat((R/'deadline.txt').read_text().strip()).timestamp()
try:
 while not (R/'agenerr139-diagnostic-result.tar.gz').exists():
  if time.time()>deadline:
   (R/'collection.timeout').write_text('Archive not received before finite deadline; inspect queued relay request and remote worker before dispatching any new diagnostic.\n')
   break
  time.sleep(5)
 else:
  for name in ['analyze.py','loop_analysis.py']:
   with (R/(name+'.log')).open('w') as log:subprocess.run(['python3',str(R/name)],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,check=True)
  (R/'collection.done').write_text('Source identity, whole-run coverage and natural-loop analysis complete.\n')
except Exception:
 (R/'collection.error').write_text(traceback.format_exc())
finally:
 try:
  server_pid=int((R/'server.pid').read_text())
  command=Path('/proc')/str(server_pid)/'cmdline'
  if command.exists() and str(R/'server.py').encode() in command.read_bytes():os.kill(server_pid,signal.SIGTERM)
 except ProcessLookupError:pass
 subprocess.run(['python3',str(R/'report.py')],stdin=subprocess.DEVNULL,check=True)
 (R/'collection-message.txt').write_text('Record Tracee post-xKDiTz diagnostic collection outcome\n')
 with (R/'collection-commit.log').open('w') as log:
  result=subprocess.run(['/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh','agenerr139',str(R/'collection-message.txt'),*[str(p.relative_to('/workspaces/repository')) for p in sorted(Path('/workspaces/repository/kprog/results/verify-tasks/agenerr139').iterdir()) if p.is_file()]],cwd='/workspaces/repository',stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
 (R/'collection-commit.exit').write_text(str(result.returncode)+'\n')
 if result.returncode==0:
  (R/'collection-head.txt').write_text(subprocess.check_output(['git','rev-parse','HEAD'],cwd='/workspaces/repository',stdin=subprocess.DEVNULL).decode())
