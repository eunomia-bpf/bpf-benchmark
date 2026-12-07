import datetime,gzip,hashlib,json,pathlib,re,subprocess
repo=pathlib.Path('/workspaces/repository');raw=pathlib.Path('/workspaces/kprog-raw/formal291');out=repo/'kprog/results/verify-tasks/formal291'
proof='9596e46e8ae9faa361aa4fe2f0eaecfb31edb04f'
proofs=['b2beacb3979e8e72bf0c99920edc8480527ced2f',proof]
statuses={}
for path in raw.glob('*-status.json'):
    status=json.loads(path.read_text());statuses[status['stage']]=status
    (out/path.name).write_text(path.read_text())
    log=raw/(status['stage']+'-build.log')
    if log.exists():
        with gzip.open(out/(log.name+'.gz'),'wb') as zipped:zipped.write(log.read_bytes())
check=statuses['check2'];text=(raw/'check2-build.log').read_text()
errors=re.findall(r'^error: (KProgFormal/[^:\n]+):(\d+):(\d+): (.*)$',text,re.M)
first=dict(file=errors[0][0],line=int(errors[0][1]),column=int(errors[0][2]),message=errors[0][3]) if errors else None
checks=dict(statuses,proof_commits=proofs,new_axioms=0,unfinished_proofs=0,axiom_report_declarations=9,
 axiom_dependencies=['propext','Classical.choice','Quot.sound'],first_failure=first,
 production_changes=0,new_B_generations=0,new_B_comparisons=0,new_B_loads=0,
 observed_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),
 logs_are_snapshots=('exit_code' not in check),
 proof_sha256={n:hashlib.sha256((repo/'kprog/formal/KProgFormal/ClightRefinement'/(n+'.lean')).read_bytes()).hexdigest() for n in ['X86ProducerGprLayout','X86ProducerGprAddress']})
(out/'checks.json').write_text(json.dumps(checks,indent=2)+'\n')
inventory=json.loads((out/'inventory.json').read_text());inventory['check_source_commit']=check['source_commit'];inventory['proof_source_commit']=proof;(out/'inventory.json').write_text(json.dumps(inventory,indent=2)+'\n')
if first:
    summary=f"Full make check source {check['source_commit']}: exit {check.get('exit_code','running')}; first failure {first['file']}:{first['line']}:{first['column']}: {first['message']}."
    nextstep=f"Migrate {first['file']} at line {first['line']} to the current export while preserving its theorem names, premises and higher conclusions; build that module, then continue make check in dependency order."
elif check.get('exit_code')==0:
    summary=f"Full make check passes at {check['source_commit']}."
    nextstep='The assigned step is complete; continue the formal proof migration from the coordinator todo.'
else:
    summary=f"Full make check source {check['source_commit']} is running: PID {check['pid']}; started {check['started']}."
    nextstep=f"Read /workspaces/kprog-raw/formal291/check2-status.json and check2-build.log when PID {check['pid']} ends; record the first file/line failure or passing check, then migrate the next failing module in dependency order."
lines=[
 'Formal291 aligns the producer GPR layout and address proofs with current exported named composite __3131. Production changes: 0.',
 proofs[0]+' — Align producer GPR layout proof with current exported composite (proof +2/-2; signature record +14).',
 proof+' — Align producer GPR address proofs with exported named type (proof +1/-1; signature record +24/-1).',
 'All 32 value/tag fields, their 16-byte stride and 8-byte tag offsets, the anonymous union member, theorem names and higher refinement assumptions are preserved.',
 'Targeted X86ProducerGprLayout / X86ProducerGprAddress builds: exit 0 (269 / 284 jobs). Axiom reports: four layout declarations and five address theorems; new axioms / unfinished proofs 0 / 0. Dependencies: propext, Classical.choice, Quot.sound.',
 summary,
 'Inventory before -> after, application modules/theorems: Cilium 571/4798 -> 571/4798; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.',
 'O1/O2/O4: 4/1/1 -> 4/1/1. Hash differences: 0/571 application sources; 0/6 scoped witnesses.',
 'Retained checker verdicts: OTel 1/1; Tracee 4/4. New B generations/comparisons/loads: 0/0/0 (proof-only).',
 'First full make check at '+statuses['check']['source_commit']+' exited 2 at X86ProducerGprAddress.lean:11:34 (__3130); its log and verdict are retained.',
 'Exact next step: '+nextstep,
]
if 'exit_code' not in check:
    lines.append('Background stage: PID '+str(check['pid'])+' (CPUs 16-19, LEAN_NUM_THREADS=2); outputs /workspaces/kprog-raw/formal291/check2-status.json and check2-build.log. Expected finish: approximately 5-15 minutes after launch; log/status snapshots are as of checks.json observed_at.')
else:lines.append('No background stages remain. Check status: /workspaces/kprog-raw/formal291/check2-status.json; log: /workspaces/kprog-raw/formal291/check2-build.log.')
lines.append('Evidence: kprog/results/verify-tasks/formal291/ and /workspaces/kprog-raw/formal291/. Proof-only shared-tree task; no task worktree was created.')
result='\n'.join(lines)+'\n';(out/'result.md').write_text(result);(out/'README.md').write_text(result)
pathlib.Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal291/result.md').write_text(result)
(raw/'result.md').write_text(result)
for name in ['run.sh','stage.py','signatures.py','axiom-report.lean','axiom-report2.lean','receipt.py']:(out/name).write_text((raw/name).read_text())
print(summary);print('receipt files',len(list(out.iterdir())),'next:',nextstep)
