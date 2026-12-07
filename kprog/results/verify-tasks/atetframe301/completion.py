from pathlib import Path
import time,subprocess,json,traceback
R=Path('/workspaces/kprog-raw/atetframe301');deadline=time.time()+1500
while time.time()<deadline:
 if (R/'atetframe301-diagnostic-result.tar.gz').exists():
  try:
   subprocess.run(['python3',str(R/'collect.py')],check=True,stdin=subprocess.DEVNULL)
   subprocess.run(['python3',str(R/'report.py'),'collected'],check=True,stdin=subprocess.DEVNULL)
   with (R/'completion-commit.log').open('w') as f:
    subprocess.run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh','atetframe301-complete',str(R/'completion-message.txt'),*[str(p.relative_to('/workspaces/repository')) for p in sorted(Path('/workspaces/repository/kprog/results/verify-tasks/atetframe301').iterdir()) if p.is_file()]],check=True,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
  except Exception:(R/'completion-error.txt').write_text(traceback.format_exc())
  break
 time.sleep(10)
else:(R/'completion-pending.txt').write_text('Collection deadline reached; inspect relay and Spark worker.log before another diagnostic.\n')
