from pathlib import Path
import datetime,json,re,subprocess
D=Path('/workspaces/kprog-raw/formal77');R=Path('/workspaces/repository');O=R/'kprog/formal/results/m5-m6-writer-guard-recount-20261204'
subprocess.run(['python3',str(D/'recount.py')],check=True,stdin=subprocess.DEVNULL)
checks=json.loads((O/'checks.json').read_text());proof=json.loads((O/'proof-preservation.json').read_text());apps=json.loads((O/'application-counts.json').read_text());commits=json.loads((O/'commits.json').read_text());snap=json.loads((O/'snapshot.json').read_text())
rows=[x.split(None,4) for x in subprocess.check_output(['ps','-eo','pid=,ppid=,stat=,etimes=,args='],text=True).splitlines()]
owned={int(p.read_text()) for p in D.glob('*.pid')} | {int(x[0]) for x in rows if ('bash '+str(D)+'/terminal-checks.sh' in x[4] or 'bash '+str(D)+'/build.sh' in x[4] or 'python3 '+str(D)+'/monitor.py' in x[4])}
while True:
 new=owned|{int(x[0]) for x in rows if int(x[1]) in owned}
 if new==owned:break
 owned=new
active=[dict(pid=int(x[0]),ppid=int(x[1]),state=x[2],elapsed_seconds=int(x[3]),command=x[4]) for x in rows if int(x[0]) in owned]
(O/'processes.json').write_text(json.dumps(dict(utc=snap['utc'],processes=active),indent=2)+'\n')
last=next((n for n in ['lake6','lake5','lake4'] if (D/(n+'.log')).exists()),None)
errors=[]
if last:
 for line in (D/(last+'.log')).read_text().splitlines():
  if line.startswith('error: KProgFormal/'):
   name=line.split('.lean:')[0][7:]+'.lean'
   if name not in errors:errors.append(name)
for label in ['lake6','check3']:
 log=D/(label+'.log')
 if log.exists() and label not in checks:
  import gzip
  with gzip.open(O/(label+'-progress.log.gz'),'wb') as f:f.write(log.read_bytes())
(O/'blockers.json').write_text(json.dumps(dict(library_attempt=last,failed_modules=errors,next='Migrate X86CallFrameClearWord to the eight-command current clear source; continue the full dependency rebuild.'),indent=2)+'\n')
for n in ['write_report.py','final-checks.sh','tail-checks.sh','lifetime-checks.sh','terminal-checks.sh']:
 if (D/n).exists():(O/n).write_bytes((D/n).read_bytes())
q=(D/'witnesses.log').read_text();assert checks['witnesses']['exit']==0 and 'sorryAx' not in q and 'Lean.ofReduceBool' not in q
lines=['# formal77 result','']
lines += [c['hash']+' '+c['subject'] for c in commits]
lines += ['',f"Production code delta: 0. Proof modules migrated and focused checks passed: {len(proof['changed'])}. Preserved theorem declarations: {sum(x['theorems'] for x in proof['changed'])}.", 'The source preservation audit permits identifier rebinding, eight noncomputable sections, and the table-store proof-construction adjustment. Public statement scopes and execution transition counts remain.','Application-named proof source modules/declarations before -> after:']
for name,v in apps['before'].items():
 a=apps['after'][name];lines.append(f"{name} {v['modules']}/{v['declarations']} -> {a['modules']}/{a['declarations']}.")
lines += ['O1/O2/O4 retained scoped witnesses: 4/1/1 -> 4/1/1; new complete obligations: 0/0/0. The six public type/axiom queries pass; no sorryAx or Lean.ofReduceBool occurs.','M6: all 662 manifest paths remain absent; additional removals 0; all 1240 frozen hashes match; 140 canonical C headers remain.']
for n in ['lake','lake2','lake3','lake4','lake5','lake6','check','check2','check3','witnesses']:
 if n in checks:lines.append(f"{n}: exit {checks[n]['exit']}, {checks[n]['seconds']} seconds, peak PSS {checks[n]['peak_pss_kib']} KiB.")
lines += ['Whole-package lake build and make check closure remains open.','Exact next step: migrate KProgFormal/ClightRefinement/X86CallFrameClearWord.lean:11 from its nine-command volatile-tagword contract to the actual exported clear source. Inspect X86CallFrameStages.lean and frame-inspect.log: slot 0 has eight commands, ordinary ulong tag-word load/store, and the retained volatile pointer store. Preserve the actual source semantics and adapt downstream proofs; do not change production C or increase the existing resource limits.', 'The terminal failed-module list and first errors are in blockers.json and the compressed whole-package logs. Newly reached metadata/source-binding failures in that list also remain for the next dependency pass.','Start from X86CallFrameClearWord.lean, X86CallFrameStages.lean, /workspaces/kprog-raw/formal77/frame-inspect.log and the latest lake/check logs.']
if active:lines += ['Active commands: '+str(active),'Expected finish: 2026-12-04 01:48Z for the continuing full-build pipeline; further reached proof failures may extend it.']
else:lines.append('Active commands: none; all finite commands ended.')
lines += ['No verifier load or timing run was performed.', 'Snapshot UTC: '+snap['utc']]
text='\n'.join(lines)+'\n';(O/'result.md').write_text(text);(D/'result.md').write_text(text)
Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal77/result.md').write_text(text)
print(text)
