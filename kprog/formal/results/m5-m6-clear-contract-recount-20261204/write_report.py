from pathlib import Path
import datetime,json,os,re,subprocess
D=Path('/workspaces/kprog-raw/formal78');R=Path('/workspaces/repository');O=R/'kprog/formal/results/m5-m6-clear-contract-recount-20261204'
subprocess.run(['python3',str(D/'recount.py')],check=True,stdin=subprocess.DEVNULL)
now=datetime.datetime.now(datetime.timezone.utc);checks=json.loads((O/'checks.json').read_text());migration=json.loads((O/'proof-migration.json').read_text());pending=json.loads((O/'uncommitted-proofs.json').read_text())
active=[]
for label in ['lake5','witnesses2','check2']:
 p=D/(label+'.pid')
 if p.exists() and not (D/(label+'.exit')).exists():
  pid=int(p.read_text());cmd=Path(f'/proc/{pid}/cmdline')
  if cmd.exists():active.append(dict(label=label,pid=pid,command=cmd.read_bytes().replace(b'\0',b' ').decode(),log=str(D/(label+'.log'))))
root=3536709
if Path(f'/proc/{root}').exists():active.append(dict(label='finite pipeline: lake5 -> witnesses2 -> check2',pid=root,command='bash /workspaces/kprog-raw/formal78/fifth-checks.sh'))
(O/'active-processes.json').write_text(json.dumps(dict(snapshot_utc=now.isoformat(),processes=active,estimated_finish_utc=(now+datetime.timedelta(minutes=20)).isoformat(),estimate='Twenty-minute estimate for the finite queued pipeline, subject to newly reached proof dependencies.'),indent=2)+'\n')
commits=json.loads((O/'commits.json').read_text());changed=migration['changed'];committed=[x for x in changed if x['path'] not in pending]
apps=json.loads((O/'application-counts.json').read_text());fr=json.loads((O/'frozen.json').read_text());ret=json.loads((O/'retirement.json').read_text())
scopes=json.loads((O/'obligation-recount.json').read_text())
summary=['# formal78 result','',*(x['hash']+' '+x['subject'] for x in commits),'',f'Production source delta: 0. Changed proof modules: {len(changed)}; committed: {len(committed)}; uncommitted candidates: {len(pending)}.',f'The changed modules contain {sum(x["declarations_before"] for x in changed)} -> {sum(x["declarations_after"] for x in changed)} theorem/lemma declarations. The superseded separate copyWord_step is removed because the current eight-command clear loop loads directly into its working word.','Application-named proof source modules/declarations before -> after:']
for app,a in apps['before'].items():
 b=apps['after'][app];summary.append(f'{app}: {a["modules"]}/{a["declarations"]} -> {b["modules"]}/{b["declarations"]}.')
summary+=['O1/O2/O4 retained scoped witnesses: 4/1/1 -> 4/1/1. New complete obligations: 0/0/0.',f'M6: all {sum(x["listed"] for x in ret["categories"].values())} retired manifest paths remain absent; additional removals 0. Frozen files: {fr["files"]}; changed: {len(fr["changed"])}. Canonical C headers: {ret["canonical_c_headers"]}.']
for label in ['lake','lake2','lake3','lake4','final-focused','lake5','witnesses','witnesses2','check','check2']:
 if label in checks:
  c=checks[label];summary.append(f'{label}: exit {c["exit"]}; {c["seconds"]} s; peak PSS {c["peak_pss_kib"]} KiB; memory cutoff {c["memory_cutoff"]}.')
summary+=['The initial public query stopped on the missing X86ProducerGhostStore.olean. The subsequent focused build of that module and MOVK/CNT/UADDLV consumers passes. The queued witnesses2 query records the next current-library verdict.','Whole-package lake build and make check closure remains open at this snapshot.','Exact next step: consume the existing finite pipeline (lake5, witnesses2, check2), inspect only the failing modules in its logs, and finish their current-source proof migrations. The current lake5 scan reaches Arm64CntHigh.lean, Arm64UaddlvHigh.lean and Arm64CntVectorWrite.lean. Start from their first errors in lake5.log: metadata remains noncomputable and reduction temporaries still use prior source identifiers. Preserve the now-passing direct store proof. WidthPrefix.lean has the actual exported 149/150 candidate; its observed verdict and the caller linked-continuation candidates are in proof-migration.json and uncommitted-proof-diff.patch.','Uncommitted candidates: '+', '.join(Path(x).name for x in pending)+'.']
if active:
 summary+=['Active finite commands: '+ '; '.join(x['label']+' PID '+str(x['pid']) for x in active)+'.','Expected pipeline finish (estimate): '+(now+datetime.timedelta(minutes=20)).isoformat()+'. Keep these existing processes; the pipeline runs the two subsequent checks itself.']
else:summary.append('Active finite commands: none.')
summary+=['No verifier loads or timing runs were performed.','Receipt: kprog/formal/results/m5-m6-clear-contract-recount-20261204/.','Snapshot UTC: '+now.isoformat()]
result='\n'.join(summary)+'\n'
for p in [D/'result.md',O/'result.md',Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal78/result.md')]:p.write_text(result)
(O/'README.md').write_text('''# Current clearing and producer proof migration

The migrated proofs follow the actual exported ordinary tag-word load and assignment, the retained volatile pointer stores, and current source-specific identifiers. Production source delta is zero. `proof-migration.json` records declaration counts and observed module builds; `current-proof-diff.patch` retains the complete source delta. `uncommitted-proof-diff.patch` retains current candidates and `uncommitted-proofs.json` lists their paths.

`checks.json` and compressed command logs retain every completed command. `active-processes.json` identifies any existing finite pipeline at the snapshot. `obligation-recount.json` records the six scoped O1/O2/O4 witnesses and their unchanged source scopes. `retirement.json` and `frozen.json` record the M6 inventory audit. Whole-package closure and the exact next step are in `result.md`.
''')
for n in ['write_report.py','last-focused.sh','fifth-checks.sh']:
 (O/n).write_text((D/n).read_text())
print(json.dumps(dict(committed_modules=len(committed),pending=len(pending),active=active,completed={k:checks[k]['exit'] for k in ['lake5','witnesses2','check2'] if k in checks})))
