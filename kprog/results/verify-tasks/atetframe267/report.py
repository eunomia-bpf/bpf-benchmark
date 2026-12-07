from pathlib import Path
import fcntl,json,subprocess,shutil
R=Path('/workspaces/kprog-raw/atetframe267');M=Path('/workspaces/repository');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
with (R/'receipt.lock').open('w') as lock:
 fcntl.flock(lock,fcntl.LOCK_EX)
 state=json.loads((R/'complete.json').read_text());source=(R/'source-commit.txt').read_text().strip()
 loads=json.loads((R/'load-results.json').read_text()) if (R/'load-results.json').exists() else []
 frame=json.loads((R/'frame-evidence.json').read_text()) if (R/'frame-evidence.json').exists() else {}
 accepted=state['state']=='landed' and state['accepted']
 pids={p.stem:p.read_text().strip() for p in R.glob('*.pid')}
 comparison=json.loads((R/'candidate-comparisons.json').read_text()) if (R/'candidate-comparisons.json').exists() else []
 nextstep=('Include the landed named acceptance in the next census.' if accepted else 'Read complete.json and post-BZEDvA.context.vlog.txt once. Preserve the indexed verdict. If refused, map its first refusal with the candidate BTF and native proof, then specialize the measured interval, type or value form with native semantics kept and frame <=512 B. If collection is pending, collect the dispatched result with collect.py using its existing claim; do not dispatch or load it again.')
 text=f"""atetframe267: helper stack-release constant arena coordinates.

Commits:
42d1a215ba — Retain constant-address stack release candidate dependencies (13 files, 2863 insertions, 336 deletions; source dependencies and focused tests restored from saved 9505c338f5).
335e4e7ba1 — Use constant arena coordinates for helper stack release (3 files, 32 insertions, 17 deletions; production macro, boundary test and freeze evidence).
Generated source commit: {source}. Design basis: kprog/docs/design.md, specialize a once-verified faithful ISA interpreter to the target native code. The helper release enumerates constant byte coordinates, preserving clipped endpoints, ascending independent environment reads and intersecting scalar tags. All 29 focused tests pass, including generic endpoint pairs and fixed-release signed-wrap cases.

Prior B at 9505c338f5: refused at B21395 / P0x195c after 16,777,217 processed instructions (limit 16,777,216), frame 488 B. BTF maps it to the second bpf_map_lookup_elem call before compare P0x1960 and restores P0x1968. The byte store is in helper stack release, with R1=64, R3=arena+203 and R2 a fresh unspecified 64-bit scalar. The changed lowering gives each byte one constant arena coordinate; byte domains remain 0..255. Evidence: instruction-evidence.json and native-region.txt. The retained verdict was summarized once and received no new claim or load.
Retained exact-object diagnostic for B at 5a8871ff1c: P0x1978 visits 3,212,632; P0x1968 visits 1,777,244; P0x196c visits 1,652,504; processed 16,777,217. Its B78818 state tail has ten cursor and arena-offset forms. These visits belong to that B only.

State: {state['state']}. Error: {state.get('error') or 'none'}. New indexed verdicts: {[v.get('status') for v in loads]}.
Candidate direct frame: {abs(frame.get('deepest_direct_access',0)) if frame else 'pending'} B; instruction slots: {frame.get('instructions','pending')}. Comparisons: {json.dumps(comparison)}.
Named application counts before -> after: Tetragon 0/1 -> {int(accepted)}/1; BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tracee 0/0 -> 0/0. Full application counts remain with the coordinator census. Verify source commit: c65d03ba6587a59916d4e33853e8757c12664b10.

Exact next step: {nextstep}
Background PIDs: {pids}. Raw outputs: {R}. Generation expected by 05:10Z (started 04:51Z); a reserved first load is expected within 5-15 minutes after relay dispatch. Generation alone has the 6 GiB limit; Spark load uses a 16 GiB guest and the retained kernel. Workspace pod address: 10.42.1.20.
The completion driver measures the frame, compares B with 9505c338f5 using bsame, claims once, dispatches only a reserved first load, collects and indexes, lands on acceptance or saves and drops on refusal, and commits an updated receipt. A same comparison retains its indexed verdict without a load. A retained or busy claim stops before dispatch. Its total deadline is 35 minutes; an error saves and drops the worktree. Worktree created 04:45Z; TTL <=3h. Relay request is spark-relay/req/atetframe267-1.sh.
Blockers: {state.get('error') or ('none' if accepted else 'named request has no landed acceptance')}.
"""
 dest=M/'kprog/results/verify-tasks/atetframe267';dest.mkdir(parents=True,exist_ok=True)
 for p in [dest/'README.md',dest/'result.md',R/'result.md',C/'cx/atetframe267/result.md']:p.write_text(text)
 for name in ['source-commit.txt','focused-tests-complete.log','instruction-evidence.json','native-region.txt','retained-instruction-evidence.json','prior-vlog.txt','frame-evidence.json','candidate-frame-measurements.json','candidate-comparisons.json','complete.json','load-results.json','generate.sh','prepare-candidate.py','load.py','load-server.py','collect.py','completion.py','report.py']:
  if (R/name).exists():shutil.copyfile(R/name,dest/name)
 for p in R.glob('*.vlog.txt'):shutil.copyfile(p,dest/p.name)
 for p in (R/'results').glob('*/*'):
  if p.name.endswith(('.json','.log.gz')):shutil.copyfile(p,dest/p.name)
 msg=R/'receipt-message.txt';msg.write_text('Record helper release instruction evidence and constant-address candidate state\n')
 with (R/'receipt-commit.log').open('a') as log:
  q=subprocess.run([str(C/'csub/commit.sh'),'atetframe267',str(msg),*[str(p.relative_to(M)) for p in sorted(dest.iterdir()) if p.is_file()]],cwd=M,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
 if q.returncode:raise RuntimeError('receipt commit exit '+str(q.returncode))
 (R/'receipt-head.txt').write_text(subprocess.check_output(['git','-C',str(M),'rev-parse','HEAD'],text=True,stdin=subprocess.DEVNULL))
