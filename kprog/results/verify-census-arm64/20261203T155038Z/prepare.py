from pathlib import Path
from collections import Counter
import csv,copy,datetime,gzip,hashlib,json,re,shutil,subprocess,tarfile
ROOT=Path('/workspaces/repository');R=Path('/workspaces/kprog-raw/acensus2/acensus21');P=ROOT/'kprog/results/verify-census-arm64/20261203T153746Z'
if (R/'receipt-path.txt').exists():D=ROOT/(R/'receipt-path.txt').read_text().strip()
else:
 D=ROOT/'kprog/results/verify-census-arm64'/datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
 (R/'receipt-path.txt').write_text(str(D.relative_to(ROOT))+'\n')
D.mkdir(parents=True,exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:list(csv.DictReader(p.open(),delimiter='\t'))
def table(name,rows,fields=None):
 with (D/name).open('w') as f:
  w=csv.DictWriter(f,fieldnames=fields or list(rows[0]),delimiter='\t',lineterminator='\n',extrasaction='ignore');w.writeheader();w.writerows(rows)
with tarfile.open(R.parent/'acensus21-result.tar.gz') as t:
 for m in t.getmembers():
  assert m.isfile() and not m.name.startswith('/') and '..' not in Path(m.name).parts
  p=R/'results'/m.name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(t.extractfile(m).read())
original=read(P/'verdicts.tsv');rows=copy.deepcopy(original)
identity=json.loads((R/'input-identity.json').read_text());spark=json.loads((R/'results/candidate-spark-identity.json').read_text());transfer=json.loads((R/'results/transfer-audit.json').read_text())
assert transfer['verified_members']==len(identity['files']) and transfer['files']==identity['files']
assert spark['input_tar_sha256']==sha(R.parent/'acensus21-input.tar.gz')
assert spark['verify_b_sha256']==identity['verify_b_sha256']
for n,h in spark['results'].items():assert sha(R/'results'/n)==h,n
oldident=json.loads((P/'identities.json').read_text()); per=copy.deepcopy(oldident['retained']);updates=[]
for row in rows:
 key=row['key'];p=R/'results'/(key+'.json')
 assert per[key]['B_sha256']==row['B_sha256'],key
 assert per[key]['generation']['source_commit']==row['source_commit'],key
 assert per[key]['generation']['source_commit_end']==row['source_commit_end'],key
 if p.exists():
  assert row['post'] in ['post-jJuo6l','post-nDQfqY']
  result=json.loads(p.read_text());assert result['status']=='accepted' and result['rc']==0
  obj='kprog-raw/acensus2/gen/'+key+'/trusted_arm64.bpf.o'
  assert identity['files'][obj]==row['B_sha256']
  row.update(previous_status=row['status'],previous_phase=row['phase'],previous_log=row['log'],previous_verify_commit=row['verify_commit'],status=result['status'],phase='acensus21-candidate',verify_commit=identity['verify_tool_tree_commit'],verify_b_source_commit=identity['verify_b_source_commit'],verify_b_sha256=identity['verify_b_sha256'],log=str(R/'results'/(key+'.log.gz')))
  per[key].update(previous_loader_record=copy.deepcopy(per[key]),phase=row['phase'],verdict=result,verify_commit=row['verify_commit'],verify_b_source_commit=row['verify_b_source_commit'],verify_b_sha256=row['verify_b_sha256'],load_records_dir=str(R/'results'))
  updates.append(row)
assert len(updates)==2 and len(rows)==325 and len({r['key'] for r in rows})==325
for before,after in zip(original,rows):
 if after['post'] not in ['post-jJuo6l','post-nDQfqY']:assert before==after
# First view of every log is the coordinator's standard one-line summary.
with (D/'vlog-summary.tsv').open('w') as f:
 subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',*[r['log'] for r in rows]],stdout=f,check=True,stdin=subprocess.DEVNULL)
summaries={f[0]:f[1:] for l in (D/'vlog-summary.tsv').read_text().splitlines() if len(f:=l.split('\t'))==6}
assert len(summaries)==325
for r in rows:
 s=summaries[r['log']];assert s[0]==r['status'],r['post']
 r.update(B=s[1],error=s[2],processed=s[3].removeprefix('processed='),stack=s[4].removeprefix('stack='))
 if r['status']=='refused' and not r['error']:
  r.update(previous_status='refused',status='load-error',error='No space left on device; no checker verdict')
  per[r['key']]['checker_status']='unresolved-log-capacity'
cols=list(original[0])+['B','error','processed','stack','verify_b_source_commit','verify_b_sha256','previous_status','previous_phase','previous_log','previous_verify_commit']
table('verdicts.tsv',rows,cols);table('new-verdicts.tsv',updates,cols)
counts=[]
for app in sorted({r['app'] for r in rows}):
 rs=[r for r in rows if r['app']==app];prior=[r for r in original if r['app']==app]
 c=dict(app=app,with_P=len(rs),baseline_accepted=sum(r['baseline']=='accepted' for r in rs),before_accepted=sum(r['status']=='accepted' for r in prior),loaded=len(rs),accepted=sum(r['status']=='accepted' for r in rs),refused=sum(r['status']=='refused' for r in rs),load_errors=sum(r['status']=='load-error' for r in rs),pending=0,generation_failed=0,gained=sum(r['baseline']=='refused' and r['status']=='accepted' for r in rs),lost=sum(r['baseline']=='accepted' and r['status']=='refused' for r in rs));counts.append(c)
counts.append(dict(app='total',**{k:sum(x[k] for x in counts) for k in counts[0] if k!='app'}))
assert (counts[-1]['accepted'],counts[-1]['refused'],counts[-1]['gained'],counts[-1]['lost'])==(187,134,39,0)
table('counts.tsv',counts)
transitions=[dict(direction='refused-to-accepted' if r['status']=='accepted' else 'accepted-to-refused',**r,introducing_commit='',attribution_status='gain listed without bisection') for r in rows if r['status'] in ('accepted','refused') and r['baseline']!=r['status']]
table('transitions.tsv',transitions,['direction',*cols,'introducing_commit','attribution_status'])
(D/'identities.json').write_text(json.dumps(dict(receipt_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),predecessor=str(P.relative_to(ROOT)),per_program=per,new_input_identity=identity,spark_identity=spark,transfer_audit=transfer),indent=2)+'\n')
for name,source in [('input-identity.json',R/'input-identity.json'),('loader-buffer-evidence.txt',R/'loader-buffer-evidence.txt'),('build-identity.txt',Path('/workspaces/kprog-raw/azcopy4/build-identity.txt')),('load.py',R/'load.py'),('collect.py',R/'results/collect.py'),('transfer-audit.json',R/'results/transfer-audit.json'),('source-range-audit.json',P/'source-range-audit.json'),('requests.tsv',P/'requests.tsv'),('before.tsv',P/'counts.tsv'),('prepare.py',Path(__file__))]:shutil.copyfile(source,D/name)
shutil.copyfile(R.parent/'acensus21-result.tar.gz',D/'new-load-records.tar.gz')
# Retain every earlier ENOSPC attempt and add the new result only for these two.
priorerrors=json.loads((P/'load-errors.json').read_text())
for e in priorerrors:
 e['new_status']=next((r['status'] for r in updates if r['key']==e['key']),'')
(D/'prior-load-errors.json').write_text(json.dumps(priorerrors,indent=2)+'\n')
lines=['# arm64 per-program census: first ENOSPC verdicts','',f'UTC {D.name}; predecessor `{P.relative_to(ROOT)}`.','', 'The 325 arm64 requests with P now have 187 accepted checker verdicts, 134 refused checker verdicts and four unresolved ENOSPC loader outcomes. There are no pending generations or generation failures. The 12-02 baseline has 148 accepted: this snapshot has 39 refused-to-accepted transitions and zero accepted-to-refused transitions.','', '| Application | Before accepted / with P | After accepted / with P | 12-02 accepted / with P |','|---|---:|---:|---:|']
for c in counts:lines.append(f'| {c["app"]} | {c["before_accepted"]}/{c["with_P"]} | {c["accepted"]}/{c["with_P"]} | {c["baseline_accepted"]}/{c["with_P"]} |')
lines+=['', 'The session generated zero B and performed exactly two new stock loads, one for each request whose prior ENOSPC attempt carried no checker verdict. All 323 other loader records and all 325 B hashes and generation source records are preserved. The full log scan identifies four additional older ENOSPC records without a checker message: post-OS7OZf, post-TtXbCt, post-VIIGQX and post-xQk7Ho. verdicts.tsv records these four as load-error, retaining their prior recorded status.', '', 'post-jJuo6l / trace_filldir64: accepted, 11,101,048 processed instructions, stack 400; required log size 40,186,783 bytes. post-nDQfqY / trace_security_bpf_map: accepted, 9,890,462 processed instructions, stack 376; required log size 39,929,092 bytes. Both original B objects are unchanged. The original batch151 and batch156 loader attempts remain recorded in prior-load-errors.json and the predecessor receipt.', '', 'The previous binary SHA256 `9e2a2f824b3663bab7ceb995fb6ee0817862ff8cc9a4e8172a2d8ecb537d044e` lacks `__wrap_bpf_prog_load`; its loader allocates 16 MiB plus 4096 bytes for logs. The current binary SHA256 `3f6f5697d60044a7aeefc7112d588ad3683fb0194050c7e54616c12ef18c7b8c` includes the wrapper and reports capacity 536,870,912 bytes. The two required log sizes exceed the old capacity. loader-buffer-evidence.txt records the allocation and symbol evidence.', '', f'New-load verification-tool tree commit `{identity["verify_tool_tree_commit"]}`; verify_guest.py last-change commit `{identity["verify_guest_commit"]}`; verify_b.cpp source commit `{identity["verify_b_source_commit"]}`. The rebuilt binary and linked-library hashes are in build-identity.txt. New loads used the stock checker on spark-9773; the guest powered off after both per-program records were written.', '', 'verdicts.tsv records each retained B source start/end commit, source diffs, B hash, checker message, B index, processed instructions, stack, verification-tool identity and log. Generation start/end differ for 131 retained B; those original intervals remain unchanged. The predecessor source-range-audit.json covers its 23 newly added intervals. identities.json preserves all 325 generation records and original loader identities, plus the two new load identities. input-identity.json and transfer-audit.json establish unchanged original B/proof/native/map inputs and the exact transferred loader. new-load-records.tar.gz retains the two new verdict JSON files, logs, guest shutdown log and collection records. All earlier records remain at the predecessor paths.', '', 'vlog-summary.tsv is the first view of all 325 logs. transitions.tsv lists the 39 baseline gains. No accepted-to-refused program requires bisection.', '', 'Next: resolve the four older ENOSPC attempts without checker verdicts, then group all checker refusals for the next single-problem tasks. This census reports the retained source commit per B and does not regenerate existing translations to a new shared source revision.']
(D/'README.md').write_text('\n'.join(lines)+'\n')
manifest=[dict(file=p.name,sha256=sha(p)) for p in sorted(D.iterdir()) if p.is_file() and p.name!='file-sha256.tsv'];table('file-sha256.tsv',manifest)
print(D);print((D/'counts.tsv').read_text());print('new records',len(updates),'transfer members',transfer['verified_members'])
