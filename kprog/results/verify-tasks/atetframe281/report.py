from pathlib import Path
import json,subprocess,fcntl,shutil
R=Path('/workspaces/kprog-raw/atetframe281');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');S=Path('/workspaces/repository');D=S/'kprog/results/verify-tasks/atetframe281'
def read(n,default=None):
 p=R/n
 return json.loads(p.read_text()) if p.exists() else default
with (R/'receipt.lock').open('w') as lock:
 fcntl.flock(lock,fcntl.LOCK_EX);D.mkdir(parents=True,exist_ok=True)
 state=read('complete.json',dict(state='generation-and-completion-running',accepted=False,error=None))
 source=(R/'source-commit.txt').read_text().strip();frame=read('frame-evidence.json',{});comparisons=read('candidate-comparisons.json',[]);loads=read('load-results.json',[])
 accepted=state['state']=='landed' and state['accepted'];evidence=read('candidate-instruction-evidence.json',{})
 pids={n:(R/(n+'.pid')).read_text().strip() for n in ['generate','completion','load-server'] if (R/(n+'.pid')).exists()}
 if accepted:nextstep='Update the coordinator census for landed post-BZEDvA and retain its indexed acceptance.'
 elif (R/'complete.json').exists():
  nextstep='Read candidate-instruction-evidence.json and its indexed verdict; continue from that measured instruction without repeating this B load.' if loads else 'Read completion-error.txt, generation output and candidate-comparisons.json; finish only the missing step, preserving any existing claim.'
 else:nextstep='Read complete.json after the recorded completion process exits; it compares B, claims a different B, performs its first load in a 16 GiB Spark guest, records the verdict, and lands a gain or saves and removes the worktree. Finish only an incomplete step.'
 summaries=[{k:x.get(k) for k in ['post','comparison','claim_exit','source_commit','verify_commit']}|{'retained_verdict':x.get('retained',{}).get('verdict')} for x in comparisons]
 verdict='; '.join(x['status'] for x in loads) or '; '.join(x.get('retained',{}).get('verdict','pending') for x in comparisons) or 'pending'
 text=f'''atetframe281: group ordered stack releases at the measured helper wrapper.

Production candidate commits (saved dependencies until landing):
2c63b47758 — Retain word-copy continuation source for grouped release measurement (15 predecessor source/test paths plus current freeze-open evidence).
{source} — Group ordered stack releases under eight-byte cursors (10 additions, 7 deletions in arm64_sim_local_bpf.h).
Design basis: kprog/docs/design.md specializes a faithful ISA interpreter to the target native program.

Retained B at df7cce5ecc032e2e4a1f6e416a2809f156a11531: refused at B57216 / P0x1950 after 16777217 processed instructions, frame 472 B. The prior processing-limit record at B21395 / P0x195c and prior interval refusal at B56853 / P0x1a04 remain recorded. The new native mapping was obtained by rendering the saved source against its retained proof object; generated line 19109 is the P0x1950 map lookup. The log ends in the helper wrapper's stack-release byte loop at cursor 63, endpoint 80. It reports max_states_per_insn 33, total_states 1204905, peak_states 1230904.

Lowering change: iterate the clipped release interval with an eight-byte cursor and eight fixed ordered inner offsets. Every byte keeps its independent environment read in ascending order. The same intersecting stack words lose pointer provenance. Native instructions, call arguments, source branches and compare flags are preserved. Six focused stack-release and word-copy tests pass; executable release tests include clipped intervals, partial groups, signed endpoints, ordered values and tag updates. The retained predecessor B received no new claim or load.

State: {state['state']}; error: {state.get('error')}.
Candidate source: {source}; verification source is recorded per comparison below.
Candidate frame: {-frame.get('deepest_direct_access',0) if frame else 'pending'} B; instructions: {frame.get('instructions','pending')}.
Comparison: {json.dumps(summaries)}.
Candidate verdict: {verdict}.
Candidate instruction evidence: {json.dumps(evidence)}.

Named counts before -> after:
BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> {int(accepted)}/1; Tracee 0/0 -> 0/0.
Application-wide totals remain with the coordinator census.

Exact next step: {nextstep}
Background PIDs recorded at launch: {json.dumps(pids)}. Raw outputs: {R}. Generation expected within ten minutes of launch, followed by a 5–15 minute Spark load. Completion deadline is 35 minutes after launch. Completed state means generation/completion exited. The transfer server stops after result collection.
Worktree: /var/tmp/kprog-worktrees/kprog-atetframe281; completion lands or saves and removes it. Generation alone has a 6 GiB limit; the guest has 16 GiB. Transfer port 57281; pod address 10.42.1.20.
Blockers: {'none' if accepted else state.get('error') or 'candidate verification remains outstanding' if not (R/'complete.json').exists() else 'no landed acceptance for the named request'}.
'''
 for dest in [R/'result.md',C/'cx/atetframe281/result.md',D/'README.md',D/'result.md']:
  dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(text)
 names=['source-commit.txt','started-at.txt','requests.tsv','dependency-files.json','dependency-staged-stat.txt','dependency-message.txt','candidate-message.txt','candidate-commit.log','focused-tests.log','native-instruction-evidence.json','map-source.py','map-source.log','generate.sh','frame.py','prepare-candidate.py','load-server.py','load.py','collect.py','map-verdict.py','completion.py','report.py','complete.json','candidate-comparisons.json','candidate-frame-measurements.json','frame-evidence.json','load-results.json','candidate-instruction-evidence.json','completion-error.txt','land.log','drop.log','blocked-drop.log','generate.log','generate.rc']
 names += [p.name for p in R.glob('*.vlog.txt')]
 for n in names:
  p=R/n
  if p.exists():shutil.copyfile(p,D/n)
 for p in (R/'gen').glob('*/gen.json'):shutil.copyfile(p,D/'candidate-generation.json')
 for p in (R/'results').glob('*/*.log.gz'):shutil.copyfile(p,D/p.name)
 for p in (R/'results').glob('*/*-spark-identity.json'):shutil.copyfile(p,D/p.name)
 message=R/'receipt-message.txt';message.write_text('Record ordered stack-release grouping and verification continuation\n')
 with (R/'receipt-commit.log').open('w') as log:
  q=subprocess.run([str(C/'csub/commit.sh'),'atetframe281',str(message),*[str(p.relative_to(S)) for p in sorted(D.iterdir()) if p.is_file()]],cwd=S,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
 if q.returncode:raise RuntimeError('receipt commit exit '+str(q.returncode))
 (R/'receipt-head.txt').write_text(subprocess.check_output(['git','-C',str(S),'rev-parse','HEAD'],text=True,stdin=subprocess.DEVNULL))
 print('Receipt committed; state',state['state'])
