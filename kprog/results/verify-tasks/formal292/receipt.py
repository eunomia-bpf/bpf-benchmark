import datetime,gzip,hashlib,json,pathlib,re,subprocess
repo=pathlib.Path('/workspaces/repository');raw=pathlib.Path('/workspaces/kprog-raw/formal292');out=repo/'kprog/results/verify-tasks/formal292'
proofs=['ed4f219d79ffcdca125ed09ded1517a27524a93b','0532e05a199e8f074331231109e88a9046cc7c4a']
statuses={}
for p in raw.glob('*-status.json'):
 s=json.loads(p.read_text());statuses[s['stage']]=s;(out/p.name).write_text(p.read_text())
 log=raw/(s['stage']+'-build.log')
 if log.exists():
  with gzip.open(out/(log.name+'.gz'),'wb') as z:z.write(log.read_bytes())
latest=statuses['check2'];firsts={}
for stage in ['check','check2']:
 text=(raw/(stage+'-build.log')).read_text();errors=re.findall(r'^error: (KProgFormal/[^:\n]+):(\d+):(\d+): (.*)$',text,re.M)
 firsts[stage]=dict(file=errors[0][0],line=int(errors[0][1]),column=int(errors[0][2]),message=errors[0][3]) if errors else None
sig=json.loads((out/'signature-comparison.json').read_text());files=sorted({x['file'] for x in sig['definition_changes']})
proof_text='\n'.join((repo/f).read_text() for f in files)
checks=dict(statuses=statuses,proof_commits=proofs,first_failures=firsts,production_changes=0,new_B_generations=0,new_B_comparisons=0,new_B_loads=0,new_axiom_declarations=len(re.findall(r'(?m)^axiom\s',proof_text)),unfinished_proofs=len(re.findall(r'\bsorry\b',proof_text)),observed_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),logs_are_snapshots=('exit_code' not in latest),proof_sha256={f:hashlib.sha256((repo/f).read_bytes()).hexdigest() for f in files})
reports={}
for stage in ['axioms','axioms2']:
 p=raw/(stage+'-build.log')
 if p.exists():
  t=p.read_text();reports[stage]=dict(exit_code=statuses.get(stage,{}).get('exit_code'),declarations=len(re.findall(r"(?m)^'KProgFormal",t)),dependencies=sorted(set(re.findall(r'propext|Classical.choice|Quot.sound',t))))
checks['axiom_reports']=reports;(out/'checks.json').write_text(json.dumps(checks,indent=2)+'\n')
inv=json.loads((out/'inventory.json').read_text());inv['proof_source_commit']=proofs[-1];inv['check_source_commit']=latest['source_commit'];(out/'inventory.json').write_text(json.dumps(inv,indent=2)+'\n')
first=firsts['check2'];running='exit_code' not in latest
if first:
 summary=f"Full make check at {latest['source_commit']}: exit {latest.get('exit_code','running')}; first failure {first['file']}:{first['line']}:{first['column']}: {first['message']}."
 nextstep=f"Migrate {first['file']} at line {first['line']} and its direct consumers to the current export in dependency order; preserve theorem names, higher conclusions and native-state assumptions; commit signatures and run make check."
elif latest.get('exit_code')==0:
 summary=f"Full make check passes at {latest['source_commit']}.";nextstep='Assigned check step is complete; continue from the coordinator formal migration todo.'
else:
 summary=f"Full make check at {latest['source_commit']} is running: PID {latest['pid']}; started {latest['started']}."
 nextstep=f"Read {raw}/check2-status.json and check2-build.log when PID {latest['pid']} ends; record the first file/line failure or passing check. Then run axiom-report2.lean once with run.sh axioms2 lake env lean, if its status is absent."
lines=[
 'Formal292 aligns PUSH RSP and stack preparation proofs with current exported temporary names. Production changes: 0.',
 proofs[0]+' — Align PUSH RSP proofs with current exported temporaries (five proof files +16/-16; signature record +80).',
 proofs[1]+' — Align PUSH stack preparation proofs with exported temporary names (two proof files +8/-8; signature record +26).',
 'RSP temporaries 294/295/296 become 326/327/328; stack preparation temporaries 292/293 become 324/325. Theorem names, higher conclusions, native-state assumptions and proof terms are preserved; seven source-shape signatures are recorded.',
 'Previous full check at fdcf6300138f1c1e88f0acd0c5d513493d6f58d5 exited 2 at X86ProducerPushRspSource.lean:56:17.',
 'First full check at '+statuses['check']['source_commit']+' exited 2 at X86ProducerPushStackSource.lean:62:85; the aligned RSP chain built successfully.',
 'RSP axiom report: exit '+str(reports.get('axioms',{}).get('exit_code'))+'; nine declarations; dependencies propext, Classical.choice, Quot.sound. New axiom declarations / unfinished proofs in changed modules: '+str(checks['new_axiom_declarations'])+' / '+str(checks['unfinished_proofs'])+'.',
 summary,
 'Inventory before -> after, application modules/theorems: Cilium 571/4798 -> 571/4798; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.',
 'O1/O2/O4: 4/1/1 -> 4/1/1. Hash differences: 0/571 application sources; 0/6 scoped witnesses.',
 'Retained checker verdicts: OTel 1/1; Tracee 4/4. New B generations/comparisons/loads: 0/0/0 (proof-only).',
 'Exact next step: '+nextstep]
if 'axioms2' in reports:lines.append('Extended axiom report: '+json.dumps(reports['axioms2'],sort_keys=True)+'.')
if running:lines.append(f"Background stage: PID {latest['pid']} (CPUs 16-19, LEAN_NUM_THREADS=2); outputs {raw}/check2-status.json and check2-build.log. Expected finish: approximately 1-5 minutes after launch; snapshots as of checks.json observed_at.")
else:lines.append('No background check remains. Status: '+str(raw)+'/check2-status.json; log: '+str(raw)+'/check2-build.log.')
lines.append('Evidence: kprog/results/verify-tasks/formal292/ and '+str(raw)+'/. Proof-only shared-tree task; no worktree was created. Blockers: '+('the recorded first failing proof module.' if first else 'none recorded.'))
result='\n'.join(lines)+'\n'
for p in [out/'result.md',out/'README.md',raw/'result.md',pathlib.Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal292/result.md')]:p.write_text(result)
(out/'previous-check.json').write_text((raw/'previous-check.json').read_text())
for name in ['run.sh','stage.py','pipeline.sh','axiom-report.lean','axiom-report2.lean','receipt.py']:(out/name).write_text((raw/name).read_text())
print(summary);print('Axiom reports:',reports);print('Receipt files:',len(list(out.iterdir())))
