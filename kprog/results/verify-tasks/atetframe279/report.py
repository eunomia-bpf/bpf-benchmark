from pathlib import Path
import json, subprocess, fcntl, shutil, re
R=Path('/workspaces/kprog-raw/atetframe279')
C=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
S=Path('/workspaces/repository')
D=S/'kprog/results/verify-tasks/atetframe279'
def read(name, default=None):
 p=R/name
 return json.loads(p.read_text()) if p.exists() else default
with (R/'receipt.lock').open('w') as lock:
 fcntl.flock(lock,fcntl.LOCK_EX)
 D.mkdir(parents=True,exist_ok=True)
 source=(R/'source-commit.txt').read_text().strip()
 state=read('complete.json',dict(state='generation-and-completion-running',accepted=False,error=None))
 frame=read('frame-evidence.json',{})
 comparisons=read('candidate-comparisons.json',[])
 loads=read('load-results.json',[])
 accepted=state['state']=='landed' and state['accepted']
 verdict='; '.join(x['status'] for x in loads) or '; '.join(x.get('retained',{}).get('verdict','pending') for x in comparisons) or 'pending'
 pids={n:(R/(n+'.pid')).read_text().strip() for n in ['generate','completion','load-server'] if (R/(n+'.pid')).exists()}
 if accepted:
  nextstep='Update the coordinator census for the landed post-BZEDvA B; retain its indexed acceptance.'
 elif (R/'complete.json').exists():
  nextstep='Read candidate-instruction-evidence.json and its vlog summary; continue from the first recorded refusal without reloading this B.' if loads else 'Read completion-error.txt, generation output and candidate-comparisons.json; finish only the missing step without repeating a claim or load.'
 else:
  nextstep='Read complete.json when the completion process exits. It measures the frame, compares B with bsame.py, reserves and loads each changed B once in a 16 GiB Spark guest, records its verdict, then lands acceptance or saves and drops the candidate. Finish only a missing step.'
 dep=subprocess.check_output(['git','-C',str(S),'rev-parse',source+'^'],text=True,stdin=subprocess.DEVNULL).strip()
 summaries=[{k:x.get(k) for k in ['post','comparison','claim_exit','source_commit','verify_commit']} | {'retained_verdict':x.get('retained',{}).get('verdict')} for x in comparisons]
 evidence=read('candidate-instruction-evidence.json',{})
 text=f'''atetframe279: preserve the native word-copy index at iterator exit.

Commits:
{dep[:10]} — Retain source interval and ordered-copy continuation (saved 1f185643f8 dependencies; 16 source/test/evidence files).
{source[:10]} — Preserve the native word-copy index at iterator exit (12 production additions/one deletion; 16 focused test additions).
Design basis: kprog/docs/design.md specializes a faithful ISA interpreter to the target native program.

Recorded predecessor B at 1f185643f8: refused after 759302 instructions at B56853 / P0x1a04, frame 472 B. The byte-copy tail receives a full 32-bit index at the numeric iterator exit. This follows the earlier processing-limit record at B21395 / P0x195c (16777217 processed instructions); both records are kept.
Measured source invariant: all four contexts establish W1 <= 4096 at P0x1980. Both native word-copy result registers equal max(8, W1 rounded down to eight). The continuation reconstructs those exact final values after the numeric iterator; its finite mask removes only high bits the established source interval makes zero. Ordered memory operations, overlap behavior, source conditions and compare flags remain native.
Validation: 10 focused tests pass, including 32776 executable ordered-overlap/register/flag cases and all exit-index values through the 4096 endpoint. The predecessor B received no new claim or load.

State: {state['state']}; error: {state.get('error')}.
Source commit: {source}.
Candidate frame: {-frame.get('deepest_direct_access',0) if frame else 'pending'} B; instructions: {frame.get('instructions','pending')}.
Comparison summary: {json.dumps(summaries)}.
Candidate verdict: {verdict}.
Candidate instruction evidence: {json.dumps(evidence)}.
Named counts before -> after: Tetragon 0/1 -> {1 if accepted else 0}/1; BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Application totals remain with the coordinator census.

Exact next step: {nextstep}
Background PIDs recorded at launch: {json.dumps(pids)}. Outputs: {R}. Generation started {(R/'started-at.txt').read_text().strip()}; expected within ten minutes, then one Spark load within 5–15 minutes of dispatch. Completion deadline: 35 minutes after launch. A completed state means those generation/completion processes have exited; the transfer server is stopped after collection.
Task worktree: /var/tmp/kprog-worktrees/kprog-atetframe279; completion lands or saves and removes it. Generation alone has a 6 GiB limit; guest memory is 16 GiB. Transfer port: 57279; driver uses the current pod address.
Blockers: {'none' if accepted else state.get('error') or 'no landed acceptance for the named request; see the exact next step'}.
'''
 for dest in [R/'result.md',C/'cx/atetframe279/result.md',D/'README.md',D/'result.md']:
  dest.parent.mkdir(parents=True,exist_ok=True)
  dest.write_text(text)
 names=['source-commit.txt','started-at.txt','requests.tsv','dependency-files.json','dependency-staged-stat.txt','dependency-message.txt','candidate-message.txt','candidate-commit.log','focused-tests.log','instruction-evidence.json','generate.sh','frame.py','prepare-candidate.py','load-server.py','load.py','collect.py','map-verdict.py','completion.py','report.py','complete.json','candidate-comparisons.json','candidate-frame-measurements.json','frame-evidence.json','load-results.json','candidate-instruction-evidence.json','completion-error.txt','land.log','drop.log','blocked-drop.log','generate.log','generate.rc']
 names += [p.name for p in R.glob('*.vlog.txt')]
 for n in names:
  p=R/n
  if p.exists():shutil.copyfile(p,D/n)
 for p in (R/'gen').glob('*/gen.json') if (R/'gen').exists() else []:shutil.copyfile(p,D/'candidate-generation.json')
 message=R/'receipt-message.txt';message.write_text('Record native word-copy exit interval and verification continuation\n')
 with (R/'receipt-commit.log').open('w') as log:
  q=subprocess.run([str(C/'csub/commit.sh'),'atetframe279',str(message),*[str(p.relative_to(S)) for p in sorted(D.iterdir()) if p.is_file()]],cwd=S,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
 if q.returncode:raise RuntimeError('receipt commit exit '+str(q.returncode))
 (R/'receipt-head.txt').write_text(subprocess.check_output(['git','-C',str(S),'rev-parse','HEAD'],text=True,stdin=subprocess.DEVNULL))
 print('Receipt committed; state',state['state'])
