from pathlib import Path
import subprocess,json,time,traceback,os
R=Path('/workspaces/kprog-raw/atetframe238');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');W=Path('/var/tmp/kprog-worktrees/kprog-atetframe238')
def run(name,args):
 with (R/name).open('w') as out:p=subprocess.run(args,stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT)
 (R/(name+'.rc')).write_text(str(p.returncode)+'\n');return p.returncode
def state(name):
 (R/'pipeline-state.json').write_text(json.dumps(dict(state=name,pid=os.getpid(),utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())),indent=2)+'\n')
def wait_file(path,deadline):
 while not path.exists():
  if time.time()>deadline:raise TimeoutError(str(path))
  time.sleep(5)
try:
 state('generation');wait_file(R/'generate.rc',time.time()+1800)
 assert (R/'generate.rc').read_text().strip()=='0','generation failed'
 state('frame-and-comparison');assert run('frame.log',['python3',str(R/'frame.py')])==0,'frame measurement failed'
 frame=json.loads((R/'frame-evidence.json').read_text());key='arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA'
 assert run('preload-bsame.txt',['python3',str(C/'tools/bsame.py'),'/workspaces/kprog-raw/atetframe210/gen/'+key+'/trusted_arm64.bpf.o',str(R/'gen'/key/'trusted_arm64.bpf.o')]) in (0,1),'comparison failed'
 assert run('latest-bsame.txt',['python3',str(C/'tools/bsame.py'),'/workspaces/kprog-raw/atetframe237/gen/'+key+'/trusted_arm64.bpf.o',str(R/'gen'/key/'trusted_arm64.bpf.o')]) in (0,1),'latest comparison failed'
 if frame['deepest_direct_access'] < -512:
  state('frame-exceeds-512');accepted=False
 else:
  assert run('prepare.log',['python3',str(R/'prepare-candidate.py')])==0,'preparation failed'
  records=json.loads((R/'candidate-comparisons.json').read_text());claims=[v['claim_exit'] for v in records]
  if 1 in claims:
   state('load-started');wait_file(R/'atetframe238-001-result.tar.gz',time.time()+1500)
   assert run('collection.log',['python3',str(R/'collect.py')])==0,'collection failed'
   verdicts=json.loads((R/'load-results.json').read_text());accepted=all(v['status']=='accepted' for v in verdicts)
  elif 3 in claims:
   state('busy');raise RuntimeError('B/context reserved by another task; no load started')
  else:accepted=all(v.get('retained',{}).get('verdict')=='accepted' for v in records)
 state('land' if accepted else 'save-and-drop')
 action='land' if accepted else 'drop'
 assert run('worktree-finish.log',['bash',str(C/'wt.sh'),action,'atetframe238'])==0,'worktree finish failed'
 landed_commit=None
 if accepted:
  import re
  match=re.search(r'landed ([0-9a-f]+)',(R/'worktree-finish.log').read_text());landed_commit=match.group(1) if match else None
 (R/'complete.json').write_text(json.dumps(dict(accepted=accepted,worktree=action,landed_commit=landed_commit,source_commit=(R/'source-commit.txt').read_text().strip(),state='complete'),indent=2)+'\n')
 state('complete')
except Exception:
 (R/'pipeline.error').write_text(traceback.format_exc())
 if W.exists() and (R/'generate.rc').exists():run('worktree-recovery.log',['bash',str(C/'wt.sh'),'drop','atetframe238'])
finally:
 if (R/'server.pid').exists():
  pid=int((R/'server.pid').read_text())
  try:
   cmd=Path('/proc')/str(pid)/'cmdline'
   if cmd.exists() and str(R/'server.py').encode() in cmd.read_bytes():os.kill(pid,15)
  except ProcessLookupError:pass
 run('completion-receipt.log',['python3',str(R/'write-receipt.py'),'final'])
