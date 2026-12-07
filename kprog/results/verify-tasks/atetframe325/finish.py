from pathlib import Path
import datetime,json,subprocess,time,traceback,shutil,sys
R=Path('/workspaces/kprog-raw/atetframe325')
C=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
W=Path('/var/tmp/kprog-worktrees/kprog-atetframe325')
D=Path('/workspaces/repository/kprog/results/verify-tasks/atetframe325')
DEADLINE=time.time()+1500
STATE={'state':'generation running','tetragon':'0/1','next':'Read completion.done and completion-state.json. If absent, read generate.rc and completion.log. Resume only the first incomplete stage; do not repeat a claim or load.'}

def run(args,name):
 with (R/name).open('w') as f:
  p=subprocess.run(args,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
 if p.returncode:raise RuntimeError(name+' exit '+str(p.returncode))

def ready(p):
 while not p.exists():
  if time.time()>DEADLINE:raise TimeoutError('Completion deadline; resume missing step only')
  time.sleep(3)

def save():
 D.mkdir(parents=True,exist_ok=True)
 (R/'completion-state.json').write_text(json.dumps(STATE,indent=2)+'\n')
 source=(R/'source-commit.txt').read_text().strip()
 jobs='; '.join(n+' PID '+(R/(n+'.pid')).read_text().strip() for n in ('generate','completion','capture-map','load-server') if (R/(n+'.pid')).exists())
 text=f'''atetframe325: unsigned arithmetic for the native byte comparison endpoint.

Candidate commits (production and focused tests; pending landing):
44ae8401fe Carry native byte-comparison lowering into the next return-tag step (restored 124504ba78).
f33a07fb76 Keep the saved link-register tag independent of sibling frame tags (restored b2c5396e9f).
060aab9db5 Express native byte case selection with equivalent arithmetic (restored 1c9d3ac214).
b68e90d55a Hoist the invariant native byte comparison equality bound (restored cf41b8a5d5).
789a8f930a Use the remaining native length for the byte search exit (restored 9076e5d87d).
{source} Compute the native byte comparison endpoint with unsigned arithmetic.
Design: a once-verified, faithful ISA interpreter specialized to the target program (kprog/docs/design.md).

Retained B at 853c26a543: refused at B94682 / P0x1bb8 after 4,405,273 processed instructions and 65,537 jumps.
Retained B at b3dc2b98df: refused at B94607 / P0x1b70 after 4,291,128 processed instructions and 65,537 jumps.
Retained B at 9076e5d87d: refused at B94606 / P0x1b70 after 4,552,149 processed instructions and 65,537 jumps; direct frame 464 B, rounded chain 480 B. Read its completed pipeline once; zero repeated claims or loads.
The measured instruction computes min(X10,100). For unsigned a, (~a & (a-100)) >> 63 is the subtraction borrow bit: it is one precisely for a<100, including across bit 63. Its negation selects exactly a or 100. The candidate preserves the endpoint, numeric iteration positions, native memory order, registers, NZCV and exits.
Seven focused tests pass: 10,209 endpoint values, 10,121 modulo exit pairs, shape and outside-entry coverage, all 256 case selections, and 180,992 ordered byte comparisons on each preprocessing path.

State: {STATE['state']}
{STATE.get('details','')}
Named counts (accepted/total): BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> {STATE['tetragon']}; Tracee 0/0 -> 0/0. Application-wide counts come from the coordinator census.
Source and verification-tool commit: {source}
Exact next step: {STATE['next']}
Jobs: {jobs}. Generation began near 2026-12-07T12:55Z and is expected near 13:06Z; completion deadline near 13:23Z. The detached completion checks frames, compares with bsame, reserves a changed B once, collects and indexes its first verdict, maps the first refusal and jump count, lands on acceptance, otherwise saves and removes the worktree, then commits the receipt.
Raw output: {R}/.
'''
 for p in (D/'README.md',D/'result.md',C/'cx/atetframe325/result.md',C/'cxc/atetframe325/result.md'):
  p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text)
 names=['completion-state.json','source-commit.txt','byte-tests.log','countdown-tests.log','previous-candidate-instruction-evidence.json','previous-candidate-loop-evidence.json','previous-post-BZEDvA.context.vlog.txt','candidate-comparisons.json','candidate-frame-chain.json','candidate-frame-measurements.json','frame-evidence.json','candidate-instruction-evidence.json','candidate-loop-evidence.json','load-results.json','post-BZEDvA.context.vlog.txt','completion-error.txt','finish.py','land.log','drop.log','lowering-evidence.json']
 for name in names:
  if (R/name).exists():shutil.copyfile(R/name,D/name)
 (R/'receipt-message.txt').write_text('Record native unsigned endpoint lowering and per-program verification progress\n')
 paths=[str(p.relative_to('/workspaces/repository')) for p in sorted(D.iterdir()) if p.is_file()]
 with (R/'receipt-commit.log').open('w') as log:
  p=subprocess.run(['bash',str(C/'csub/commit.sh'),'atetframe325',str(R/'receipt-message.txt'),*paths],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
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
    run(['bash',str(C/'wt.sh'),'drop','atetframe325'],'drop.log');return
   raise
 run(['python3',str(R/'prepare-candidate.py')],'prepare.log')
 record=json.loads((R/'candidate-comparisons.json').read_text())[0]
 if record['claim_exit']==1 and record['comparison'].startswith('different'):
  ready(R/'atetframe325-001-result.tar.gz')
  for name in ('collect.py','map-verdict.py','loop-evidence.py'):run(['python3',str(R/name)],name+'.log')
  verdict=json.loads((R/'load-results.json').read_text())[0]['status']
  STATE.update(state='changed B first verdict recorded',details=(R/'post-BZEDvA.context.vlog.txt').read_text().strip())
 elif record['claim_exit']==0:
  verdict=record['retained']['verdict'];STATE.update(state='retained verdict reused; zero loads',details=json.dumps(record))
 elif record['comparison'].startswith('same'):
  verdict='same';STATE.update(state='same bytecode; zero loads',details=json.dumps(record))
 else:
  verdict='busy';STATE.update(state='busy reservation; zero loads',details=json.dumps(record))
 if verdict=='accepted':
  run(['bash',str(C/'wt.sh'),'land','atetframe325'],'land.log')
  STATE.update(state='accepted and landed',tetragon='1/1',next='Named request accepted; coordinator census records application-wide counts at landed source.')
  STATE['details']+='; '+(R/'land.log').read_text()[-400:]
 else:
  STATE['next']='Read candidate-instruction-evidence.json and candidate-loop-evidence.json; compare the first refusal, P mapping, processed and jump counts with B94606 / P0x1b70 / 4552149 / 65537 and B94682 / P0x1bb8 / 4405273 / 65537. Continue at the measured instruction preserving native semantics. If reserved elsewhere, read the owner verdict without another load.'
  run(['bash',str(C/'wt.sh'),'drop','atetframe325'],'drop.log')
  STATE['state']+='; committed candidate saved and worktree removed'

if __name__=='__main__':
 if '--snapshot' in sys.argv:
  save();sys.exit(0)
 try:finish()
 except Exception:
  err=traceback.format_exc();(R/'completion-error.txt').write_text(err)
  STATE.update(state='continuation required',details=err[-1200:],next='Read completion-error.txt and retained outputs. Resume the first incomplete step only; never repeat a completed claim or load. Candidate fc257c0106 and restored parents remain in the object store.')
 finally:
  if W.exists() and (R/'generate.rc').exists() and not (R/'land.log').exists():
   try:run(['bash',str(C/'wt.sh'),'drop','atetframe325'],'drop-after-error.log')
   except Exception:STATE['details']=STATE.get('details','')+'; inspect drop-after-error.log'
 save()
 (R/'completion.done').write_text(datetime.datetime.now(datetime.timezone.utc).isoformat()+'\n')
