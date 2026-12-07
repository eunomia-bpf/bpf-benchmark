from pathlib import Path
import datetime,json,subprocess,time,traceback,shutil,sys
R=Path('/workspaces/kprog-raw/atetframe333')
C=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
W=Path('/var/tmp/kprog-worktrees/kprog-atetframe333')
D=Path('/workspaces/repository/kprog/results/verify-tasks/atetframe333')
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
 text=f'''atetframe333: retain the exact unsigned endpoint interval at iterator creation.

Candidate commits, pending landing unless the state below says landed:
{(R/'candidate-commits.txt').read_text().strip()}
Design: a faithful ISA interpreter specialized to the target program (kprog/docs/design.md).
Candidate 5a9e43ca8b expresses min(X10,100) as an unsigned conditional before integer conversion. Ordered reads, registers, NZCV and native exits remain as P specifies.
Seven focused tests pass, including the ordered-read/register/NZCV comparison on both preprocessing paths.

Retained predecessor c0fa419b47: refused B94623 / P0x1b70, processed 4715861, jump sequence 65537, direct frame 464 B and rounded chain 480 B. Its existing verdict was read once with zero claims or verdict loads.
One permitted diagnostic capture was collected, with the same final instruction and processed count; the indexed verdict remains unchanged. The full-state log is in diagnostic-evidence.tar.gz. Its shortened loader log lacks the final status text, while the full-state log retains the final refusal and counts.
The capture has 32740 visits to B94621 and B94623. At iterator creation R7 has endpoint interval 0..255 although P compares X10 against byte position X11 and the exact endpoint is min(X10,100). Changing outer fields are R6 (native X9 map pointer), R9 (native X10 remaining length), fp-176 (native X8 position), and fp-144 (two observed scalar intervals). Reference ids differ in fp-456 as iterators are created and destroyed. See observed-loop-states.json for observed annotations and state examples.
P0x1b5c increments X8, P0x1b60 decrements X10, P0x1b64 advances X9, P0x1b68 compares X8 with X24; the established X8+X10=X24 relation makes the outer equality equivalent to X10==0. P0x1b74 compares X10 with X11. Native disassembly and B source mappings are retained.
The capture's most frequent explicit resumed edges are B51226->B62423 and B62411->B62423 (2048 each). Repeated visits around P0x1b70 are forward iterations along the iterator NULL path; the retained sparse log's visit histogram alone did not distinguish these from resumed edges.

State: {STATE['state']}
{STATE.get('details','')}
Named counts before -> after: BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> {STATE['tetragon']}; Tracee 0/0 -> 0/0. Full application counts come from the coordinator census.
Source and verification-tool commit: {source}
Exact next step: {STATE['next']}
Jobs: {jobs}. Generation started near 14:16Z, expected near 14:27Z; completion deadline near 14:44Z. The driver checks frames, compares with retained c0fa419b47 B using bsame.py, claims changed B once, loads once in a 16 GiB guest, indexes the verdict, and lands on acceptance or saves/drops on refusal.
Raw output: {R}/. Spark work directory: /home/yunwei37/kprog-verify/atetframe333. Capture transfer port 57333; candidate transfer port 57334, pod 10.42.1.20.
'''
 for p in (D/'README.md',D/'result.md',C/'cx/atetframe333/result.md',C/'cxc/atetframe333/result.md'):
  p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text)
 names=['completion-state.json','source-commit.txt','candidate-commits.txt','focused-tests.log','predecessor-reuse.json','previous-candidate-instruction-evidence.json','previous-candidate-loop-evidence.json','previous-post-BZEDvA.context.vlog.txt','candidate-comparisons.json','candidate-frame-chain.json','candidate-frame-measurements.json','frame-evidence.json','candidate-instruction-evidence.json','candidate-loop-evidence.json','load-results.json','post-BZEDvA.context.vlog.txt','completion-error.txt','finish.py','land.log','drop.log','lowering-evidence.json','state-evidence.json','observed-loop-states.json','instruction-map.json','native-loop.txt','capture-vlog.txt','analyze.py','compare-states.py','diagnose.py','generate.sh','prepare-candidate.py','collect.py','load.py','load-server.py','frame.py','check-frame-chain.py','map-verdict.py','loop-evidence.py','capture-map.py','server.py']
 for name in names:
  if (R/name).exists():shutil.copyfile(R/name,D/name)
 artifact=D/'diagnostic-evidence.tar.gz'
 if not artifact.exists():shutil.copyfile(R/'atetframe333-diagnostic-result.tar.gz',artifact)
 if (R/'load-results.json').exists():
  archive=D/'candidate-verdicts.tar.gz'
  if not archive.exists():shutil.copyfile(R/'atetframe333-001-result.tar.gz',archive)
 (R/'receipt-message.txt').write_text('Record endpoint interval state evidence and per-program verification progress\n')
 paths=[str(p.relative_to('/workspaces/repository')) for p in sorted(D.iterdir()) if p.is_file()]
 with (R/'receipt-commit.log').open('w') as log:
  p=subprocess.run(['bash',str(C/'csub/commit.sh'),'atetframe333',str(R/'receipt-message.txt'),*paths],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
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
    run(['bash',str(C/'wt.sh'),'drop','atetframe333'],'drop.log');return
   raise
 if not (R/'candidate-comparisons.json').exists():run(['python3',str(R/'prepare-candidate.py')],'prepare.log')
 record=json.loads((R/'candidate-comparisons.json').read_text())[0]
 if record['claim_exit']==1 and record['comparison'].startswith('different'):
  ready(R/'atetframe333-001-result.tar.gz')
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
  run(['bash',str(C/'wt.sh'),'land','atetframe333'],'land.log')
  STATE.update(state='accepted and landed',tetragon='1/1',next='Named request accepted; coordinator census records application-wide counts at landed source.')
  STATE['details']+='; '+(R/'land.log').read_text()[-400:]
 else:
  STATE['next']='Read the new endpoint interval in lowering-evidence.json and its first verdict in candidate-instruction-evidence.json. Compare with the c0fa419b47 capture: outer X9 pointer, X10 remaining length, X8 position. Continue at the measured native induction while preserving its full argument domain, ordered reads and flags. The c0fa419b47 capture is complete; reuse it. For busy reservations, read the owner verdict without another load.'
  run(['bash',str(C/'wt.sh'),'drop','atetframe333'],'drop.log')
  STATE['state']+='; committed candidate saved and worktree removed'
 if Path('/var/tmp/kprog-tmp/atetframe333').exists():shutil.rmtree('/var/tmp/kprog-tmp/atetframe333')

if __name__=='__main__':
 if '--snapshot' in sys.argv:
  save();sys.exit(0)
 try:finish()
 except Exception:
  err=traceback.format_exc();(R/'completion-error.txt').write_text(err)
  STATE.update(state='continuation required',details=err[-1200:],next='Read completion-error.txt and retained outputs. Resume the first incomplete stage only, without repeating a completed claim or load. Candidate 5a9e43ca8b and its restored parents remain in the object store.')
 finally:
  if W.exists() and (R/'generate.rc').exists() and not (R/'land.log').exists():
   try:run(['bash',str(C/'wt.sh'),'drop','atetframe333'],'drop-after-error.log')
   except Exception:STATE['details']=STATE.get('details','')+'; inspect drop-after-error.log'
 save()
 (R/'completion.done').write_text(datetime.datetime.now(datetime.timezone.utc).isoformat()+'\n')
