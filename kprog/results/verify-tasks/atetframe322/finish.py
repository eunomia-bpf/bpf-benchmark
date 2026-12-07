from pathlib import Path
import datetime,json,subprocess,time,traceback,shutil,sys
R=Path('/workspaces/kprog-raw/atetframe322')
C=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
W=Path('/var/tmp/kprog-worktrees/kprog-atetframe322')
D=Path('/workspaces/repository/kprog/results/verify-tasks/atetframe322')
STATE={'state':'generation running','tetragon':'0/1','next':'Read generate.rc; measure the frame, compare with the retained B at b3dc2b98df using bsame.py; claim only a different B and load it once. finish.py performs these steps.'}
DEADLINE=time.time()+1800

def run(args,name):
 with (R/name).open('w') as f:
  p=subprocess.run(args,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
 if p.returncode:raise RuntimeError(name+' exit '+str(p.returncode))

def ready(p):
 while not p.exists():
  if time.time()>DEADLINE:raise TimeoutError('Completion deadline; resume the missing step only')
  time.sleep(3)

def save():
 D.mkdir(parents=True,exist_ok=True)
 (R/'completion-state.json').write_text(json.dumps(STATE,indent=2)+'\n')
 source=(R/'source-commit.txt').read_text().strip()
 jobs='; '.join(n+' PID '+(R/(n+'.pid')).read_text().strip() for n in ('generate','completion','capture-map','load-server') if (R/(n+'.pid')).exists())
 text=f'''atetframe322: use the native remaining length for the enclosing byte search exit.

Candidate commits (production and focused tests):
124504ba78: Carry native byte-comparison lowering into the next return-tag step (restored 80643312ea).
b2c5396e9f: Keep the saved link-register tag independent of sibling frame tags (restored bb4ea008e3).
1c9d3ac214: Express native byte case selection with equivalent arithmetic (restored 72b9052bbe).
cf41b8a5d5: Hoist the invariant native byte comparison equality bound (restored b3dc2b98df).
{source}: Use the remaining native length for the byte search exit.
Design: a once-verified, faithful ISA interpreter specialized to the target program.

B at 6391bd5e8d: refused at B222136 / P0x1d48 after 2,797,109 processed; frame 472 B.
B at 853c26a543: refused at B94682 / P0x1bb8 after 4,405,273 processed; frame 464 B; 65,537 jumps.
B at 8d55453bb0: refused at B94639 / P0x1b70 after 4,626,261 processed; frame 464 B; 65,537 jumps.
B at b3dc2b98df: refused at B94607 (min(X10,100) at native P0x1b70) after 4,291,128 processed; frame 464 B, rounded chain 480 B; 65,537 jumps. Read the retained pipeline once; zero repeated claims or loads.
Its backward branch B94670 targets B94597, the enclosing search update at P0x1b5c. The retained trace shows X8 increasing (16019 at B94603) while X10 decreases. The source initializes X8=0 and X10=X24; their sum remains X24 modulo 64 bits. Candidate branches on X10==0 at native P0x1b6c and retains the original CMP X8,X24 for flags. The full prefix and byte loop, internal exits and outside entries are checked before matching. Recognition on the actual native proof succeeds (28 fused instructions).
Six focused tests pass: 10,121 boundary/random modulo pairs and external-entry/shape coverage, plus 180,992 ordered byte comparisons on each preprocessing path, registers, flags and all 256 byte case selections.

State: {STATE['state']}
{STATE.get('details','')}
Named counts (accepted/total): BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> {STATE['tetragon']}; Tracee 0/0 -> 0/0. Application-wide counts come from the coordinator census.
Source and verification-tool commit: {source}
Exact next step: {STATE['next']}
Jobs: {jobs}. Generation expected near 2026-12-07T12:53Z; completion deadline near 2026-12-07T13:15Z. Read completion.done and completion-state.json before resuming. The detached completion records the verdict, lands on acceptance, otherwise saves and removes the worktree, and commits the receipt.
Raw output: {R}/.
'''
 for p in (D/'README.md',D/'result.md',C/'cx/atetframe322/result.md',C/'cxc/atetframe322/result.md'):
  p.write_text(text)
 names=['completion-state.json','source-commit.txt','countdown-tests.log','byte-tests.log','candidate-commit.log','native-recognition.json','previous-candidate-instruction-evidence.json','previous-candidate-loop-evidence.json','previous-post-BZEDvA.context.vlog.txt','candidate-comparisons.json','candidate-frame-chain.json','candidate-frame-measurements.json','frame-evidence.json','candidate-instruction-evidence.json','candidate-loop-evidence.json','load-results.json','post-BZEDvA.context.vlog.txt','source-pc-map.json','completion-error.txt','finish.py']
 for name in names:
  if (R/name).exists():shutil.copyfile(R/name,D/name)
 (R/'receipt-message.txt').write_text('Record native search countdown lowering and per-program verification progress\n')
 paths=[str(p.relative_to('/workspaces/repository')) for p in sorted(D.iterdir()) if p.is_file()]
 with (R/'receipt-commit.log').open('w') as log:
  p=subprocess.run(['bash',str(C/'csub/commit.sh'),'atetframe322',str(R/'receipt-message.txt'),*paths],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
 if p.returncode not in (0,3):raise RuntimeError('Receipt commit exit '+str(p.returncode))
 if p.returncode==3:(R/'receipt-push-pending.txt').write_text('Receipt committed; read receipt-commit.log for push status.\n')

def finish():
 ready(R/'receipt.ready');ready(R/'generate.rc')
 if (R/'generate.rc').read_text().strip()!='0':raise RuntimeError('generation failed; read generate.log')
 for name in ('frame.py','check-frame-chain.py'):
  try:run(['python3',str(R/name)],name+'.log')
  except RuntimeError:
   if (R/'frame-unloaded.json').exists():
    STATE.update(state='frame recorded; unloaded',details=(R/'frame-unloaded.json').read_text(),next='Reduce the measured rounded frame chain to at most 512 B preserving native semantics.');return
   raise
 run(['python3',str(R/'prepare-candidate.py')],'prepare.log')
 record=json.loads((R/'candidate-comparisons.json').read_text())[0]
 if record['claim_exit']==1:
  ready(R/'atetframe322-001-result.tar.gz')
  for name in ('collect.py','map-verdict.py','loop-evidence.py'):run(['python3',str(R/name)],name+'.log')
  verdict=json.loads((R/'load-results.json').read_text())[0]['status']
  STATE.update(state='changed B first verdict recorded',details=(R/'post-BZEDvA.context.vlog.txt').read_text().strip())
 elif record['claim_exit']==0:
  verdict=record['retained']['verdict'];STATE.update(state='retained verdict reused; zero loads',details=json.dumps(record))
 else:
  verdict='busy';STATE.update(state='busy reservation; zero loads',details=json.dumps(record))
 if verdict=='accepted':
  run(['bash',str(C/'wt.sh'),'land','atetframe322'],'land.log')
  STATE.update(state='accepted and landed',tetragon='1/1',next='Named request accepted; coordinator census records application-wide counts at landed source.')
  STATE['details']+='; '+(R/'land.log').read_text()[-400:]
 else:
  STATE['next']='Read candidate-instruction-evidence.json and candidate-loop-evidence.json for the first refusal and P mapping. Compare the count and jumps with B94607 / P0x1b70 / 4291128 and B94682 / P0x1bb8 / 4405273. Continue at that measured instruction, preserving native flags, memory order and exits. For a busy reservation read its owner verdict without another load.'
  run(['bash',str(C/'wt.sh'),'drop','atetframe322'],'drop.log')
  STATE['state']+='; committed candidate saved and worktree removed'

if __name__=='__main__':
 if '--snapshot' in sys.argv:
  save();sys.exit(0)
 try:finish()
 except Exception:
  err=traceback.format_exc();(R/'completion-error.txt').write_text(err)
  STATE.update(state='continuation required',details=err[-1200:],next='Read completion-error.txt and retained output. Resume the first incomplete step only; never repeat a completed claim or load. Candidate 9076e5d87d and restored parents remain in the object store.')
 finally:
  if W.exists() and (R/'generate.rc').exists():
   try:run(['bash',str(C/'wt.sh'),'drop','atetframe322'],'drop-after-error.log')
   except Exception:STATE['details']=STATE.get('details','')+'; inspect drop-after-error.log'
 save()
 (R/'completion.done').write_text(datetime.datetime.now(datetime.timezone.utc).isoformat()+'\n')
