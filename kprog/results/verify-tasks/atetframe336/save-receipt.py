from pathlib import Path
import json,subprocess,shutil,datetime
R=Path('/workspaces/kprog-raw/atetframe336')
C=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
D=Path('/workspaces/repository/kprog/results/verify-tasks/atetframe336')

def save(state):
 D.mkdir(parents=True,exist_ok=True)
 (R/'completion-state.json').write_text(json.dumps(state,indent=2)+'\n')
 source=(R/'source-commit.txt').read_text().strip()
 jobs='; '.join(n+' PID '+(R/(n+'.pid')).read_text().strip() for n in ('generate','completion','capture-map','load-server') if (R/(n+'.pid')).exists())
 text=f'''atetframe336: reconstruct the native byte-search position from remaining length.

Candidate commits (pending landing unless the state says landed):
{(R/'candidate-commits.txt').read_text().strip()}
Design sentence: a faithful ISA interpreter specialized to the target program (kprog/docs/design.md).
Candidate {source} reconstructs the next X8 as X24-X10+1 modulo 2^64 at P0x1b5c. The single-entry initialization establishes X8+X10=X24. Native X9 advances and X10 decrements as before, and the original CMP retains NZCV. Ordered reads, exits and the full argument domain are preserved.
Seven focused tests pass: two search-induction tests and five byte-comparison tests, including ordered reads, registers and NZCV on both preprocessing paths.

The atetframe333 pipeline completed: its 5a9e43ca8b B matched the indexed atetframe322 refusal. No new claim or load was issued in this session for that B. Retained refusal: B94606 / P0x1b70, processed 4552149, jump sequence 65537, direct frame 464 B. Its instruction is the unsigned endpoint conditional. This is next to the c0fa419b47 refusal at B94623 / P0x1b70, processed 4715861, jump sequence 65537, direct frame 464 B, rounded chain 480 B. Each B keeps its verdict.
The completed c0fa419b47 capture in /workspaces/kprog-raw/atetframe333 has 32740 visits to B94621/B94623. The changing outer fields are R6/native X9 map pointer, R9/native X10 remaining length and fp-176/native X8 position. The most frequent resumed edges B51226->B62423 and B62411->B62423 occur 2048 times each. This task changes X8 reconstruction; the capture is reused without another diagnostic load.

State: {state['state']}
{state.get('details','')}
Named counts before -> after: BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> {state.get('tetragon','0/1')}; Tracee 0/0 -> 0/0. Application-wide counts come from the coordinator census.
Source and verification-tool commit: {source}
Exact next step: {state['next']}
Jobs: {jobs}. Generation started 2026-12-07 near 14:35Z, expected near 14:46Z; pipeline deadline near 15:08Z. It records the frame chain, compares with atetframe333 B using bsame.py, reserves only different unindexed B, loads each reserved B once in a 16 GiB Spark guest, indexes and maps its verdict, then lands on acceptance or saves and drops on refusal. Frame chains above 512 B stay unloaded.
Raw output: {R}/. Spark directory: /home/yunwei37/kprog-verify/atetframe336. Transfer: {(R/'transfer.json').read_text().strip()}.
'''
 for p in (D/'README.md',D/'result.md',C/'cx/atetframe336/result.md',C/'cxc/atetframe336/result.md'):
  p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text)
 names=['completion-state.json','source-commit.txt','candidate-commits.txt','focused-tests.log','predecessor-reuse.json','predecessor-instruction-evidence.json','predecessor-vlog.txt','previous-candidate-instruction-evidence.json','previous-candidate-loop-evidence.json','candidate-comparisons.json','candidate-frame-chain.json','candidate-frame-measurements.json','frame-evidence.json','candidate-instruction-evidence.json','candidate-loop-evidence.json','load-results.json','post-BZEDvA.context.vlog.txt','completion-error.txt','finish.py','save-receipt.py','land.log','drop.log','lowering-evidence.json','observed-loop-states.json','source-pc-map.json','native-loop.txt','generate.sh','prepare-candidate.py','collect.py','load.py','load-server.py','frame.py','check-frame-chain.py','map-verdict.py','loop-evidence.py','capture-map.py','transfer.json']
 for name in names:
  if (R/name).exists():shutil.copyfile(R/name,D/name)
 if (R/'load-results.json').exists() and not (D/'candidate-verdicts.tar.gz').exists():
  shutil.copyfile(R/'atetframe336-001-result.tar.gz',D/'candidate-verdicts.tar.gz')
 (R/'receipt-message.txt').write_text('Record native byte-search induction lowering and verification progress\n')
 paths=[str(p.relative_to('/workspaces/repository')) for p in sorted(D.iterdir()) if p.is_file()]
 with (R/'receipt-commit.log').open('w') as log:
  p=subprocess.run(['bash',str(C/'csub/commit.sh'),'atetframe336',str(R/'receipt-message.txt'),*paths],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
 if p.returncode not in (0,2,3):raise RuntimeError('Receipt commit exit '+str(p.returncode))
 if p.returncode==3:(R/'receipt-push-pending.txt').write_text('Receipt committed; see receipt-commit.log for push status.\n')
 print('receipt state:',state['state'])

if __name__=='__main__':
 save(json.loads((R/'completion-state.json').read_text()))
