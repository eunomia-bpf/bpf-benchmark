from pathlib import Path
import datetime,json,subprocess,time,traceback,shutil,sys
R=Path('/workspaces/kprog-raw/atetframe336')
C=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
W=Path('/var/tmp/kprog-worktrees/kprog-atetframe336')
D=Path('/workspaces/repository/kprog/results/verify-tasks/atetframe336')
DEADLINE=time.time()+1800
STATE={'state':'generation running','tetragon':'0/1','next':'Read completion.done and completion-state.json. Otherwise read generate.rc and completion.log; resume the first incomplete stage without repeating claims or loads.'}

def run(args,name):
 with (R/name).open('w') as f:
  p=subprocess.run(args,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
 if p.returncode:raise RuntimeError(name+' exit '+str(p.returncode))

def ready(p):
 while not p.exists():
  if time.time()>DEADLINE:raise TimeoutError('Completion deadline; resume missing stage only')
  time.sleep(3)

def save():
 from runpy import run_path
 run_path(str(R/'save-receipt.py'))['save'](STATE)


def finish():
 ready(R/'receipt.ready');ready(R/'generate.rc')
 if (R/'generate.rc').read_text().strip()!='0':raise RuntimeError('generation failed; read generate.log')
 for name in ('frame.py','check-frame-chain.py'):
  try:run(['python3',str(R/name)],name+'.log')
  except RuntimeError:
   if (R/'frame-unloaded.json').exists():
    STATE.update(state='frame recorded; unloaded',details=(R/'frame-unloaded.json').read_text(),next='Reduce the measured rounded frame chain to at most 512 B preserving native semantics.')
    run(['bash',str(C/'wt.sh'),'drop','atetframe336'],'drop.log');return
   raise
 if not (R/'candidate-comparisons.json').exists():run(['python3',str(R/'prepare-candidate.py')],'prepare.log')
 record=json.loads((R/'candidate-comparisons.json').read_text())[0]
 if record['claim_exit']==1 and record['comparison'].startswith('different'):
  ready(R/'atetframe336-001-result.tar.gz')
  if not (R/'load-results.json').exists():run(['python3',str(R/'collect.py')],'collect.py.log')
  for name in ('map-verdict.py','loop-evidence.py'):run(['python3',str(R/name)],name+'.log')
  verdict=json.loads((R/'load-results.json').read_text())[0]['status']
  STATE.update(state='changed B first verdict recorded',details=(R/'post-BZEDvA.context.vlog.txt').read_text().strip())
 elif record['claim_exit']==0:
  verdict=record['retained']['verdict'];STATE.update(state='retained verdict reused; zero loads',details=json.dumps({k:record.get(k) for k in ('comparison','source_commit')})+'; '+json.dumps({k:record['retained'].get(k) for k in ('verdict','task','log')}))
  retained_log=record['retained'].get('log')
  if retained_log:
   if retained_log.startswith('/workspaces/kprog-raw/atetframe322/'):
    shutil.copyfile(R/'predecessor-vlog.txt',R/'post-BZEDvA.context.vlog.txt')
   else:
    run(['python3',str(C/'tools/vlog.py'),retained_log],'post-BZEDvA.context.vlog.txt')
   for name in ('map-verdict.py','loop-evidence.py'):run(['python3',str(R/name)],name+'.log')
 elif record['comparison'].startswith('same'):
  verdict='same';STATE.update(state='same bytecode; zero loads',details=json.dumps(record))
 else:
  verdict='busy';STATE.update(state='busy reservation; zero loads',details=json.dumps(record))
 if verdict=='accepted':
  run(['bash',str(C/'wt.sh'),'land','atetframe336'],'land.log')
  STATE.update(state='accepted and landed',tetragon='1/1',next='Named request accepted; coordinator census records application-wide counts at landed source.')
  STATE['details']+='; '+(R/'land.log').read_text()[-400:]
 else:
  STATE['next']='Read candidate-instruction-evidence.json and candidate-loop-evidence.json alongside lowering-evidence.json. Compare the first refusal and processed/jump counts with retained B94606/P0x1b70/4552149 and B94623/P0x1b70/4715861. Continue with native X9 map-pointer reconstruction from X20+X8 if the measured states still carry X9 independently, preserving ordered reads, NZCV, full-width arithmetic and a frame chain at most 512 B. Reuse the completed predecessor capture. Busy reservations require the owner verdict without a new claim or load.'
  run(['bash',str(C/'wt.sh'),'drop','atetframe336'],'drop.log')
  STATE['state']+='; committed candidate saved and worktree removed'
 if Path('/var/tmp/kprog-tmp/atetframe336').exists():shutil.rmtree('/var/tmp/kprog-tmp/atetframe336')

if __name__=='__main__':
 if '--snapshot' in sys.argv:
  save();sys.exit(0)
 try:finish()
 except Exception:
  err=traceback.format_exc();(R/'completion-error.txt').write_text(err)
  STATE.update(state='continuation required',details=err[-1200:],next='Read completion-error.txt and retained outputs. Resume the first incomplete stage only, without repeating a completed claim or load. Candidate 2e673d3b09 and its restored parents remain in the object store.')
 finally:
  if W.exists() and (R/'generate.rc').exists() and not (R/'land.log').exists():
   try:run(['bash',str(C/'wt.sh'),'drop','atetframe336'],'drop-after-error.log')
   except Exception:STATE['details']=STATE.get('details','')+'; inspect drop-after-error.log'
 save()
 (R/'completion.done').write_text(datetime.datetime.now(datetime.timezone.utc).isoformat()+'\n')
