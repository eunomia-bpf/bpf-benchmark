from pathlib import Path
import datetime,json,re,subprocess
D=Path(__file__).resolve().parent;R=Path('/workspaces/repository')
OUT=R/'kprog/formal/results/m5-m6-producer-writeback-recount-20261203'
checks=json.loads((OUT/'checks.json').read_text())
wanted=json.loads((D/'proof-before.json').read_text())
passed={}
for p in D.glob('*.log'):
 label=p.stem
 if not (D/(label+'.pid')).exists():continue
 for m in re.finditer(r'^.*\] Built (KProgFormal\.[\w.]+)(?: \(|$)',p.read_text(),re.M):
  path='kprog/formal/'+m[1].replace('.','/')+'.lean'
  if path in wanted:passed[path]=dict(check=label,exit=checks.get(label,{}).get('exit'),module_result='built',source_sha256=__import__('hashlib').sha256((R/path).read_bytes()).hexdigest())
(OUT/'module-verdicts.json').write_text(json.dumps(dict(passed=passed,pending=[x for x in wanted if x not in passed]),indent=2)+'\n')
counts=json.loads((OUT/'proof-preservation.json').read_text())
commits=json.loads((OUT/'commits.json').read_text())
utc=datetime.datetime.now(datetime.timezone.utc).isoformat()
active=[]
for n in ['lake','lake2','check2','consumers']:
 if (D/(n+'.pid')).exists() and not (D/(n+'.json')).exists():active.append(n+' PID '+(D/(n+'.pid')).read_text().strip())
blockers=[]
for n in ['lake2','check2']:
 if n in checks and checks[n]['exit']!=0:blockers.append(n+' exits '+str(checks[n]['exit']))
pending_source=subprocess.check_output(['git','diff','--name-only','--',*wanted.keys()],text=True).splitlines()
if pending_source:(OUT/'pending.patch').write_bytes(subprocess.check_output(['git','diff','--',*wanted.keys()]))
elif (OUT/'pending.patch').exists() and (OUT/'pending.patch').stat().st_size==0:(OUT/'pending.patch').unlink()
result=['# formal76 result','',*[(x['hash']+' '+x['subject']) for x in commits],'',
'Production code delta: 0. Proof modules migrated: '+str(len(wanted))+'. Preserved theorem declarations: '+str(sum(c['theorems'] for c in counts['changed']))+'.',
'Committed proof modules: '+str(len(wanted)-len(pending_source))+'; pending draft modules: '+str(len(pending_source))+'.',
'Uncommitted proof paths: '+(', '.join(pending_source) if pending_source else 'none')+'.',
'Focused current-source module checks: '+str(len(passed))+' passed; '+str(len(wanted)-len(passed))+' pending.',
'Application-named proof modules/declarations before -> after:',
'Cilium 568/4717 -> 568/4717.',
'BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.',
'O1/O2/O4 retained scoped witnesses 4/1/1 -> 4/1/1; new complete obligations 0/0/0.',
'M6: all 662 manifest paths absent; additional removals 0; all 1240 frozen source hashes match.',
'',
'Completed command exits: '+', '.join(k+'='+str(v['exit']) for k,v in checks.items())+'.',
'Whole-package lake build and make check closure remains open.' if not all(checks.get(k,{}).get('exit')==0 for k in ['lake2','check2']) else 'Whole-package lake build and make check pass.',
'The combined witness query reached stale downstream objects before full dependency rebuild; retained source scope counts remain 4/1/1.',
'Exact next step: repair KProgFormal/ClightRefinement/Arm64CiliumCallerWriterPrefix.lean:31, rest_source, which reached a kernel deterministic timeout; line 44 cannot resolve that declaration. Keep its statement and existing resource limits. Consume the continuing lake.json/lake.log before starting a fresh full build, then make check.',
'Start from kprog/formal/KProgFormal/ClightRefinement/Arm64CiliumCallerWriterPrefix.lean:31 and '+str(D/'lake.log')+'. The continuing build completed LinkSeen00..12 and LinkTemps0..3.',
'After the complete build, run build.sh witnesses-final lake env lean -j1 '+str(D/'Query.lean')+' and rerun recount.py/package.py for the terminal receipt.',
'Active commands: '+('; '.join(active) if active else 'none')+'.',
'Expected finish: 2026-12-04 01:00Z for the continuing full-build pipeline (estimate; further reached proof failures can extend it).',
'Blocker: Arm64CiliumCallerWriterPrefix.rest_source:31 kernel deterministic timeout; full build and make check closure remains open.',
'Process identities and exact commands: processes.json. The next7.sh queued parent was stopped before lake2 began after the new proof failure; the active full build continues. continuation.txt records the boundary.',
'No verifier load or timing run was performed.',
'Snapshot UTC: '+utc]
text='\n'.join(result)+'\n'
(D/'result.md').write_text(text);(OUT/'result.md').write_text(text)
Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal76/result.md').write_text(text)
(OUT/'README.md').write_text('''# Producer, flag and writeback proof migration

The exported Clight statement and temporary identifiers bind the existing proof steps. Four noncomputable sections retain exported-data definitions. The preservation audit checks every edited file against its entry revision with the exact replacement map; theorem names, execution lengths, heap contracts and proof premises are preserved. Production code delta is zero.

module-verdicts.json distinguishes current-source focused module results from pending checks. checks.json and the compressed logs retain every terminal command, including failures before the recorded fixes. result.md names the current full-build state, exact next step and continuing process identities.

The application-named source counts remain Cilium 568 modules and 4717 declarations; BCC, Katran, OTel, Tetragon and Tracee remain 0/0. The O1/O2/O4 recount retains the six existing witness scopes as 4/1/1, with zero new complete obligations. The scopes are not all-operation acceptance counts.

The M6 manifest lists 662 absent paths: 233 old proofs, 140 generated Lean contracts, 140 JSON contract inputs and 149 generators. The 140 canonical simulator C headers remain. The frozen audit matches all 1240 recorded files. This session removes no legacy source or build product.

Reproduce the source inventory and preservation audit with recount.py and the adjacent baseline and replacement maps. The writeback module preserves 102 theorem declarations. The three initial proof commits preserve 214 declarations across 12 modules; subsequent consumer bindings are recorded separately.
''')
print('validated modules',len(passed),'pending',len(wanted)-len(passed))
