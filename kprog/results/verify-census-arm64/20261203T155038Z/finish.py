from pathlib import Path
from collections import Counter,defaultdict
import csv,copy,datetime,gzip,hashlib,json,re,shutil,subprocess
ROOT=Path('/workspaces/repository');R=Path('/workspaces/kprog-raw/acensus2/acensus21');D=ROOT/(R/'receipt-path.txt').read_text().strip();E=R/'extra';V=E/'results'
read=lambda p:list(csv.DictReader(p.open(),delimiter='\t'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def table(name,rows,fields=None):
 with (D/name).open('w') as f:
  w=csv.DictWriter(f,fieldnames=fields or list(rows[0]),delimiter='\t',lineterminator='\n',extrasaction='ignore');w.writeheader();w.writerows(rows)
rows=read(D/'verdicts.tsv');original=read(ROOT/'kprog/results/verify-census-arm64/20261203T153746Z/verdicts.tsv');bypost={r['post']:r for r in original}
identities=json.loads((D/'identities.json').read_text());extra=json.loads((E/'input-identity.json').read_text());spark=json.loads((V/'candidate-spark-identity.json').read_text());current=identities['new_input_identity']
assert spark['verify_b_sha256']==current['verify_b_sha256']
assert spark['input_archive_sha256']==sha(R.parent/'acensus21-extra-input.tar.gz')
assert spark['verified_members']==len(extra['files'])
assert spark['verification_tool_sha256']==current['files']['repository/kprog/verify/verify_guest.py']
new=[]
for row in rows:
 p=V/(row['key']+'.json')
 if not p.exists():continue
 key=row['key'];old=bypost[row['post']];v=json.loads(p.read_text());assert v['status']=='accepted' and v['rc']==0
 assert extra['files']['kprog-raw/acensus2/gen/'+key+'/trusted_arm64.bpf.o']==row['B_sha256']
 row.update(previous_status=old['status'],previous_phase=old['phase'],previous_log=old['log'],previous_verify_commit=old['verify_commit'],status=v['status'],phase='acensus21-extra',verify_commit=current['verify_tool_tree_commit'],verify_b_source_commit=current['verify_b_source_commit'],verify_b_sha256=current['verify_b_sha256'],log=str(V/(key+'.log.gz')))
 per=identities['per_program'][key];per.update(previous_loader_record=copy.deepcopy(per),checker_status='accepted',phase=row['phase'],verdict=v,verify_commit=row['verify_commit'],verify_b_source_commit=row['verify_b_source_commit'],verify_b_sha256=row['verify_b_sha256'],load_records_dir=str(V));new.append(row)
assert len(new)==4
with (D/'vlog-summary.tsv').open('w') as f:subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',*[r['log'] for r in rows]],stdout=f,check=True,stdin=subprocess.DEVNULL)
summaries={f[0]:f[1:] for l in (D/'vlog-summary.tsv').read_text().splitlines() if len(f:=l.split('\t'))==6}
for row in rows:
 s=summaries[row['log']];assert s[0]==row['status']
 row.update(B=s[1],error=s[2],processed=s[3].removeprefix('processed='),stack=s[4].removeprefix('stack='))
 assert row['status'] in ('accepted','refused')
 if row['status']=='refused':assert row['error'],row['post']
 for k in ['source_commit','source_commit_end','source_diff','source_diff_end','B_sha256']:assert row[k]==bypost[row['post']][k]
assert Counter(r['status'] for r in rows)==Counter(accepted=191,refused=134)
columns=list(rows[0]);table('verdicts.tsv',rows,columns)
newrows=[r for r in rows if r['phase'].startswith('acensus21')];assert len(newrows)==6
table('new-verdicts.tsv',newrows,columns)
identities.update(final_receipt_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),extra_input_identity=extra,extra_spark_identity=spark)
(D/'identities.json').write_text(json.dumps(identities,indent=2)+'\n')
counts=[]
for app in sorted({r['app'] for r in rows}):
 rs=[r for r in rows if r['app']==app];prior=[r for r in original if r['app']==app]
 counts.append(dict(app=app,with_P=len(rs),baseline_accepted=sum(r['baseline']=='accepted' for r in rs),before_accepted=sum(r['status']=='accepted' for r in prior),loaded=len(rs),accepted=sum(r['status']=='accepted' for r in rs),refused=sum(r['status']=='refused' for r in rs),load_errors=0,pending=0,generation_failed=0,gained=sum(r['baseline']=='refused' and r['status']=='accepted' for r in rs),lost=sum(r['baseline']=='accepted' and r['status']=='refused' for r in rs)))
counts.append(dict(app='total',**{k:sum(x[k] for x in counts) for k in counts[0] if k!='app'}));assert (counts[-1]['accepted'],counts[-1]['gained'],counts[-1]['lost'])==(191,43,0)
shutil.copyfile(D/'counts.tsv',D/'intermediate-counts.tsv');table('counts.tsv',counts)
transitions=[dict(direction='refused-to-accepted',**r,introducing_commit='',attribution_status='gain listed without bisection') for r in rows if r['baseline']!=r['status']]
table('transitions.tsv',transitions,['direction',*columns,'introducing_commit','attribution_status'])
requests=R.parent/'requests.tsv';reqrows=[s.split('\t') for s in requests.read_text().splitlines()];assert len(reqrows)==349
assert {r[0]+'-'+r[2] for r in reqrows if r[3]}=={r['key'] for r in rows}
shutil.copyfile(requests,D/'requests.tsv');shutil.copyfile(E/'input-identity.json',D/'extra-input-identity.json');shutil.copyfile(E/'load.py',D/'extra-load.py');shutil.copyfile(R/'extra-package.py',D/'extra-package.py');shutil.copyfile(R.parent/'acensus21-extra-result.tar.gz',D/'extra-load-records.tar.gz');shutil.copyfile(Path(__file__),D/'finish.py')
# Group unchanged checker refusals by application and the diagnostic emitted at the refusal.
groups=defaultdict(list)
for r in rows:
 if r['status']=='refused':groups[(r['app'],r['error'])].append(r)
lines=['# First checker refusal groups','','All 134 refused arm64 requests are listed below by application and checker message. Six ENOSPC attempts without checker verdicts have their first accepted verdicts in new-verdicts.tsv.']
grouprows=[]
for (app,error),rs in sorted(groups.items()):
 lines+=['',f'## {app}: refused; {len(rs)} requests','',error,'',', '.join(sorted(r['post'] for r in rs))]
 for r in rs:grouprows.append(dict(app=app,error=error,post=r['post'],entry=r['entry'],B=r['B'],processed=r['processed'],source_commit=r['source_commit'],source_commit_end=r['source_commit_end'],B_sha256=r['B_sha256'],verify_commit=r['verify_commit'],log=r['log']))
assert len(grouprows)==134 and len({r['post'] for r in grouprows})==134
(D/'groups.md').write_text('\n'.join(lines)+'\n');table('refusal-groups.tsv',grouprows)
(D/'audit.json').write_text(json.dumps(dict(requests=349,with_P=325,without_P=24,accepted=191,refused=134,refusal_groups=len(groups),new_generation=0,new_loads=6,baseline_gains=43,baseline_losses=0,unresolved_loader_errors=0,preserved_B_hashes=325,preserved_generation_source_intervals=325,source_intervals_with_different_heads=sum(r['source_commit']!=r['source_commit_end'] for r in rows),extra_verified_transfer_members=spark['verified_members']),indent=2)+'\n')
print(D);print((D/'counts.tsv').read_text());print('groups',len(groups));print('\n'.join(f'{len(rs):3} {app}: {e}' for (app,e),rs in sorted(groups.items())))
