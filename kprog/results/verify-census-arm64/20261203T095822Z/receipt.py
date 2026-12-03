from pathlib import Path
import collections,csv,datetime,hashlib,json,subprocess,tarfile,shutil
ROOT=Path('/workspaces/repository');R=Path('/workspaces/kprog-raw/acensus19');O=R.parent/'acensus2';PREV=ROOT/'kprog/results/verify-census-arm64/20261203T083117Z'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT,text=True,stdin=subprocess.DEVNULL).strip()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def table(name,data,fields):
 with (D/name).open('w') as f:
  w=csv.DictWriter(f,fieldnames=fields,delimiter='\t',lineterminator='\n',extrasaction='ignore');w.writeheader();w.writerows(data)
prevrows={x['key']:x for x in csv.DictReader((PREV/'verdicts.tsv').open(),delimiter='\t')};old=json.loads((PREV/'identities.json').read_text())['retained'];new=json.loads((R/'new-originals.json').read_text());imports=json.loads((R/'atetcopy-import.json').read_text());index=dict(old);updated={};history={};artifacts=set();logs=[];audit={};transfer=[]
for k,v in new.items():
 assert k not in index;krec=v;index[k]=v;updated[k]=v
for imp in imports:
 k=imp['key'];x=imp['artifact'];src=Path(imp['source']);v=json.loads(Path(imp['verdict']).read_text());g=x['generation'];prior=index[k]
 assert prior['verdict']['status']=='refused' and v['status']=='accepted' and imp['comparison'].startswith('different:')
 assert sha(src/'trusted_arm64.bpf.o')==x['B_sha256'] and sha(src/'trusted_arm64.proof.o')==x['proof_sha256']
 if x['native_sha256']:assert prior['native_sha256']==x['native_sha256']
 rec=dict(prior,phase='atetcopy25',generation=g,cache=json.loads((src/'cache.json').read_text()),B_sha256=x['B_sha256'],proof_sha256=x['proof_sha256'],records_dir=str(Path(imp['verdict']).parent),verdict=v,verify_commit=imp['verify_commit'],imported_log=imp['log'],imported_generation_dir=str(src),landed_commit=imp['landed_commit'])
 history[k]=dict(previous=prior,comparison=imp['comparison'],landed_commit=imp['landed_commit']);index[k]=rec;updated[k]=rec
 for p in [Path(imp['verdict']),Path(imp['log']),src/'gen.json',src/'cache.json',src/'artifacts.json']:artifacts.add(p)
A=json.loads((ROOT/'kprog/results/verify-tasks/atetcopy/continuation25-artifacts.json').read_text())
for path,h in A['code_sha256'].items():assert hashlib.sha256(subprocess.check_output(['git','show','9feee66f5c:'+path],stdin=subprocess.DEVNULL)).hexdigest()==h,path
stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ');D=ROOT/'kprog/results/verify-census-arm64'/stamp;D.mkdir(parents=True);(R/'receipt-dir').write_text(str(D)+'\n')
rows=[];counts=collections.defaultdict(collections.Counter);before=collections.defaultdict(collections.Counter)
for k,p in prevrows.items():
 row=dict(p);b=before[p['app']];b[p['status']]+=1;b['loaded']+=p['status'] in ('accepted','refused')
 if k in updated:
  rec=updated[k];g=rec['generation'];d=Path(rec['records_dir']);log=rec.get('imported_log',str(d/'load.log.gz'))
  row.update(status=rec['verdict']['status'],source_commit=g.get('source_commit',''),source_commit_end=g.get('source_commit_end',''),source_diff=g.get('source_diff',''),source_diff_end=g.get('source_diff_end',''),phase=rec['phase'],verify_commit=rec['verify_commit'],B_sha256=rec['B_sha256'],log=log,generation_error='')
  audit[k]=dict(start=g['source_commit'],end=g.get('source_commit_end',''),attempt=g.get('attempt'),source_diff=g.get('source_diff',''),landed_commit=rec.get('landed_commit',''),changed_source_paths=git('diff','--name-only',g['source_commit'],g.get('source_commit_end') or g['source_commit'],'--','kprog/arm64','kprog/x86','kprog/stock-path','kprog/verify','kprog/trusted_service.py','runner').splitlines());logs.append(Path(log))
  if k in new:artifacts.update(x for x in d.iterdir() if x.is_file())
 else:
  gp=R/'gen'/k/'gen.json'
  if row['status'] in ('pending','B-generation-failed') and gp.exists():
   g=json.loads(gp.read_text())
   if g.get('status')=='error':row.update(status='B-generation-failed',source_commit=g.get('source_commit',''),source_commit_end=g.get('source_commit_end',''),generation_error=g.get('error',''))
 c=counts[row['app']];c['with_P']+=1;c['baseline_accepted']+=row['baseline']=='accepted';c[row['status']]+=1;c['loaded']+=row['status'] in ('accepted','refused')
 if row['status'] in ('accepted','refused'):
  assert row['source_commit'] and row['verify_commit'] and row['B_sha256'] and row['log'],row
  c['gained']+=row['baseline']=='refused' and row['status']=='accepted';c['lost']+=row['baseline']=='accepted' and row['status']=='refused'
 rows.append(row)
for phase in sorted({v['phase'] for v in new.values()}):
 ident=json.loads((O/(phase+'-identity.json')).read_text());programs=ident['per_program'];seen={};inputs={}
 with tarfile.open(O/(phase+'-input.tar.gz')) as t:
  for m in t:
   assert m.isfile(),m.name
   h=hashlib.sha256(t.extractfile(m).read()).hexdigest();assert h==ident['files'][m.name],m.name;inputs[m.name]=h
 for k in programs:
  prefix='kprog-raw/acensus2/gen/'+k+'/'
  assert inputs[prefix+'trusted_arm64.bpf.o']==new[k]['B_sha256'];assert inputs[prefix+'trusted_arm64.proof.o']==new[k]['proof_sha256']
 with tarfile.open(O/(phase+'-result.tar.gz')) as t:
  for m in t:
   assert m.isfile() and Path(m.name).name==m.name,m.name
   if m.name.endswith('.json') and m.name[:-5] in programs:k=m.name[:-5];dest=Path(programs[k]['records_dir'])/'load.json'
   elif m.name.endswith('.log.gz') and m.name[:-7] in programs:k=m.name[:-7];dest=Path(programs[k]['records_dir'])/'load.log.gz'
   else:continue
   body=t.extractfile(m).read();assert hashlib.sha256(body).hexdigest()==sha(dest);seen[m.name]=sha(dest)
 assert {n[:-5] for n in seen if n.endswith('.json')}==set(programs)
 transfer.append(dict(phase=phase,programs=list(programs),verified_input_members=len(inputs),input_sha256=sha(O/(phase+'-input.tar.gz')),result_sha256=sha(O/(phase+'-result.tar.gz')),result_members=seen))
 for suffix in ('-identity.json','-result-index.json','-result.tar.gz','.tsv'):artifacts.add(O/(phase+suffix))
fields=['app','with_P','baseline_accepted','loaded','accepted','refused','pending','B-generation-failed','gained','lost'];total=collections.Counter()
for c in counts.values():total.update(c)
tab=[dict(app=a,**{f:c[f] for f in fields[1:]}) for a,c in sorted(counts.items())];tab.append(dict(app='total',**{f:total[f] for f in fields[1:]}))
assert len(rows)==325 and len(index)==total['loaded'];assert sum(total[x] for x in ['loaded','pending','B-generation-failed'])==325
assert all(index[k]==v for k,v in old.items() if k not in history)
table('counts.tsv',tab,fields);table('verdicts.tsv',rows,list(rows[0]));table('before.tsv',[dict(app=a,**c) for a,c in sorted(before.items())],['app','loaded','accepted','refused','pending','B-generation-failed'])
turns=[dict(row,direction='refused-to-accepted' if row['status']=='accepted' else 'accepted-to-refused',introducing_commit=index[row['key']].get('landed_commit',''),attribution_status='listed' if row['status']=='accepted' else 'pending') for row in rows if row['status'] in ('accepted','refused') and row['status']!=row['baseline']]
table('transitions.tsv',turns,['direction',*list(rows[0]),'introducing_commit','attribution_status'])
for name,body in [('identities.json',dict(receipt_head=git('rev-parse','HEAD'),predecessor=str(PREV.relative_to(ROOT)),retained=index,new_originals=new,updated=updated)),('source-range-audit.json',audit),('transfer-audit.json',transfer),('replaced-identities.json',history)]:
 (D/name).write_text(json.dumps(body,indent=2)+'\n')
summary=subprocess.check_output(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',*map(str,logs)],text=True,stdin=subprocess.DEVNULL);(D/'new-verifier-summaries.tsv').write_text(summary)
with tarfile.open(D/'records.tar.gz','w:gz') as t:
 for p in sorted(artifacts):t.add(p,arcname=str(p.relative_to('/workspaces')),recursive=False)
for name in ['receipt.py','generate.sh','publish.py','requests.tsv','stopped-processes.json','request-refresh-stopped.json','atetcopy-import.json']:
 shutil.copyfile(R/name,D/name)
pids=[619773,1639179,1644359,1108493]+[int((R/n).read_text()) for n in ('generate.pid','publish.pid')]
(D/'workers.txt').write_text(subprocess.run(['ps','-p',','.join(map(str,pids)),'-o','pid,ppid,stat,etime,args'],text=True,stdin=subprocess.DEVNULL,capture_output=True).stdout)
progress=[]
for line in (R/'requests.tsv').read_text().splitlines():
 a=line.split('\t');k=a[0]+'-'+a[2];p=R/'gen'/k/'gen.json';progress.append(dict(key=k,generation=json.loads(p.read_text()) if p.exists() else None))
(D/'generation-progress.json').write_text(json.dumps(progress,indent=2)+'\n')
lines=['# arm64 per-program census continuation','',f'UTC {stamp}; predecessor {PREV.name}; retained raw records /workspaces/kprog-raw/acensus2/.','',f'Imported {len(new)} original first-load verdicts and the sixteen accepted copy-operation results from atetcopy25. Each copy B differs from its retained census B under bsame.py. The three tested source hashes match landed commit 9feee66f5c. Original source commits and source diffs remain recorded per program. Earlier identities of the sixteen requests remain in replaced-identities.json.','', '| Application | Before accepted / loaded | After accepted / loaded | Baseline accepted / with P |','|---|---:|---:|---:|']
for x in tab[:-1]:
 b=before[x['app']];lines.append(f"| {x['app']} | {b['accepted']}/{b['loaded']} | {x['accepted']}/{x['loaded']} | {x['baseline_accepted']}/{x['with_P']} |")
lines+=['',f"Total {total['accepted']}/{total['loaded']} accepted; {total['refused']} refused; {total['pending']} pending; {total['B-generation-failed']} generation failures. Against baseline among loaded requests: {total['gained']} gains and {total['lost']} losses.",'','new-verifier-summaries.tsv records the request verdict, checker message, B instruction index and processed instruction count. transfer-audit.json records verified input and result archives. identities.json records each B hash, source identity and verification-tool commit.','',f'Obsolete generation workers were ended by their exact PIDs; stopped-processes.json preserves their commands. After collection of the retained results, requests.tsv contains {len(progress)} requests without a verdict. Fresh generation runs with two workers on lab CPUs 8-19. The publisher preserves preceding generation records and publishes successful fresh B to the retained scheduler. The existing Spark workers continue their per-program stock-verifier loads.','', 'Next: poll /workspaces/kprog-raw/acensus19/generate.log, publish.log and published.jsonl. Run acensus2/index-inputs.py --collect and acensus4-index.py; merge only request keys absent from this receipt identities.json[retained]. Keep the sixteen imported identities. Record each new generation failure with its source commit. Complete the remaining request batch and report the per-application totals.','', 'This receipt records per-program verification.']
(D/'README.md').write_text('\n'.join(lines)+'\n')
with (D/'file-sha256.tsv').open('w') as f:
 for p in sorted(D.iterdir()):
  if p.is_file() and p.name!='file-sha256.tsv':f.write(sha(p)+'\t'+p.name+'\n')
print('RECEIPT',D);print(json.dumps(tab));print('earlier identities preserved',len(old)-len(history),'replaced',len(history));print('verified input members',sum(x['verified_input_members'] for x in transfer))
