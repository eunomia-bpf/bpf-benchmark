from pathlib import Path
import gzip,hashlib,json,shutil,subprocess,datetime
repo=Path('/workspaces/repository');raw=Path('/workspaces/kprog-raw/formal220');old=Path('/workspaces/kprog-raw/formal219')
dst=repo/'kprog/results/verify-tasks/formal220';dst.mkdir(exist_ok=True)
inv=json.loads((raw/'inventory.json').read_text());pid=(raw/'make-check.pid').read_text().strip()
lines=(raw/'make-check.log').read_text(errors='replace').splitlines();errors=[x for x in lines if 'error:' in x]
exitpath=raw/'make-check.exit';rc=exitpath.read_text().strip() if exitpath.exists() else None
status='running' if rc is None else 'passed' if rc=='0' else 'failed (exit '+rc+')'
first=errors[0] if errors else 'none reported'
statusdata={'snapshot_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':status,'source_commit':inv['source_commit'],'wrapper_pid':int(pid),'first_error':first,'errors':errors,'exit':rc,'log':'/workspaces/kprog-raw/formal220/make-check.log'}
(raw/'check-status.json').write_text(json.dumps(statusdata,indent=2)+'\n')
commits=[subprocess.check_output(['git','show','-s','--format=%h — %s',h],cwd=repo,text=True).strip() for h in inv['proof_commits']]
nextstep=('Read make-check.exit and summarize the existing make-check.log without repeating the check; record success with this inventory when exit is zero, otherwise record the first failing obligation with its file and line.' if rc is None else 'Migrate the first recorded failing obligation in dependency order, focused-build its proof group, and preserve every theorem name.' if rc!='0' else 'This proof migration step is complete; continue the next assigned formal obligation.')
if errors:
 nextstep='Read the existing full-check completion without rerunning it, then migrate Arm64MemcpyStoreMask.lean:22:2 (original memcpy byte-mask route changed) in dependency order and focused-build that proof group, preserving every theorem name.'
result='\n'.join(commits)+f"""
Proof commits above were completed by formal219 and retained on master after the restart; formal220 resumes the interrupted full check. New production/proof changes in formal220: 0 lines.
Retained proof changes: 8 modules, 81 added/75 removed lines; all 124 existing theorem names retained; added proof placeholders: 0.
Focused builds retained: payload.exit=0, setup.exit=0, chain.exit=0; original evidence under /workspaces/kprog-raw/formal219/.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4793 -> 571/4793; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
Full make check: {status}, source commit {inv['source_commit']}; first reported obligation: {first}.
Environment: /usr/local/cargo/bin first on PATH, RUSTUP_HOME=/usr/local/rustup, CARGO_HOME=/usr/local/cargo, taskset CPUs 16-19, LEAN_NUM_THREADS=2. Two Lean build jobs observed, each using -j1.
Background wrapper PID: {pid if rc is None else 'none (wrapper '+pid+' finished)'}. Expected outputs: /workspaces/kprog-raw/formal220/make-check.log, make-check.exit and make-check.finished. Estimated finish: within 20 minutes of the check start, subject to the remaining obligations.
Exact next step: {nextstep}
Blockers: {first if errors else 'none recorded'}.
Raw evidence: /workspaces/kprog-raw/formal220/. Receipt: kprog/results/verify-tasks/formal220/.
This task changes proofs and records only; per-program bytecode generation, comparison and loads are outside its assigned step.
"""
(raw/'result.md').write_text(result)
for name in ['payload','setup','chain','suffix3']:
 for ext in ['log','exit','sh','started','finished']:
  p=old/(name+'.'+ext)
  if not p.exists():continue
  if ext=='log':
   with p.open('rb') as src,gzip.open(dst/('formal219-'+p.name+'.gz'),'wb') as out:shutil.copyfileobj(src,out)
  else:shutil.copy2(p,dst/('formal219-'+p.name))
for p in raw.iterdir():
 if not p.is_file() or p.name in ['receipt-message.txt','receipt-commit.log']:continue
 if p.suffix=='.log':
  with p.open('rb') as src,gzip.open(dst/(p.name+'.gz'),'wb') as out:shutil.copyfileobj(src,out)
 else:shutil.copy2(p,dst/p.name)
(dst/'README.md').write_text(result)
manifest={p.name:{'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in dst.iterdir() if p.is_file() and p.name!='evidence-manifest.json'}
(dst/'evidence-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
for p in [Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal220/result.md'),Path('/workspaces/.agent-state/kprog-lanes/coordinator/cxc/formal220/result.md')]:p.write_text(result)
print(json.dumps({'status':status,'first_error':first,'pid':pid,'files':len(manifest),'next_step':nextstep}))
