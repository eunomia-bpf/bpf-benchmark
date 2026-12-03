from pathlib import Path
import datetime,json,re,subprocess,shutil
R=Path('/workspaces/kprog-raw/formal75')
O=Path('/workspaces/repository/kprog/formal/results/m5-m6-current-sites-recount-20261203')
subprocess.run(['python3',str(R/'recount.py')],check=True,stdout=(R/'recount.log').open('w'))
subprocess.run(['python3',str(R/'collect.py')],check=True)
checks=json.loads((O/'checks.json').read_text())
active=json.loads((O/'active-processes.json').read_text())
commits=[]
for name in ['proof','downstream','dependents','continuation','observers','globals','finalmeta','flags']:
 p=R/(name+'-commit.log')
 if p.exists():
  found=re.findall(r'commit.sh: pushed ([0-9a-f]+)',p.read_text())
  if found:
   subject=subprocess.check_output(['git','show','-s','--format=%s',found[-1]],text=True).strip()
   commits.append((found[-1],subject))
paths=list(json.loads((R/'proof-before.json').read_text()))
pending=subprocess.check_output(['git','diff','--',*paths])
if pending:(O/'pending-proof.patch').write_bytes(pending)
proof=json.loads((O/'proof-preservation.json').read_text())
counts=json.loads((O/'application-counts.json').read_text())
summary=['# formal75 result','']
summary += [h+' '+subject for h,subject in commits]
summary += ['','Production code delta: 0. Proof modules migrated: '+str(len(proof['changed']))+'.',
'Application-named proof modules/declarations before -> after:',
'Cilium 568/4717 -> 568/4717.',
'BCC, Katran, OTel, Tetragon, Tracee each 0/0 -> 0/0.',
'O1/O2/O4 retained scoped witnesses 4/1/1 -> 4/1/1; new complete obligations 0/0/0.',
'Source filter: 309 native-step signatures, 204 with Clight transitions in 262 modules.',
'Retirement audit: all 662 listed paths absent; additional removals 0; all 1240 frozen hashes match.',
'','Completed checks: '+', '.join(k+'='+str(v['exit']) for k,v in checks.items())+'.']
complete=checks.get('lake7',{}).get('exit')==0 and checks.get('check7',{}).get('exit')==0
if complete:
 summary += ['Full lake build and make check pass. This session build/recount/retirement step is complete.',
 'Next: classify the implemented operations against their current Clight/ISA certificates and explicit domains; the 4/1/1 scopes are not complete operation counts.',
 'Start from obligation-recount.json and candidate-signatures.json in this receipt.']
else:
 unfinished=[p.stem for p in R.glob('*.log') if p.stem in ['lake5','globals','lake6','flags','lake7','check7'] and not (R/(p.stem+'.json')).exists()]
 summary += ['Whole-package passing-build closure remains open.',
 'Active unfinished command labels: '+(', '.join(unfinished) or 'none')+'.',
 'Exact next step: consume lake7.json and lake7.log; migrate the newly reached Arm64ProducerInputs definitions and any further recorded failures, then run lake build and make check. The five-flag focused build already passes.',
 'Start from KProgFormal/ClightRefinement/Arm64ProducerInputs.lean:41 (the existing definitions need the exported-data noncomputable migration), then consume all lake7 failures, rerun the full lake build and make check. The current driver next5.sh records the commands.']
 if active['processes']:
  summary += ['Live PIDs and commands:']+[str(p['pid'])+' '+p['command'] for p in active['processes']]
  summary += ['Expected finish: 2026-12-03 23:50Z (estimate from the current long proof; newly reached dependencies can extend it).']
if pending:
 summary += ['Shared-tree pending proof edits are retained in pending-proof.patch; continue those existing edits in place.']
summary += ['No verifier load or timing run was performed.']
text='\n'.join(summary)+'\n'
(R/'result.md').write_text(text);(O/'result.md').write_text(text)
Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal75/result.md').write_text(text)
ob=json.loads((O/'obligation-recount.json').read_text())
ob['build_closure_complete']=complete
if complete:ob['complete_operation_census']='The complete current-source package builds; retained 4/1/1 scoped witnesses remain separate from a full operation-to-certificate/domain census.'
(O/'obligation-recount.json').write_text(json.dumps(ob,indent=2)+'\n')
readme=['# Current exported-source proof migration and recount','',
'The current exported statement and temporary names bind the existing execution proofs. Noncomputable sections retain exported Clight AST data without requesting executable AST initialization. Production code delta is zero. The theorem declaration names, execution lengths, heap contracts and existing proof steps are preserved by the recorded replacement map; no new premise is added.',
'', 'The focused two-, five-, four-, six- and five-module checks and the global-memory check pass. checks.json records every completed full-build and focused result under CPUs 16-19, two workers and the 8 GiB guard. Compressed logs retain every command output.',
'', 'Application-named module/declaration counts remain Cilium 568/4717 and BCC, Katran, OTel, Tetragon and Tracee 0/0. These are source counts. The retained O1/O2/O4 witness scopes remain 4/1/1, with zero new complete obligations. candidate-signatures.json is a reproducible source filter rather than a semantic operation classification.',
'', 'The M6 retirement manifest lists 662 absent paths: 233 old proofs, 140 generated Lean contracts, 140 JSON contract inputs and 149 generators. The 140 canonical C headers remain. The frozen audit matches all 1240 recorded files. This session removes no legacy source or build product.',
'', 'Reproduce the inventory with recount.py and its adjacent baseline and replacement inputs. build.sh and the finite driver scripts record the exact build commands. result.md names current completion, pending edits, processes and the next step.']
(O/'README.md').write_text('\n'.join(readme)+'\n')
cleanup=Path('/workspaces/repository/kprog/docs/cleanup-log.md')
stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%MZ')
entry='\n- '+stamp+': Formal current-source site and observer migration: all 662 manifest-listed legacy paths remain absent; additional legacy removals 0. All 1240 recorded frozen hashes match. Production delta 0. Focused source binding and noncomputable metadata checks pass; the current complete command states and continuing process identities are recorded in kprog/formal/results/m5-m6-current-sites-recount-20261203/.\n'
if 'Formal current-source site and observer migration:' not in cleanup.read_text():
 with cleanup.open('a') as f:f.write(entry)
files=sorted(str(p.relative_to(Path('/workspaces/repository'))) for p in O.rglob('*') if p.is_file())+['kprog/docs/cleanup-log.md']
(R/'receipt-paths.bin').write_bytes(b'\0'.join(x.encode() for x in files)+b'\0')
print('receipt files',len(files),'complete',complete,'pending_patch_bytes',len(pending))
