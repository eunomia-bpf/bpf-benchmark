from pathlib import Path
import json,shutil,subprocess,datetime
R=Path('/workspaces/kprog-raw/atetframe299');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');D=Path('/workspaces/repository/kprog/results/verify-tasks/atetframe299');D.mkdir(parents=True,exist_ok=True)
read=lambda n,default:json.loads((R/n).read_text()) if (R/n).exists() else default
state=read('complete.json',dict(state='pending-first-load',accepted=False,error=None))
prov=read('candidate-provenance.json',{});loads=read('load-results.json',[]);accepted=bool(state.get('accepted') and state['state']=='landed')
new_count=1 if accepted else 0
counts='application\tbefore\tafter\n'+''.join(f'{app}\t{before}\t{after}\n' for app,before,after in [('BCC','0/0','0/0'),('Cilium','0/0','0/0'),('Katran','0/0','0/0'),('OTel','0/0','0/0'),('Tetragon','0/1',f'{new_count}/1'),('Tracee','0/0','0/0')])
(D/'counts.tsv').write_text(counts)
for name in ['candidate-provenance.json','preparation-repair.json','candidate-comparisons.json','candidate-frame-measurements.json','frame-evidence.json','candidate-instruction-evidence.json','candidate-loop-evidence.json','load-results.json','restored-tests.log','complete.json','post-BZEDvA.bsame.txt','post-BZEDvA.claim.json','post-BZEDvA.claim.rc','post-BZEDvA.context.json','post-BZEDvA.context.vlog.txt','post-BZEDvA.vlog.txt','prepare-candidate.py','collect.py','map-verdict.py','loop-evidence.py','frame.py','load.py','load-server.py','completion.py','report.py','transfer-repair.json','transfer1-complete.json','transfer1-completion-error.txt','transfer-path-check.json','transfer1-vlog.txt']:
 if (R/name).exists():shutil.copyfile(R/name,D/name)
for p in (R/'results').glob('**/*') if (R/'results').exists() else []:
 if p.is_file() and (p.name.endswith('.json') or p.name.endswith('.log.gz')):
  target=D/'attempts'/p.parent.name/p.name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,target)
summary='; '.join(p.read_text().strip() for p in R.glob('*.vlog.txt')) or 'The first checker load is queued through the Spark relay. Attempt 001 ended with a file-path error before the checker started; attempt 002 uses the original artifact paths under the same reservation.'
commits='\n'.join(prov.get('landed_commits',prov.get('restored_commits',[])))
if state['state']=='landed':
 nextstep='The named request has an accepted B at the landed candidate. Include it in the coordinator census without regeneration or reload.'
elif any(v['status']=='accepted' for v in loads):
 nextstep='Restore the saved candidate commits, resolve the recorded landing fault, and land using the retained acceptance. Do not regenerate or reload the accepted B.'
elif loads:
 nextstep='Read candidate-instruction-evidence.json and candidate-loop-evidence.json; use their native P mapping to change the next still-refused lowering site in a fresh task worktree. Compare the next B with this retained B, claim it once, and load only a changed B.'
else:
 nextstep='Collect /workspaces/kprog-raw/atetframe299/atetframe299-002-result.tar.gz when available, run collect.py once, map-verdict.py and loop-evidence.py, then land the restored candidate only on acceptance; otherwise save and drop it. Do not repeat the existing claim or dispatch another load. The detached completion owns this step while its PID is running.'
pids={n:(R/(n+'.pid')).read_text().strip() for n in ['completion','load-server'] if (R/(n+'.pid')).exists()}
text=f'''atetframe299: first verdict for post-BZEDvA B at 2dd8bc3f02.

State: {state['state']}; blocker: {state.get('error') or 'none'}.
The predecessor generated the candidate successfully and stopped in preparation before any comparison or load. Its optional native_counter_sites metadata was derived from removed compiler intermediates. This continuation reuses the clean-source B, restores the candidate chain, retains the 472-byte frame check, compares with the retained 9c027358b2 B and obtains one shared-index reservation. No generation, claim or stock-checker load from the predecessor is repeated.

Original production chain: 8a02f96a8e; 56f81a11b8; 2dd8bc3f02.
Restored production commits (landed only when State says landed):
{commits}
Design basis: kprog/docs/design.md: faithful target-ISA interpreter specialized to P, without inserted runtime checks.
Validation: three focused native-counter tests pass after restoration; predecessor focused suite 41 tests and 32776 ordered-overlap cases pass. Relevant target-compiler and verification sources match the original candidate. Candidate B: 223929 instructions, deepest direct frame access 472 bytes. The standard checker determines the final frame verdict.
Verification-tool commit: f55068655d978551b0ed876817f976d2fa2e3992. The claim reserves one first load; comparison records a different relocation in .relkprobe/trusted. The Spark guest has 16 GiB, outside the generation memory limit.

Verdict: {summary}
Retained before: B at 9c027358b2 refused after 16777217 processed instructions at B26141 / P0x1968; frame 472 bytes; most-visited loop P0x1984-P0x1994, 180 visits. This verdict stays with that B.

Named application counts: BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> {new_count}/1; Tracee 0/0 -> 0/0. Application-wide counts belong to the coordinator census.
Exact next step: {nextstep}
Background PIDs: {json.dumps(pids)}. A PID is active only when its /proc entry still exists.
Expected finish: Spark relay dispatch plus one guest load, normally within 15 minutes; detached completion deadline about 09:59 UTC on 2026-12-07 (25 minutes after launch). Its durable output is /workspaces/kprog-raw/atetframe299/complete.json. A deadline without output preserves the reservation and upload server for later collection.
Raw output: /workspaces/kprog-raw/atetframe299; candidate B retained at /workspaces/kprog-raw/atetframe296/gen.
'''
for p in [D/'README.md',R/'result.md',C/'cx/atetframe299/result.md']:p.write_text(text)
(D/'result.md').write_text(text)
(R/'receipt-message.txt').write_text('Record post-BZEDvA native-counter candidate validation and first-load state\n')
q=subprocess.run([str(C/'csub/commit.sh'),'atetframe299',str(R/'receipt-message.txt'),*[str(p.relative_to('/workspaces/repository')) for p in sorted(D.rglob('*')) if p.is_file()]],cwd='/workspaces/repository',stdin=subprocess.DEVNULL,capture_output=True,text=True)
(R/'receipt-commit.log').write_text(q.stdout+q.stderr)
assert q.returncode==0,(q.stdout+q.stderr)[-2000:]
head=subprocess.check_output(['git','-C','/workspaces/repository','rev-parse','HEAD'],text=True).strip();(R/'receipt-head.txt').write_text(head+'\n')
print('receipt',head,'state',state['state'],'Tetragon',f'{new_count}/1')
