from pathlib import Path
import datetime,json,subprocess,time,traceback,shutil,sys
R=Path('/workspaces/kprog-raw/atetframe330')
C=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
W=Path('/var/tmp/kprog-worktrees/kprog-atetframe330')
D=Path('/workspaces/repository/kprog/results/verify-tasks/atetframe330')
DEADLINE=time.time()+1500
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
 D.mkdir(parents=True,exist_ok=True)
 (R/'completion-state.json').write_text(json.dumps(STATE,indent=2)+'\n')
 source=(R/'source-commit.txt').read_text().strip()
 jobs='; '.join(n+' PID '+(R/(n+'.pid')).read_text().strip() for n in ('generate','completion','capture-map','load-server') if (R/(n+'.pid')).exists())
 text=f'''atetframe330: preserve the native byte endpoint interval during iterator conversion.

Candidate commits, pending landing unless state below says landed:
{(R/'candidate-commits.txt').read_text().strip()}
Design: a once-verified, faithful ISA interpreter specialized to the target program (kprog/docs/design.md).
The exact endpoint min(X10,100) is converted through unsigned char before the iterator integer conversion. Its native value fits in one byte; ordered reads, registers, NZCV and exits remain unchanged.
Seven focused tests pass: unsigned endpoint values, modulo exit pairs, entry recognition, byte selection, and 180,992 ordered byte comparisons on each preprocessing path.

Predecessor a9e4ab1d51: refused B94622 / P0x1b70 after 4,683,121 processed instructions, 65,537 jumps; direct frame 464 B, rounded chain 480 B. Most-resumed branches B94620 and B94622 / P0x1b70 each have 5,128 visits; back edge B94674 has 5,127 visits. Earlier fc257c0106: refused B94611 / P0x1b70 / 4,377,546 processed / 65,537 jumps; most-resumed branches B94602 / P0x1b6c and B94611 / P0x1b70 each 5,137 visits. Previous 9076e5d87d: B94606 / P0x1b70 / 4,552,149 processed / 65,537 jumps. Previous 853c26a543: B94682 / P0x1bb8 / 4,405,273 processed / 65,537 jumps. The completed predecessor verdict was summarized once, with zero claims or loads.

State: {STATE['state']}
{STATE.get('details','')}
Named accepted/total before -> after: BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> {STATE['tetragon']}; Tracee 0/0 -> 0/0. Application totals come from the coordinator census.
Source and verification-tool commit: {source}
Exact next step: {STATE['next']}
Jobs: {jobs}. Generation began near 2026-12-07T13:43Z and is expected near 13:54Z; the completion deadline is near 14:08Z. The completion checks frames, compares with the most recent retained B using bsame.py, claims a changed B once, collects and indexes its first verdict, maps the refusal and most-resumed branches, and lands on acceptance or saves and removes the worktree on refusal.
Raw output: {R}/. Spark work directory: /home/yunwei37/kprog-verify/atetframe330. Relay request: spark-relay/req/atetframe330-1.sh. Transfer address: 10.42.1.20:57330.
'''
 for p in (D/'README.md',D/'result.md',C/'cx/atetframe330/result.md',C/'cxc/atetframe330/result.md'):
  p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text)
 names=['completion-state.json','source-commit.txt','candidate-commits.txt','byte-tests.log','predecessor-reuse.json','previous-candidate-instruction-evidence.json','previous-candidate-loop-evidence.json','previous-post-BZEDvA.context.vlog.txt','candidate-comparisons.json','candidate-frame-chain.json','candidate-frame-measurements.json','frame-evidence.json','candidate-instruction-evidence.json','candidate-loop-evidence.json','load-results.json','post-BZEDvA.context.vlog.txt','completion-error.txt','finish.py','land.log','drop.log','lowering-evidence.json']
 for name in names:
  if (R/name).exists():shutil.copyfile(R/name,D/name)
 (R/'receipt-message.txt').write_text('Record byte endpoint interval lowering and per-program verification progress\n')
 paths=[str(p.relative_to('/workspaces/repository')) for p in sorted(D.iterdir()) if p.is_file()]
 with (R/'receipt-commit.log').open('w') as log:
  p=subprocess.run(['bash',str(C/'csub/commit.sh'),'atetframe330',str(R/'receipt-message.txt'),*paths],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
 if p.returncode not in (0,2,3):raise RuntimeError('Receipt commit exit '+str(p.returncode))
 if p.returncode==3:(R/'receipt-push-pending.txt').write_text('Receipt committed; read receipt-commit.log for push status.\n')

def finish():
 ready(R/'receipt.ready');ready(R/'generate.rc')
 if (R/'generate.rc').read_text().strip()!='0':raise RuntimeError('generation failed; read generate.log')
 for name in ('frame.py','check-frame-chain.py'):
  try:run(['python3',str(R/name)],name+'.log')
  except RuntimeError:
   if (R/'frame-unloaded.json').exists():
    STATE.update(state='frame recorded; unloaded',details=(R/'frame-unloaded.json').read_text(),next='Reduce the measured rounded frame chain to at most 512 B preserving native semantics.')
    run(['bash',str(C/'wt.sh'),'drop','atetframe330'],'drop.log');return
   raise
 if not (R/'candidate-comparisons.json').exists():run(['python3',str(R/'prepare-candidate.py')],'prepare.log')
 record=json.loads((R/'candidate-comparisons.json').read_text())[0]
 if record['claim_exit']==1 and record['comparison'].startswith('different'):
  ready(R/'atetframe330-001-result.tar.gz')
  if not (R/'load-results.json').exists():run(['python3',str(R/'collect.py')],'collect.py.log')
  for name in ('map-verdict.py','loop-evidence.py'):run(['python3',str(R/name)],name+'.log')
  verdict=json.loads((R/'load-results.json').read_text())[0]['status']
  STATE.update(state='changed B first verdict recorded',details=(R/'post-BZEDvA.context.vlog.txt').read_text().strip())
 elif record['claim_exit']==0:
  verdict=record['retained']['verdict'];STATE.update(state='retained verdict reused; zero loads',details=json.dumps({k:record.get(k) for k in ('comparison','source_commit')})+'; '+json.dumps({k:record['retained'].get(k) for k in ('verdict','task','log')}))
 elif record['comparison'].startswith('same'):
  verdict='same';STATE.update(state='same bytecode; zero loads',details=json.dumps(record))
 else:
  verdict='busy';STATE.update(state='busy reservation; zero loads',details=json.dumps(record))
 if verdict=='accepted':
  run(['bash',str(C/'wt.sh'),'land','atetframe330'],'land.log')
  STATE.update(state='accepted and landed',tetragon='1/1',next='Named request accepted; coordinator census records application-wide counts at landed source.')
  STATE['details']+='; '+(R/'land.log').read_text()[-400:]
 else:
  STATE['next']='Read candidate-instruction-evidence.json and candidate-loop-evidence.json. Compare its first refusal, P mapping, processed count, jump count and most-resumed branches with a9e4ab1d51 B94622 / P0x1b70 / 4683121 / 65537 and fc257c0106 B94611 / P0x1b70 / 4377546 / 65537 and 9076e5d87d B94606 / P0x1b70 / 4552149 / 65537. Continue at the measured instruction preserving native semantics. For a busy reservation, read the owner verdict without another load.'
  run(['bash',str(C/'wt.sh'),'drop','atetframe330'],'drop.log')
  STATE['state']+='; committed candidate saved and worktree removed'
 if Path('/var/tmp/kprog-tmp/atetframe330').exists():shutil.rmtree('/var/tmp/kprog-tmp/atetframe330')

if __name__=='__main__':
 if '--snapshot' in sys.argv:
  save();sys.exit(0)
 try:finish()
 except Exception:
  err=traceback.format_exc();(R/'completion-error.txt').write_text(err)
  STATE.update(state='continuation required',details=err[-1200:],next='Read completion-error.txt and retained outputs. Resume the first incomplete stage only, without repeating a completed claim or load. Candidate c0fa419b47 and its restored parents remain in the object store.')
 finally:
  if W.exists() and (R/'generate.rc').exists() and not (R/'land.log').exists():
   try:run(['bash',str(C/'wt.sh'),'drop','atetframe330'],'drop-after-error.log')
   except Exception:STATE['details']=STATE.get('details','')+'; inspect drop-after-error.log'
 save()
 (R/'completion.done').write_text(datetime.datetime.now(datetime.timezone.utc).isoformat()+'\n')
