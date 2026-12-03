from pathlib import Path
import collections,csv,datetime,hashlib,json,subprocess,tarfile,shutil
ROOT=Path('/workspaces/repository');R=Path('/workspaces/kprog-raw/acensus18');O=R.parent/'acensus2';PREV=ROOT/'kprog/results/verify-census-arm64/20261203T081903Z'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT,text=True,stdin=subprocess.DEVNULL).strip()
prevrows={x['key']:x for x in csv.DictReader((PREV/'verdicts.tsv').open(),delimiter='\t')};old=json.loads((PREV/'identities.json').read_text())['retained'];new=json.loads((R/'new-originals.json').read_text());index=dict(old)
for k,v in new.items():assert k not in index;index[k]=v
stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ');D=ROOT/'kprog/results/verify-census-arm64'/stamp;D.mkdir(parents=True);(R/'receipt-dir').write_text(str(D)+'\n')
rows=[];counts=collections.defaultdict(collections.Counter);before=collections.defaultdict(collections.Counter);audit={};logs=[];artifacts=set();transfer=[]
for k,p in prevrows.items():
 row=dict(p);b=before[p['app']];b[p['status']]+=1;b['loaded']+=p['status'] in ('accepted','refused')
 if k in new:
  rec=new[k];g=rec['generation'];d=Path(rec['records_dir']);st=rec['verdict']['status'];row.update(status=st,source_commit=g.get('source_commit',''),source_commit_end=g.get('source_commit_end',''),source_diff=g.get('source_diff',''),source_diff_end=g.get('source_diff_end',''),phase=rec['phase'],verify_commit=rec['verify_commit'],B_sha256=rec['B_sha256'],log=str(d/'load.log.gz'),generation_error='')
  assert g.get('attempt')==2 or g.get('source_commit')==g.get('source_commit_end')
  audit[k]=dict(start=g['source_commit'],end=g['source_commit_end'],attempt=g.get('attempt'),changed_source_paths=git('diff','--name-only',g['source_commit'],g['source_commit_end'],'--','kprog/arm64','kprog/x86','kprog/stock-path','kprog/verify','kprog/trusted_service.py','runner').splitlines())
  logs.append(d/'load.log.gz');artifacts.update(x for x in d.iterdir() if x.is_file())
 else:
  gp=O/'gen'/k/'gen.json'
  if row['status'] in ('pending','B-generation-failed') and gp.exists():
   g=json.loads(gp.read_text())
   if g.get('status')=='error':row.update(status='B-generation-failed',source_commit=g.get('source_commit',''),source_commit_end=g.get('source_commit_end',''),generation_error=g.get('error',''))
 c=counts[row['app']];c['with_P']+=1;c['baseline_accepted']+=row['baseline']=='accepted';c[row['status']]+=1;c['loaded']+=row['status'] in ('accepted','refused')
 if row['status'] in ('accepted','refused'):
  assert row['source_commit'] and row['verify_commit'] and row['B_sha256'] and row['log'],row
  c['gained']+=row['baseline']=='refused' and row['status']=='accepted';c['lost']+=row['baseline']=='accepted' and row['status']=='refused'
 rows.append(row)
for phase in sorted({v['phase'] for v in new.values()}):
 ident=json.loads((O/(phase+'-identity.json')).read_text());programs=ident['per_program'];seen={}
 with tarfile.open(O/(phase+'-result.tar.gz')) as t:
  for m in t:
   assert m.isfile() and Path(m.name).name==m.name,m.name
   if m.name.endswith('.json') and m.name[:-5] in programs:k=m.name[:-5];dest=Path(programs[k]['records_dir'])/'load.json'
   elif m.name.endswith('.log.gz') and m.name[:-7] in programs:k=m.name[:-7];dest=Path(programs[k]['records_dir'])/'load.log.gz'
   else:continue
   body=t.extractfile(m).read();assert hashlib.sha256(body).hexdigest()==hashlib.sha256(dest.read_bytes()).hexdigest();seen[m.name]=hashlib.sha256(body).hexdigest()
 assert {n[:-5] for n in seen if n.endswith('.json')}==set(programs)
 transfer.append(dict(phase=phase,programs=list(programs),input_sha256=hashlib.sha256((O/(phase+'-input.tar.gz')).read_bytes()).hexdigest(),result_sha256=hashlib.sha256((O/(phase+'-result.tar.gz')).read_bytes()).hexdigest(),result_members=seen))
 for suffix in ('-identity.json','-result-index.json','-result.tar.gz','.tsv'):artifacts.add(O/(phase+suffix))
fields=['app','with_P','baseline_accepted','loaded','accepted','refused','pending','B-generation-failed','gained','lost'];total=collections.Counter()
for c in counts.values():total.update(c)
tab=[dict(app=a,**{f:c[f] for f in fields[1:]}) for a,c in sorted(counts.items())];tab.append(dict(app='total',**{f:total[f] for f in fields[1:]}))
def table(name,data,fields):
 with (D/name).open('w') as f:
  w=csv.DictWriter(f,fieldnames=fields,delimiter='\t',lineterminator='\n',extrasaction='ignore');w.writeheader();w.writerows(data)
assert len(rows)==325 and sum(total[x] for x in ['loaded','pending','B-generation-failed'])==325
assert not total['lost']
table('counts.tsv',tab,fields);table('verdicts.tsv',rows,list(rows[0]));table('before.tsv',[dict(app=a,**c) for a,c in sorted(before.items())],['app','loaded','accepted','refused','pending','B-generation-failed'])
turns=[dict(row,direction='refused-to-accepted' if row['status']=='accepted' else 'accepted-to-refused',introducing_commit='',attribution_status='listed' if row['status']=='accepted' else 'pending') for row in rows if row['status'] in ('accepted','refused') and row['status']!=row['baseline']]
table('transitions.tsv',turns,['direction',*list(rows[0]),'introducing_commit','attribution_status'])
(D/'identities.json').write_text(json.dumps(dict(receipt_head=git('rev-parse','HEAD'),predecessor=str(PREV.relative_to(ROOT)),retained=index,new_originals=new),indent=2)+'\n');(D/'source-range-audit.json').write_text(json.dumps(audit,indent=2)+'\n');(D/'transfer-audit.json').write_text(json.dumps(transfer,indent=2)+'\n')
summary=subprocess.check_output(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',*map(str,logs)],text=True,stdin=subprocess.DEVNULL);(D/'new-verifier-summaries.tsv').write_text(summary)
with tarfile.open(D/'records.tar.gz','w:gz') as t:
 for p in sorted(artifacts):t.add(p,arcname=str(p.relative_to('/workspaces')),recursive=False)
shutil.copyfile(R/'receipt.py',D/'receipt.py')
status=subprocess.run(['ps','-p','619773,1592132,1108493,1639179,1644359','-o','pid,ppid,stat,etime,args'],text=True,stdin=subprocess.DEVNULL,capture_output=True).stdout;(D/'workers.txt').write_text(status)
for name in ['retry-requests.tsv','previous-failures.json','generate.sh','publish.py']:
 shutil.copyfile(R/name,D/name)
retry=[]
for line in (R/'retry-requests.tsv').read_text().splitlines():
 r=line.split('\t');key=r[0]+'-'+r[2];gp=R/'gen'/key/'gen.json'
 retry.append(dict(key=key,post=r[2],generation=json.loads(gp.read_text()) if gp.exists() else None))
(D/'retry-progress.json').write_text(json.dumps(retry,indent=2)+'\n')
lines=['# arm64 per-program census continuation','',f'UTC {stamp}; predecessor {PREV.name}; retained raw records /workspaces/kprog-raw/acensus2/.','',f'Collected {len(new)} additional original first-load verdicts. Each request retains its B source identity, B hash and verification-tool commit. Earlier records remain preserved.','', '| Application | Before accepted / loaded | After accepted / loaded | Baseline accepted / with P |','|---|---:|---:|---:|']
for x in tab[:-1]:
 b=before[x['app']];lines.append(f"| {x['app']} | {b['accepted']}/{b['loaded']} | {x['accepted']}/{x['loaded']} | {x['baseline_accepted']}/{x['with_P']} |")
lines+=['',f"Total {total['accepted']}/{total['loaded']} accepted; {total['refused']} refused; {total['pending']} pending; {total['B-generation-failed']} generation failures. Against baseline among loaded requests: {total['gained']} gains and {total['lost']} losses.",'', 'new-verifier-summaries.tsv records each newly collected request verdict, refusal, B instruction index and processed instruction count. source-range-audit.json records source start/end and changed paths; transfer-audit.json records input and result archives.','', 'Ten earlier generation failures have a queued fresh generation in /workspaces/kprog-raw/acensus18/gen. generate.sh waits for retained supplemental generator PID 1592132 to exit, then runs two workers. Publisher PID 1644359 preserves the earlier failure directory and publishes each completed generated B to the retained first-load scheduler. retry-progress.json records the retry state at this snapshot. Existing generation and loading workers continue.','', 'Next: poll acensus18/generate.log and publish.log, collect the retained first-load batches using acensus2/index-inputs.py --collect and acensus4-index.py, and merge only request keys absent from this receipt identities.json[retained]. Preserve earlier verdicts. The ten retry records remain in acensus18/gen; failed attempts and their sources remain in previous-generation. Publish/collect each newly generated B once.','', 'This receipt records per-program verification.']
(D/'README.md').write_text('\n'.join(lines)+'\n')
with (D/'file-sha256.tsv').open('w') as f:
 for p in sorted(D.iterdir()):
  if p.is_file() and p.name!='file-sha256.tsv':f.write(hashlib.sha256(p.read_bytes()).hexdigest()+'\t'+p.name+'\n')
print('RECEIPT',D);print(json.dumps(tab));print(summary)
