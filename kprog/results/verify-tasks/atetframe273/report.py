from pathlib import Path
import fcntl,json,subprocess,shutil
R=Path('/workspaces/kprog-raw/atetframe273');M=Path('/workspaces/repository');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
with (R/'receipt.lock').open('w') as lock:
 fcntl.flock(lock,fcntl.LOCK_EX)
 state=json.loads((R/'complete.json').read_text()) if (R/'complete.json').exists() else dict(state='generation-running',accepted=False,error=None)
 source=(R/'source-commit.txt').read_text().strip()
 comparisons=json.loads((R/'candidate-comparisons.json').read_text()) if (R/'candidate-comparisons.json').exists() else []
 frame=json.loads((R/'frame-evidence.json').read_text()) if (R/'frame-evidence.json').exists() else {}
 loads=json.loads((R/'load-results.json').read_text()) if (R/'load-results.json').exists() else []
 accepted=state['state']=='landed' and state['accepted']
 summaries=''.join(p.read_text() for p in R.glob('*.vlog.txt')).strip() or 'New candidate verdict pending.'
 evidence=json.loads((R/'candidate-instruction-evidence.json').read_text()) if (R/'candidate-instruction-evidence.json').exists() else {}
 mapping=evidence.get('first_refusal',{})
 if accepted:nextstep='Include the landed post-BZEDvA acceptance in the next census; retain this verdict without regeneration or reload.'
 elif loads:nextstep='Read candidate-instruction-evidence.json and the indexed verdict. Use its first refusal and native label to select the next measured value representation; preserve native semantics and frame at most 512 B. Do not claim or load this candidate again.'
 elif state.get('error'):nextstep='Read completion-error.txt and complete.json; complete only the missing step. Preserve an existing claim and collect a dispatched load rather than redispatching. Restore saved candidate commits 108fa73612 and eb991b3d05 if necessary.'
 else:nextstep='Read complete.json once after completion exits. The existing driver finishes generation, frame measurement, bsame comparison, one claim, the reserved first Spark load, collection, indexing, mapping, and landing or saving and dropping. If outputs are incomplete, finish only that missing step.'
 pids={p.stem:p.read_text().strip() for p in R.glob('*.pid')}
 text=f'''atetframe275 continuation of atetframe273: bounded native word-copy induction.

Commits:
108fa73612 — Retain native word-copy candidate dependencies (13 files, +2868/-333; saved stack and source interval dependencies).
eb991b3d05 — Preserve bounded native word-copy induction through numeric iteration (production 64 added lines; executable tests 115 added lines; freeze evidence 2 lines).
Source commit: {source}. Design basis: kprog/docs/design.md specializes a faithful ISA interpreter to the target native code.

Retained B at 14e30a9f47 refused: 16,777,217 processed instructions, frame 472 B, first refusal B15011, native LDP X30/X19 from SP with post-increment 16 (source line 4824). Its verdict was summarized once and received no claim or load. The leading measured word-copy region has 214 distinct value forms at B40796/P0x1984 (LDR X8,[X2,W9,UXTW]) and B40800/P0x1988 (STR X8,[X0,W9,UXTW]). Evidence remains in prior-instruction-evidence.json, leading-instruction-evidence.json and prior-value-forms.json.
The lowering keeps ordered word loads/stores, overlap behavior, final W8/W9 values, and CMP flags. Every source state at loop entry must prove a finite interval within 0..4095 before the stride-eight induction is represented by numeric iteration. All 31 focused tests pass; the word-copy test executes 32,768 overlap and register/flag cases. No runtime refusal is added.

State: {state['state']}; error: {state.get('error') or 'none'}.
Candidate frame: {abs(frame.get('deepest_direct_access',0)) if frame else 'pending'} B; instruction slots: {frame.get('instructions','pending')}.
Comparisons: {json.dumps(comparisons)}.
New verdict: {summaries}
New instruction mapping: {json.dumps(mapping)}.
Named counts before -> after: Tetragon 0/1 -> {int(accepted)}/1; BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Application totals remain with the census. The generation and verification commits accompany the comparison records.

Exact next step: {nextstep}
Background PIDs: {json.dumps(pids)}. Outputs: {R}. Generation started {(R/'started-at.txt').read_text().strip()}; expected within ten minutes of start, then the reserved Spark load within 5-15 minutes of dispatch. Completion deadline is 35 minutes after driver start. The task worktree is /var/tmp/kprog-worktrees/kprog-atetframe273 (created 05:31Z; TTL below 3 hours), removed after landing or saving. Generation alone has a 6 GiB limit; the Spark guest has 16 GiB. Pod 10.42.1.20, HTTP port 57273, relay request atetframe273-1.sh.
Blockers: {state.get('error') or ('none' if accepted else 'no landed acceptance for the named request')}.
'''
 dest=M/'kprog/results/verify-tasks/atetframe273';dest.mkdir(parents=True,exist_ok=True)
 for p in [dest/'README.md',dest/'result.md',R/'result.md',C/'cx/atetframe273/result.md',C/'cx/atetframe275/result.md']:p.write_text(text)
 names=['source-commit.txt','focused-tests.log','word-copy-tests.log','word-copy.patch','prior-instruction-evidence.json','leading-instruction-evidence.json','prior-value-forms.json','frame-evidence.json','candidate-frame-measurements.json','candidate-comparisons.json','candidate-instruction-evidence.json','complete.json','load-results.json','generate.sh','prepare-candidate.py','load.py','load-server.py','collect.py','completion.py','report.py','map-verdict.py','frame.py','dependency-commit.log','candidate-commit.log']
 for n in names:
  if (R/n).exists():shutil.copyfile(R/n,dest/n)
 for p in R.glob('*.vlog.txt'):shutil.copyfile(p,dest/p.name)
 for p in (R/'results').glob('*/*'):
  if p.name.endswith(('.json','.log.gz')):shutil.copyfile(p,dest/p.name)
 msg=R/'receipt-message.txt';msg.write_text('Record bounded word-copy lowering and named request status\n')
 with (R/'receipt-commit.log').open('a') as log:
  q=subprocess.run([str(C/'csub/commit.sh'),'atetframe273',str(msg),*[str(p.relative_to(M)) for p in sorted(dest.iterdir()) if p.is_file()]],cwd=M,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
 if q.returncode:raise RuntimeError('receipt commit exit '+str(q.returncode))
 (R/'receipt-head.txt').write_text(subprocess.check_output(['git','-C',str(M),'rev-parse','HEAD'],text=True,stdin=subprocess.DEVNULL))
 print('Receipt committed', (R/'receipt-head.txt').read_text().strip(), 'state', state['state'])
