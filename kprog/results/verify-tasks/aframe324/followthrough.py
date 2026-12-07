from pathlib import Path
import subprocess, json, traceback, time
R=Path('/workspaces/kprog-raw/aframe324')
C=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
W=Path('/var/tmp/kprog-worktrees/kprog-aframe324')
status={"candidate":subprocess.check_output(['git','-C',str(W),'rev-parse','HEAD'],stdin=subprocess.DEVNULL,text=True).strip()}
try:
 for name in ['check_generated.py','analyze_frames.py','package.py']:
  subprocess.run(['python3',str(R/name)],stdin=subprocess.DEVNULL,check=True)
 checks=json.loads((R/'generated-checks.json').read_text())
 status['checks']=checks
 row=(R/'requests.tsv').read_text().strip().split('\t')
 generated=json.loads((R/'generated'/(row[0]+'-'+row[2])/'gen.json').read_text())
 status['source_commit']=generated.get('source_commit')
 if checks['rounded_chain']>512:
  status['status']='above frame limit; unloaded'
  subprocess.run(['bash',str(C/'wt.sh'),'drop','aframe324'],stdin=subprocess.DEVNULL,check=True)
  status['cleanup']='saved and dropped'
 elif (R/'jobs.json').exists():
  server=subprocess.Popen(['python3',str(R/'server.py')],stdin=subprocess.DEVNULL,stdout=(R/'server.log').open('ab'),stderr=subprocess.STDOUT,start_new_session=True)
  (R/'server.pid').write_text(str(server.pid)+'\n')
  request=C/'spark-relay/req/aframe324-001.sh'
  request.write_bytes((R/'relay-load.sh').read_bytes())
  status.update(status='first load dispatched',server_pid=server.pid,relay_request=str(request))
 elif (R/'reuse.json').exists():status['status']='same B; retained verdict without load'
 else:status.update(status='claim completed; see claim.json')
except BaseException:status.update(status='followthrough error',error=traceback.format_exc())
status['finished']=time.time()
(R/'completion.json').write_text(json.dumps(status,indent=2)+'\n')
print(json.dumps(status),flush=True)
