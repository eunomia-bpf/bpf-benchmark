from pathlib import Path
import json,subprocess,fcntl,datetime
R=Path('/workspaces/kprog-raw/atetframe277');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');S=Path('/workspaces/repository');D=S/'kprog/results/verify-tasks/atetframe277'
def read(name,default=None):
 p=R/name
 return json.loads(p.read_text()) if p.exists() else default
with (R/'receipt.lock').open('w') as lock:
 fcntl.flock(lock,fcntl.LOCK_EX);D.mkdir(parents=True,exist_ok=True)
 source=(R/'source-commit.txt').read_text().strip();state=read('complete.json',{'state':'generation-and-completion-running','accepted':False,'error':None})
 frame=read('frame-evidence.json',{});comparisons=read('candidate-comparisons.json',[]);loads=read('load-results.json',[])
 summary=[]
 for x in comparisons:
  summary.append({k:x.get(k) for k in ['post','comparison','claim_exit','source_commit','verify_commit']} | {'retained_verdict':x.get('retained',{}).get('verdict')})
 verdict='; '.join(x.get('status','unknown') for x in loads) or '; '.join(x.get('retained',{}).get('verdict','pending') for x in comparisons) or 'pending'
 accepted=bool(state.get('accepted'));pids={n:(R/(n+'.pid')).read_text().strip() for n in ['generate','completion','load-server'] if (R/(n+'.pid')).exists()}
 if state['state']=='landed':nextstep='Update the coordinator census for the landed request.'
 elif (R/'complete.json').exists():nextstep='Read the candidate-instruction-evidence.json and retained source-state evidence; continue from the first recorded refusal without reloading this B.' if loads else 'Read completion-error.txt or candidate-comparisons.json and finish only the missing step; preserve every indexed verdict.'
 else:nextstep='Read complete.json after completion exits. The detached driver finishes generation, frame measurement, bsame comparison, one vindex claim, one reserved 16 GiB Spark load, indexing and mapping, then lands an acceptance or saves and drops the candidate. If output is incomplete, finish only that missing step.'
 dep=subprocess.check_output(['git','-C',str(S),'log','-1','--format=%h','--grep=^Retain bounded word-copy candidate dependencies$','--all'],text=True,stdin=subprocess.DEVNULL).strip()
 # The detached candidate is recorded by its parent directly, independent of master.
 dep=subprocess.check_output(['git','-C',str(S),'rev-parse',source+'^'],text=True,stdin=subprocess.DEVNULL).strip()[:10]
 text=f'''atetframe277: preserve unsigned source intervals across neutral instructions.

Commits:
{dep} — Retain bounded word-copy candidate dependencies (saved eb991b3d05 source).
{source[:10]} — Preserve unsigned compare intervals across neutral native instructions (21 analysis lines changed, two interval/copy test files and freeze evidence; word-copy maximum includes 4096).
Design basis: kprog/docs/design.md specializes a faithful ISA interpreter to the target native program.

Previous candidate eb991b3d05 produced the same B as 14e30a9f47: retained refused verdict, 16,777,217 processed instructions, frame 472 B, first refusal B15011. B15011 maps to LDP X30/X19 from SP with post-increment 16 (source line 4824). The retained verdict was summarized once with vlog.py and received no new claim or load.
Measured cause: at P0x157c, CMP W2,#4096 precedes a neutral STR at P0x1580 and B.LS at P0x1584. The previous adjacent-only analysis retained W1 maximum 4294967295 at the word-copy entry P0x1980. The updated analysis preserves maximum 4096 in all four native call contexts. Source-state records before and after accompany this receipt.
The analysis crosses only neutral stores, NOPs and independent moves; compared-register changes, memory writeback, flag writes and alternate entries stop reuse. Ordered copy operations, overlap, register values and CMP flags remain native. All 38 focused tests pass, including 32,776 ordered-copy cases through the 4096 endpoint. No runtime refusal is added.

State: {state['state']}; error: {state.get('error')}.
Source commit: {source}.
Candidate frame: {-(frame.get('deepest_direct_access',0)) if frame else 'pending'} B; instruction slots: {frame.get('instructions','pending')}.
Comparison summary: {json.dumps(summary)}.
Candidate verdict: {verdict}.
Named counts before -> after: Tetragon 0/1 -> {1 if accepted else 0}/1; BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Application totals remain with the coordinator census.

Exact next step: {nextstep}
Background PIDs: {json.dumps(pids)}. Outputs: {R}. Generation started {(R/'started-at.txt').read_text().strip()}; expected within ten minutes, followed by the first Spark load within 5–15 minutes of dispatch. Completion has a 35-minute deadline. Task worktree /var/tmp/kprog-worktrees/kprog-atetframe277 is removed by completion after landing or saving. Generation alone has a 6 GiB limit; the Spark guest has 16 GiB. Transfer uses the current pod address and port 57277.
Blockers: {'none' if accepted else 'no landed acceptance for the named request'}.
'''
 (R/'result.md').write_text(text);dest=C/'cx/atetframe277/result.md';dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(text)
 (D/'README.md').write_text(text);(D/'result.md').write_text(text)
 names=['source-commit.txt','started-at.txt','requests.tsv','dependency-files.json','dependency-staged-stat.txt','dependency-message.txt','candidate-message.txt','candidate-commit.log','focused-tests.log','prior-instruction-evidence.json','prior-vlog.txt','baseline-source-evidence.json','source-evidence.json','generate.sh','frame.py','prepare-candidate.py','load-server.py','load.py','collect.py','map-verdict.py','completion.py','report.py','setup.py','diagnose.py','complete.json','candidate-comparisons.json','candidate-frame-measurements.json','frame-evidence.json','load-results.json','candidate-instruction-evidence.json','completion-error.txt','completion-receipt.log','land.log','drop.log','blocked-drop.log','generate.log','generate.rc']
 names += [p.name for p in R.glob('*.vlog.txt')]
 for n in names:
  p=R/n
  if p.exists():(D/n).write_bytes(p.read_bytes())
 message=R/'receipt-message.txt';message.write_text('Record unsigned interval continuation for post-BZEDvA\n')
 with (R/'receipt-commit.log').open('w') as out:
  q=subprocess.run([str(C/'csub/commit.sh'),'atetframe277',str(message),*[str(p.relative_to(S)) for p in sorted(D.iterdir()) if p.is_file()]],cwd=S,stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT)
 if q.returncode:raise RuntimeError('receipt commit exit '+str(q.returncode))
 (R/'receipt-head.txt').write_text(subprocess.check_output(['git','-C',str(S),'rev-parse','HEAD'],text=True,stdin=subprocess.DEVNULL))
 print('Receipt committed; state',state['state'])
