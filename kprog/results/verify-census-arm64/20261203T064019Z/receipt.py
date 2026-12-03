from pathlib import Path
import collections,csv,datetime,hashlib,json,subprocess,tarfile,shutil
W=Path('/workspaces');ROOT=W/'repository';R=W/'kprog-raw/acensus13';F=R;OLD=W/'kprog-raw/acensus2'
stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ');D=ROOT/'kprog/results/verify-census-arm64'/stamp;D.mkdir(parents=True)
(R/'receipt-dir').write_text(str(D)+'\n')
requests=[l.split('\t') for l in (OLD/'requests.tsv').read_text().splitlines() if l.split('\t')[3]]
base={r['run']+'-'+r['post']:r['status'] for r in csv.DictReader((ROOT/'kprog/results/verify-baseline-arm64-20261202/head/verdicts.tsv').open(),delimiter='\t')}
start=json.loads((R/'start-load-index.json').read_text());index=dict(start)
original=json.loads((OLD/'acensus4-census-load-index.json').read_text())
for k,v in original.items():index.setdefault(k,v)
fresh=json.loads((F/'fresh-identity.json').read_text()) if (F/'fresh-identity.json').exists() else dict(per_program={},verify_commit='')
for k,rec in fresh['per_program'].items():
 vp=F/'verdicts'/(k+'.json')
 if not vp.exists():continue
 v=json.loads(vp.read_text());index[k]=dict(rec,verdict=v)
counts=collections.defaultdict(collections.Counter);before=collections.defaultdict(collections.Counter);rows=[];turns=[];losses=[];artifacts=set();logs=[]
for r in requests:
 k=r[0]+'-'+r[2];app=r[1];c=counts[app];c['with_P']+=1;c['baseline_accepted']+=base[k]=='accepted'
 b=before[app];b['with_P']+=1;bv=start.get(k,{}).get('verdict',{}).get('status','pending');b[bv]+=1;b['loaded']+=bv in ('accepted','refused')
 rec=index.get(k,{});v=rec.get('verdict',{});st=v.get('status','pending');d=Path(rec.get('records_dir',str(OLD/'gen'/k)));gp=d/'gen.json'
 g=rec.get('generation') or (json.loads(gp.read_text()) if gp.exists() else {})
 if st=='pending' and g.get('status')=='error':st='B-generation-failed'
 c[st]+=1;c['loaded']+=st in ('accepted','refused');phase=rec.get('phase','')
 if phase.startswith(('acensus13-',)):log=F/'verdicts'/(k+'.log.gz')
 elif phase.startswith(('acensus10-','acensus11-','acensus12-')):log=W/'kprog-raw/acensus10/verdicts'/(k+'.log.gz')
 elif phase=='acensus9-refresh':log=W/'kprog-raw/acensus9/verdicts'/(k+'.log.gz')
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
 for p in sorted(artifacts):
  if p.is_file():t.add(p,arcname=str(p.relative_to(W)),recursive=False)
for p in sorted(F.glob('acensus13-*-*.tar.gz')):shutil.copyfile(p,D/p.name)
(D/'identities.json').write_text(json.dumps(dict(receipt_head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),fresh=fresh,retained=index,start=start),indent=2)+'\n')
def table(p,data,fields):
 with p.open('w') as f:
  w=csv.DictWriter(f,fieldnames=fields,delimiter='\t',lineterminator='\n',extrasaction='ignore');w.writeheader();w.writerows(data)
fields=['app','with_P','baseline_accepted','loaded','accepted','refused','pending','B-generation-failed','gained','lost'];tab=[]
for app,c in sorted(counts.items()):tab.append(dict(app=app,**{f:c[f] for f in fields[1:]}))
total=collections.Counter()
for c in counts.values():total.update(c)
tab.append(dict(app='total',**{f:total[f] for f in fields[1:]}));table(D/'counts.tsv',tab,fields)
table(D/'verdicts.tsv',rows,list(rows[0]));table(D/'transitions.tsv',turns,['direction',*list(rows[0])])
table(D/'before.tsv',[dict(app=a,**c) for a,c in sorted(before.items())],['app','with_P','loaded','accepted','refused','pending'])
summary=subprocess.check_output(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',*map(str,logs)],text=True,stdin=subprocess.DEVNULL)
(D/'verifier-summaries.tsv').write_text(summary)
newcounts=collections.Counter(json.loads(p.read_text()).get('status') for p in (F/'verdicts').glob('arm64*.json'))
lines=['# arm64 per-program census continuation','',f'Run `{R}`. Receipt UTC {stamp}.',f"Fresh Tracee regression translations: {dict(newcounts)}. Each generated B was loaded once on spark-9773 or spark-d5fe with verification-tool commit `{fresh['verify_commit']}`. The source start/end commit and B SHA256 are recorded per request in identities.json.",'','| Application | Before accepted / loaded | After accepted / loaded | Baseline accepted / with P |','|---|---:|---:|---:|']
for x in tab[:-1]:
 b=before[x['app']];lines.append(f"| {x['app']} | {b['accepted']}/{b['loaded']} | {x['accepted']}/{x['loaded']} | {x['baseline_accepted']}/{x['with_P']} |")
lines+=['',f"Total {total['accepted']}/{total['loaded']} accepted, {total['refused']} refused, {total['pending']} pending, {total['B-generation-failed']} generation failures. Against the 12-02 baseline: {total['gained']} gains and {total['lost']} losses.",'','The table merges the preceding receipt, newly collected original worker results, and fresh Tracee regression results. Earlier translations and verdicts remain preserved in their run archives. Every row names the actual source commit; the full current-master census remains in progress. records.tar.gz preserves retained records and checker logs; the fresh input/result archives preserve the new B, proof, requests and guest evidence.','', 'Remaining baseline accepted-to-refused requests, each a separate follow-up problem:']
for x in losses:lines.append(f"- `{x['post']}` ({x['app']}), source `{x['source_commit']}`, phase `{x['phase']}`; current-master load and introducing-commit attribution pending.")
lines+=['', 'Next: collect retained workers with index-inputs.py --collect and acensus4-index.py. Start the merged index from this receipt identities.json[retained]. Generate fresh B for old refusals/generation failures affected by later generator changes; load each new B once. For baseline losses still refused at current master, bisect only those losses to identify the introducing commit.','', 'No production paths changed. The retained acensus2 workers continue.']
lines+=['', 'The unchanged-source unknown-function refusal post-HXZjsk keeps its retained verdict and is assigned to afuncm1. Refresh requests.tsv contains the six Tracee losses affected by intervening generator changes. The initially started seven-row generation queue may also finish an unused post-HXZjsk product; that product is excluded from packaging and loads. source-change-audit.json records the source comparison. The newly loaded baseline losses remain separate follow-up problems; generator-commit attribution follows only for those still refused.']
for name in ['source-change-audit.json','generation-requests-start.tsv','requests.tsv']:
 shutil.copyfile(R/name,D/('refresh-'+name))
(D/'README.md').write_text('\n'.join(lines)+'\n');shutil.copyfile(OLD/'requests.tsv',D/'requests.tsv')
with (D/'file-sha256.tsv').open('w') as f:
 for p in sorted(D.iterdir()):
  if p.is_file() and p.name!='file-sha256.tsv':f.write(hashlib.sha256(p.read_bytes()).hexdigest()+'\t'+p.name+'\n')
print('RECEIPT',D);print(json.dumps(tab));print('LOSSES',[(x['post'],x['app']) for x in losses])
