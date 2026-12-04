from pathlib import Path
import datetime,gzip,json,subprocess,hashlib
D=Path('/workspaces/kprog-raw/formal79');O=Path('/workspaces/repository/kprog/formal/results/m5-m6-reduction-caller-recount-20261204')
now=datetime.datetime.now(datetime.timezone.utc)
m=json.loads((O/'proof-migration.json').read_text());counts=json.loads((O/'application-counts.json').read_text());checks=json.loads((O/'checks.json').read_text());commits=json.loads((O/'commits.json').read_text())
active=[]
for p in D.glob('*.pid'):
 pid=int(p.read_text().strip())
 q=subprocess.run(['ps','-p',str(pid),'-o','pid=,ppid=,stat=,etime=,args='],capture_output=True,text=True)
 if q.returncode==0:
  active.append(dict(label=p.stem,pid=pid,ps=q.stdout.strip()))
  log=p.with_suffix('.log')
  if log.is_file():
   data=log.read_bytes()
   with gzip.open(O/(log.name+'.active.gz'),'wb') as z:z.write(data)
   active[-1]['log_snapshot_bytes']=len(data);active[-1]['log_snapshot_sha256']=hashlib.sha256(data).hexdigest()
q=subprocess.run(['ps','-p','3587131','-o','pid=,ppid=,stat=,etime=,args='],capture_output=True,text=True)
if q.returncode==0:active.append(dict(label='finite witness/check2 pipeline',pid=3587131,ps=q.stdout.strip()))
(O/'active-processes.json').write_text(json.dumps(dict(utc=now.isoformat(),processes=active,estimated_finish=(now+datetime.timedelta(minutes=35)).isoformat() if active else None),indent=2)+'\n')
frozen=Path('/workspaces/repository/kprog/formal/results/m5-m6-recount-20261203/frozen-before.json')
fr=json.loads(frozen.read_text());bad=[n for n,h in fr.items() if not Path(n).is_file() or hashlib.sha256(Path(n).read_bytes()).hexdigest()!=h]
audit=json.loads((D/'m6-audit.json').read_text());audit.update(utc=now.isoformat(),head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),frozen_files=len(fr),changed_frozen=bad)
(O/'m6-audit-final.json').write_text(json.dumps(audit,indent=2)+'\n')
errors=[]
for label in ['lake2','check2']:
 p=D/(label+'.log')
 if p.is_file():errors.extend(l for l in p.read_text().splitlines() if l.startswith('error: KProgFormal') or l.startswith('✖'))
(O/'current-failures.json').write_text(json.dumps(errors,indent=2)+'\n')
lines=['# formal79 result','']
for c in commits:lines.append(c['hash']+' '+c['subject'])
rows=m['changed'];committed=[x for x in rows if x['committed']];pending=[x for x in rows if not x['committed']]
lines+=['',f"Production source delta: 0. Proof modules touched: {len(rows)}; committed: {len(committed)}; candidates: {len(pending)}.",
 f"The touched modules retain {sum(x['declarations_before'] for x in rows)} -> {sum(x['declarations_after'] for x in rows)} theorem/lemma declarations.",
 'Application-named source modules/declarations before -> after:']
for app in counts['before']:
 a=counts['before'][app];b=counts['after'][app]
 lines.append(f"{app}: {a['modules']}/{a['declarations']} -> {b['modules']}/{b['declarations']}.")
lines+=['O1/O2/O4 retained scoped witnesses: 4/1/1 -> 4/1/1. New complete obligations: 0/0/0.',
 f"M6: all 662 manifest paths remain absent; additional removals 0; frozen files {len(fr)}, changed {len(bad)}; canonical C headers 140."]
for label,v in checks.items():
 lines.append(f"{label}: exit {v['exit']}; {v['seconds']} s; peak PSS {v['peak_pss_kib']} KiB; memory cutoff {v['memory_cutoff']}; head {v['head']}.")
lines+=['','The formal78 predecessor pipeline reached terminal states: lake5 exit 1, witnesses2 exit 1, check2 exit 2. Their final receipts and logs are retained in predecessor-checks.json and predecessor-*.log.gz.','The three named high-reduction/vector-store modules pass the reductions focused check. The scalar entries and ADD proof pass the scalar check. SUB temporary metadata and all five PUSH locals pass their reached module builds. All five inherited caller candidates are committed.',
'The PUSH RSP candidate follows the actual two-part successor, retains its second part in the continuation and counts the additional sequencing transition. Its current-source verdict remains in the full pipeline.',
'During this session shared arm64 source commits changed 84 of 398 retained generated Lean exports. The source-input and generated-export hash manifests record both states. The new full build reached Arm64NopDeclarations and passed it; its subsequent current-export verdict is recorded in the active log or terminal lake2 receipt. These Lean exports are ignored build products.',
'Whole-package lake build and make check closure remains open at this snapshot.',
'Exact next step: consume the existing lake2 -> witness-core -> witness-sub -> check2 pipeline. Read first errors in /workspaces/kprog-raw/formal79/lake2.log and check2.log, then migrate only those current-source proof consumers. The current source binding files and every pending candidate are listed below and in proof-migration.json; uncommitted-proof-diff.patch preserves their exact edits.',
'Candidate files: '+', '.join(Path(x['path']).name for x in pending)+'.',
'Current reached failures:']
lines.extend(errors[:14] or ['No new refusal has been emitted by the current full build at this snapshot.'])
lines+=['Active processes:']+[f"{x['label']}: PID {x['pid']}." for x in active]
if active:lines.append('Estimated pipeline finish: '+(now+datetime.timedelta(minutes=35)).isoformat()+' (estimate). Preserve these existing processes.')
lines+=['No verifier loads or timing runs were performed.','Receipt: kprog/formal/results/m5-m6-reduction-caller-recount-20261204/.','Snapshot UTC: '+now.isoformat()]
text='\n'.join(lines)+'\n';(D/'result.md').write_text(text);(O/'result.md').write_text(text)
target=Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal79/result.md');target.write_text(text)
print(json.dumps(dict(committed=len(committed),candidates=len(pending),active=active,frozen_changed=bad,failures=len(errors)),separators=(',',':')))
