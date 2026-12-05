from pathlib import Path
import subprocess,json,re,datetime,shutil
root=Path('/workspaces/repository');r=Path('/workspaces/kprog-raw/formal123');out=root/'kprog/formal/results/m5-m6-formal123-20261205'
def git(*a):return subprocess.check_output(['git',*a],cwd=root,text=True,stdin=subprocess.DEVNULL).strip()
paths=git('diff','--name-only','cd2065e1b1','HEAD','--','kprog/formal/KProgFormal/ClightRefinement').splitlines()
commits=git('log','--format=%H','--reverse','cd2065e1b1..HEAD','--',*paths).splitlines();r.joinpath('commits.txt').write_text('\n'.join(commits)+'\n')
checks={}
for p in paths:
 n=Path(p).stem;log=n+'-final' if n=='Arm64CompareCall' else n;f=r/(log+'.rc')
 if f.exists():checks[n]=dict(exit=int(f.read_text().strip()),log=str(r/(log+'.log')))
 else:
  lines=[l for l in r.joinpath('direct-sources.log').read_text().splitlines() if ('Built KProgFormal.ClightRefinement.'+n+' ') in l];assert lines,n
  checks[n]=dict(exit=0,log=str(r/'direct-sources.log'),build_line=lines[-1])
assert all(v['exit']==0 for v in checks.values()),checks
r.joinpath('module-checks.json').write_text(json.dumps(checks,indent=2)+'\n')
now=datetime.datetime.now(datetime.timezone.utc);d=dict(pid=int(r.joinpath('closure4.pid').read_text()),snapshot_utc=now.isoformat(),driver=str(r/'closure4.sh'),source_commit=git('rev-parse','HEAD'),estimated_closure_finish_utc=(now+datetime.timedelta(minutes=5)).isoformat(),expected_full_finish='20 to 60 minutes after full.sh starts; estimate only',on_closure_success='full.sh runs lake build followed by make check',outputs=[str(r/n) for n in ['closure4.log','closure4.rc','full.log','full.rc','check.log','check.rc']]);r.joinpath('background.json').write_text(json.dumps(d,indent=2)+'\n')
s=r.joinpath('receipt.py').read_text().replace("'closure.sh','closure2.sh','closure3.sh'","'closure.sh','closure2.sh','closure3.sh','closure4.sh'");r.joinpath('receipt.py').write_text(s)
subprocess.run(['python3',str(r/'receipt.py')],check=True,stdin=subprocess.DEVNULL)
for n in ['module-checks.json','finish.py','full-source.txt','full-start.txt']:
 if r.joinpath(n).exists():shutil.copyfile(r/n,out/n)
head=git('rev-parse','HEAD');delta=git('diff','--numstat','cd2065e1b1','HEAD','--',*paths);patch=git('diff','--unified=0','cd2065e1b1','HEAD','--',*paths)
adds=[l[1:] for l in patch.splitlines() if l.startswith('+') and not l.startswith('+++')]
review=json.loads(out.joinpath('self-review.json').read_text());review.update(new_admissions=sum(bool(re.search(r'\b(sorry|admit|axiom|unsafe)\b',l)) for l in adds),focused_modules=len(checks),focused_passed=sum(v['exit']==0 for v in checks.values()),scope='Lean proofs and receipts only; runtime source and benchmark settings unchanged',statement_migration='materialize_end now states the current register-selector premises explicitly; end_bound derives them from Fin 31 and retains its outer interface',missing_original_source_identities=2)
out.joinpath('self-review.json').write_text(json.dumps(review,indent=2)+'\n')
def state(n):return r.joinpath(n+'.rc').read_text().strip() if r.joinpath(n+'.rc').exists() else 'running' if r.joinpath(n+'.log').exists() else 'not started'
errors=[]
if r.joinpath('closure4.log').exists():
 for l in r.joinpath('closure4.log').read_text().splitlines():
  if 'error:' in l and '.lean:' in l and l not in errors:errors.append(l)
status=dict(closure4=state('closure4'),full_build=state('full'),make_check=state('check'),closure_errors=errors)
out.joinpath('final-status.json').write_text(json.dumps(status,indent=2)+'\n')
apps=json.loads(out.joinpath('application-counts.json').read_text());o=json.loads(out.joinpath('obligation-recount.json').read_text());m=json.loads(out.joinpath('m6-audit.json').read_text());targets=len(set(re.findall(r'KProgFormal\.[\w.]+',r.joinpath('closure4.sh').read_text())))
body=f'''# Exported continuation proof migration
{len(commits)} proof commits are pushed; all {len(checks)} changed modules pass their focused Lean checks. The original five named failures pass. Runtime-source changes 0; new admissions {review['new_admissions']}; generated B 0; checker loads 0; timing runs 0.
Application proof inventory (modules/theorems): Cilium 568/4731 -> {apps['after']['Cilium']['modules']}/{apps['after']['Cilium']['declarations']}; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0. These are application-named proof declarations, not program-acceptance counts.
O1/O2/O4 retained scoped witnesses 4/1/1 -> {o['retained_scoped_witnesses_after']['O1']}/{o['retained_scoped_witnesses_after']['O2']}/{o['retained_scoped_witnesses_after']['O4']}; new complete obligations 0/0/0. M5 remains open.
M6: 662/662 retired paths absent; 1240/1240 frozen hashes match; 140 canonical C headers retained. Additional removals 0; existing cleanup-log.md:393 retirement entries apply.
Two original arm_source identities remain unresolved: Arm64CiliumCallerMemoryWriterPrefix.arm_source and Arm64CiliumCallerMOVMemoryWriterPrefix.arm_source. Their original armBody/parts.otherArm assignment was removed by the current export. declaration-audit.json retains both exact original statements and removal commits. No current declaration is counted as proving either original identity. Restoring a new detached statement about a constructed assignment would not resolve their actual-source identity.
The materialize_end proof explicitly states the current register-selector premises. end_bound derives them from its existing Fin 31 register input. All other edits align exported temporary names, source continuation nodes or composed transition counts.
Verification source at snapshot: {head}. The original 67-target closure plus the changed modules' direct dependents has {targets} unique targets. closure4={status['closure4']}; full lake build={status['full_build']}; make check={status['make_check']}. Earlier failed builds retain their own logs and statuses.
Background driver PID {d['pid']}; outputs under {r}/: closure4.log/rc, full.log/rc, check.log/rc. Estimated closure finish {d['estimated_closure_finish_utc']}; full pipeline estimate 20-60 minutes after it starts. No session waits for the job.
Exact next step: read closure4.rc and closure4.log. On exit 0, its driver automatically runs full.sh; collect full.rc, check.rc and full-source.txt after that pipeline finishes. On exit 1, migrate the first failing modules shown below, check their direct dependents from dependents.json, then rerun the closure. Start from {out}/closure4.sh, module-checks.json, declaration-audit.json and final-status.json. The two original arm_source identities require an explicit source-identity migration decision; they remain uncounted.
'''
body+='\n'.join(errors[:12])+'\nUnrelated dirty paths, including results/m5-cilium-caller-export/packaging.json, are preserved. Pending task proof edits: none.\nProof commits:\n'
body+='\n'.join(git('show','-s','--format=%H %s',c) for c in commits)+'\n'
out.joinpath('README.md').write_text(body);Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal123/result.md').write_text(body)
print('status',status,'commits',len(commits),'modules',len(checks),'targets',targets)
print('commits',[(c[:10],git('show','-s','--format=%s',c)) for c in commits])
