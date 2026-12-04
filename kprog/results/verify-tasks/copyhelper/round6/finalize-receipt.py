from pathlib import Path
import json,subprocess,csv,collections,shutil,hashlib,datetime
R=Path('/workspaces/kprog-raw/copyhelper/round6');D=R/'receipt';T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
xs=json.loads((R/'comparisons.json').read_text())
for x in xs:
 if x['status']!='pending-first-load':continue
 p=subprocess.run(['python3',str(T/'vindex.py'),'lookup',x['B'],x['context']],stdin=subprocess.DEVNULL,capture_output=True,text=True)
 if p.returncode==0:
  v=json.loads(p.stdout);x.update(status=v['verdict'],log=v['log'],mode='retained-after-alias-load')
 elif p.returncode!=1:raise RuntimeError(p.stdout+p.stderr)
assert len(xs)==40 and all(x['status'] in ('accepted','refused') for x in xs),collections.Counter(x['status'] for x in xs)
(R/'comparisons.json').write_text(json.dumps(xs,indent=2)+'\n')
subprocess.run(['python3',str(R/'report.py')],stdin=subprocess.DEVNULL,check=True)
xs=json.loads((R/'comparisons.json').read_text());before=json.loads((R/'before.json').read_text())
rows=[]
for arch in ['arm64','x86']:
 for app in ['tetragon','tracee']:
  a=[x for x in before if x['arch']==arch and x['app']==app];b=[x for x in xs if x['arch']==arch and x['app']==app]
  rows.append(dict(arch=arch,application=app,requests=len(a),accepted_before_latest=sum(x['latest']['verdict']=='accepted' for x in a),accepted_candidate=sum(x['status']=='accepted' for x in b),refused_candidate=sum(x['status']=='refused' for x in b)))
with (D/'application-cohort-counts.tsv').open('w') as f:
 w=csv.DictWriter(f,rows[0].keys(),delimiter='\t');w.writeheader();w.writerows(rows)
key=lambda x:x['arch']+'/'+x['post']
old={key(x) for x in before if x['latest']['verdict']=='accepted'};new={key(x) for x in xs if x['status']=='accepted'}
info=dict(snapshot=datetime.datetime.now(datetime.timezone.utc).isoformat(),candidate=(R/'source-commit.txt').read_text().strip(),newly_accepted=sorted(new-old),accepted_before_latest_absent_from_candidate=sorted(old-new),modes=dict(collections.Counter(x['mode'] for x in xs)),actual_first_loads=sum(x['mode']=='first-changed-B-load' for x in xs),verdicts=dict(collections.Counter(x['status'] for x in xs)),refusals=dict(collections.Counter(x.get('checker_message','') for x in xs if x['status']=='refused')))
(R/'disposition.json').write_text(json.dumps(info,indent=2)+'\n');shutil.copyfile(R/'disposition.json',D/'disposition.json')
for name in ['production.patch','production-stat.txt','production-commits.txt','runtime-state.json','runtime-result.tar.gz','runtime7-result.tar.gz','readonly-emitted-source.json','post-tOqwks-refusal-tail.txt','post-DdXTqg-refusal-tail.txt','report.py','compare.py','package.py','collect.py','generate.sh','generate-x86.sh','generate.log','generate-x86.log','generate.rc','generate-x86.rc','load-x86-round6.py','load-x86-round6.log','run-x86-guest.sh','verify_guest-copyhelper6.py','x86-identity.json','x86-first-load.tsv','x86-guest.log','x86-load.rc','x86-driver.rc','transfer7-stopped.txt','finalize-receipt.py']:
 if (R/name).exists():shutil.copyfile(R/name,D/name)

for p in R.glob('x86-batch*'):
 if p.is_file():shutil.copyfile(p,D/p.name)
shutil.copyfile(R/'bulk-copy-proof.md',D/'bulk-copy-proof.md')
print(json.dumps(info,indent=2));print((D/'application-cohort-counts.tsv').read_text())
