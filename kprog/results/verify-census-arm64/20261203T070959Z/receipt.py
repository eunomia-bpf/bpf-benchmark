from pathlib import Path
import collections,csv,datetime,hashlib,json,subprocess,tarfile,shutil
W=Path('/workspaces');ROOT=W/'repository';R=W/'kprog-raw/acensus14';F=R.parent/'acensus13';OLD=R.parent/'acensus2'
stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ');D=ROOT/'kprog/results/verify-census-arm64'/stamp;D.mkdir(parents=True)
(R/'receipt-dir').write_text(str(D)+'\n')
requests=[l.split('\t') for l in (OLD/'requests.tsv').read_text().splitlines() if l.split('\t')[3]]
base={r['run']+'-'+r['post']:r['status'] for r in csv.DictReader((ROOT/'kprog/results/verify-baseline-arm64-20261202/head/verdicts.tsv').open(),delimiter='\t')}
start=json.loads((R/'start-load-index.json').read_text());index=dict(start)
for k,v in json.loads((R/'new-originals.json').read_text()).items():index.setdefault(k,v)
fresh=json.loads((F/'fresh-identity.json').read_text())
for k,rec in fresh['per_program'].items():
 vp=F/'verdicts'/(k+'.json')
 if vp.exists():index[k]=dict(rec,verdict=json.loads(vp.read_text()))
prev={x['key']:x for x in csv.DictReader((ROOT/'kprog/results/verify-census-arm64/20261203T064019Z/verdicts.tsv').open(),delimiter='\t')}
counts=collections.defaultdict(collections.Counter);before=collections.defaultdict(collections.Counter);rows=[];turns=[];losses=[];artifacts=set();logs=[]
for r in requests:
 k=r[0]+'-'+r[2];app=r[1];c=counts[app];c['with_P']+=1;c['baseline_accepted']+=base[k]=='accepted'
 b=before[app];b['with_P']+=1;bs=start.get(k,{}).get('verdict',{}).get('status','pending');b[bs]+=1;b['loaded']+=bs in ('accepted','refused')
 rec=index.get(k,{});v=rec.get('verdict',{});st=v.get('status','pending');d=Path(rec.get('records_dir',str(OLD/'gen'/k)));gp=d/'gen.json'
 g=rec.get('generation') or (json.loads(gp.read_text()) if gp.exists() else {})
 if st=='pending' and g.get('status')=='error':st='B-generation-failed'
 c[st]+=1;c['loaded']+=st in ('accepted','refused');phase=rec.get('phase','')
 if phase.startswith(('acensus13-','acensus14-')):log=F/'verdicts'/(k+'.log.gz')
 elif k in prev and prev[k]['phase']==phase and prev[k]['log']:log=Path(prev[k]['log'])
 else:log=d/'load.log.gz'
 if log.is_file():logs.append(log);artifacts.add(log)
 row=dict(key=k,post=r[2],app=app,entry=r[3],baseline=base[k],status=st,source_commit=g.get('source_commit',''),source_commit_end=g.get('source_commit_end',''),source_diff=g.get('source_diff',''),source_diff_end=g.get('source_diff_end',''),phase=phase,verify_commit=rec.get('verify_commit',''),B_sha256=rec.get('B_sha256',''),log=str(log) if log.exists() else '',generation_error=g.get('error','') if st=='B-generation-failed' else '')
 rows.append(row)
 if st in ('accepted','refused') and st!=base[k]:
  direction='refused-to-accepted' if st=='accepted' else 'accepted-to-refused';c['gained' if st=='accepted' else 'lost']+=1;turns.append(dict(row,direction=direction))
  if st=='refused':losses.append(row)
 for name in ('gen.json','generation.log','cache.json','load.json','load.log.gz','artifacts.json','reuse.json'):
  p=d/name
  if p.is_file():artifacts.add(p)
artifacts.update(p for p in (F/'verdicts').iterdir() if p.is_file())
with tarfile.open(D/'records.tar.gz','w:gz') as t:
 for p in sorted(artifacts):t.add(p,arcname=str(p.relative_to(W)),recursive=False)
transfer=[]
expected={'acensus14-01-a-input.tar.gz':'08f0791cc68c780cd15abc63d92b0197f8ca2243766f11843071a1d95b5053b5','acensus14-01-a-result.tar.gz':'357038dfae3288f2c76ab0d9d0cd7f9d92749de448dbf056ad3b5640bc994764','acensus14-01-b-input.tar.gz':'026765634cd32ab3c2a7fd51a3750221c9bb66358b3f1b50a528e688655a7cab','acensus14-01-b-result.tar.gz':'40b98d330290a950b812bad4a7232ddf7d0edfca4388e3d47a340a20f7d4c023'}
for name,sha in expected.items():
 p=F/name;actual=hashlib.sha256(p.read_bytes()).hexdigest();assert actual==sha,(name,actual,sha);shutil.copyfile(p,D/name);transfer.append(dict(file=name,spark_sha256=sha,workspace_sha256=actual))
# Verify all immutable input members against the recorded identity.
member_count=0
for suffix in ('a','b'):
 with tarfile.open(F/('acensus14-01-'+suffix+'-input.tar.gz')) as t:
  for m in t.getmembers():
   data=t.extractfile(m).read();key='/workspaces/'+m.name;assert hashlib.sha256(data).hexdigest()==fresh['files'][key],key;member_count+=1
(D/'transfer-checks.json').write_text(json.dumps(dict(archives=transfer,input_members_checked=member_count),indent=2)+'\n')
(D/'identities.json').write_text(json.dumps(dict(receipt_head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),fresh=fresh,retained=index,start=start),indent=2)+'\n')
def table(p,data,fields):
 with p.open('w') as f:
  w=csv.DictWriter(f,fieldnames=fields,delimiter='\t',lineterminator='\n',extrasaction='ignore');w.writeheader();w.writerows(data)
fields=['app','with_P','baseline_accepted','loaded','accepted','refused','pending','B-generation-failed','gained','lost'];tab=[dict(app=a,**{f:c[f] for f in fields[1:]}) for a,c in sorted(counts.items())];total=collections.Counter()
for c in counts.values():total.update(c)
tab.append(dict(app='total',**{f:total[f] for f in fields[1:]}));table(D/'counts.tsv',tab,fields)
table(D/'verdicts.tsv',rows,list(rows[0]));table(D/'transitions.tsv',turns,['direction',*list(rows[0])]);table(D/'before.tsv',[dict(app=a,**c) for a,c in sorted(before.items())],['app','with_P','loaded','accepted','refused','pending'])
summary=subprocess.check_output(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',*map(str,logs)],text=True,stdin=subprocess.DEVNULL);(D/'verifier-summaries.tsv').write_text(summary)
lines=['# arm64 per-program census continuation','',f'Run `{R}`; generation and fresh load artifacts retained under `{F}`. Receipt UTC {stamp}.',f"Five completed translations were loaded once across spark-9773 and spark-d5fe: one accepted and four refused. Verification source commit `{fresh['verify_commit']}`. Nine additional original batch results were collected: two accepted and seven refused.",'','| Application | Before accepted / loaded | After accepted / loaded | Baseline accepted / with P |','|---|---:|---:|---:|']
for x in tab[:-1]:
 b=before[x['app']];lines.append(f"| {x['app']} | {b['accepted']}/{b['loaded']} | {x['accepted']}/{x['loaded']} | {x['baseline_accepted']}/{x['with_P']} |")
lines+=['',f"Total {total['accepted']}/{total['loaded']} accepted, {total['refused']} refused, {total['pending']} pending, {total['B-generation-failed']} generation failures. Against the 12-02 baseline: {total['gained']} gains and {total['lost']} losses.",'','Each verdict retains its generation source commit, source end commit, B hash and phase. The table merges the predecessor snapshot, the nine newly available original batch results and the five fresh translations. The current-master census remains in progress. Earlier source identities and verdicts remain in the preceding receipts and raw archives.','', 'Both guests returned status 0, supplied all five verdicts, and powered off normally. Spark and Workspace SHA256 match for both input and result archives; all '+str(member_count)+' input members match the recorded identities. post-5FEYzJ spans two receipt commits during generation; source-range-audit.json records the empty diff across generator, stock-path, verification and runner paths.','', 'Fresh results:','- post-lqCV6u: accepted, processed 4136516, stack 400.','- post-5FEYzJ: refused B14983, scalar lookup key R2=20 after loading 0 and adding 20; processed 4863, stack 384.','- post-72bGZy: refused B10159, lookup key offset 224 of a 224-byte auxiliary map value; processed 4919, stack 400.','- post-99gl2T: refused B9776, invalid func unknown#-1; processed 12174, stack 392.','- post-bbLKpz: refused B22348, lookup key offset 272 of a 272-byte auxiliary map value; processed 8299, stack 384.','', 'Baseline accepted-to-refused requests; each remains a separate follow-up problem. The source below identifies the observed B, and introducing-commit attribution remains pending:']
for x in losses:lines.append(f"- `{x['post']}` ({x['app']}), source `{x['source_commit']}`, phase `{x['phase']}`.")
lines+=['', 'Next: continue original workers with index-inputs.py --collect and acensus4-index.py, starting the merged index from this receipt identities.json[retained]. After afuncm2 lands, refresh the affected remaining Tracee losses (post-1VzzDW, post-LxrrUp, post-72bGZy, post-bbLKpz) only if generated B changes. post-5FEYzJ has a scalar lookup key; post-99gl2T and post-HXZjsk have unknown-function refusals (afuncm1 owns post-HXZjsk). Attribute introducing commits only for losses still refused after affected-source refresh; keep byte-identical B verdicts.','', 'No production paths changed. No timing runs. The acensus13 generation process finished with rc=0; original acensus2 workers and scheduler were preserved.']
(D/'README.md').write_text('\n'.join(lines)+'\n')
for name in ['source-range-audit.json','new-originals.json',*map(lambda p:p.name,R.glob('*-excerpt.txt'))]:shutil.copyfile(R/name,D/name)
shutil.copyfile(OLD/'requests.tsv',D/'requests.tsv');shutil.copyfile(R/'receipt.py',D/'receipt.py')
with (D/'file-sha256.tsv').open('w') as f:
 for p in sorted(D.iterdir()):
  if p.is_file() and p.name!='file-sha256.tsv':f.write(hashlib.sha256(p.read_bytes()).hexdigest()+'\t'+p.name+'\n')
print('RECEIPT',D);print(json.dumps(tab));print('LOSSES',[(x['post'],x['app']) for x in losses]);print('INPUT_MEMBERS',member_count)
