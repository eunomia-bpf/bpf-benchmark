from pathlib import Path
import collections,csv,datetime,hashlib,json,shutil,subprocess,tarfile
R=Path('/workspaces/kprog-raw/acensus16');OLD=R.parent/'acensus2';ROOT=Path('/workspaces/repository');W=ROOT.parent
PREV=ROOT/'kprog/results/verify-census-arm64/20261203T074606Z'
prev={x['key']:x for x in csv.DictReader((PREV/'verdicts.tsv').open(),delimiter='\t')}
start=json.loads((R/'start-load-index.json').read_text());index=dict(start)
original=json.loads((OLD/'acensus4-census-load-index.json').read_text());new={k:v for k,v in original.items() if k not in start};(R/'new-originals.json').write_text(json.dumps(new,indent=2)+'\n')
for k,v in new.items():index.setdefault(k,v)
fresh=json.loads((R/'fresh-identity.json').read_text()) if (R/'fresh-identity.json').exists() else {'per_program':{}}
for k,rec in fresh['per_program'].items():
 vp=R/'verdicts'/(k+'.json')
 if vp.exists():index[k]=dict(rec,verdict=json.loads(vp.read_text()))
requests=[l.split('\t') for l in (OLD/'requests.tsv').read_text().splitlines() if l.split('\t')[3]]
base={x['run']+'-'+x['post']:x['status'] for x in csv.DictReader((ROOT/'kprog/results/verify-baseline-arm64-20261202/head/verdicts.tsv').open(),delimiter='\t')}
counts=collections.defaultdict(collections.Counter);before=collections.defaultdict(collections.Counter);rows=[];turns=[];logs=[];artifacts=set();sourceaudit={}
sourcepaths=['kprog/arm64','kprog/x86','kprog/stock-path','kprog/verify','kprog/trusted_service.py','runner']
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT,text=True).strip()
for r in requests:
 k=r[0]+'-'+r[2];app=r[1];c=counts[app];c['with_P']+=1;c['baseline_accepted']+=base[k]=='accepted'
 bs=start.get(k,{}).get('verdict',{}).get('status','pending');b=before[app];b[bs]+=1;b['loaded']+=bs in ('accepted','refused')
 rec=index.get(k,{});v=rec.get('verdict',{});st=v.get('status','pending');d=Path(rec.get('records_dir',str(OLD/'gen'/k)));gp=d/'gen.json';g=rec.get('generation') or (json.loads(gp.read_text()) if gp.exists() else {})
 if st=='pending' and g.get('status')=='error':st='B-generation-failed'
 c[st]+=1;c['loaded']+=st in ('accepted','refused');phase=rec.get('phase','')
 if phase.startswith('acensus16-'):log=R/'verdicts'/(k+'.log.gz')
 elif k in prev and prev[k]['phase']==phase and prev[k]['log']:log=Path(prev[k]['log'])
 else:log=d/'load.log.gz'
 if log.is_file():logs.append(log);artifacts.add(log)
 row=dict(key=k,post=r[2],app=app,entry=r[3],baseline=base[k],status=st,source_commit=g.get('source_commit',''),source_commit_end=g.get('source_commit_end',''),source_diff=g.get('source_diff',''),source_diff_end=g.get('source_diff_end',''),phase=phase,verify_commit=rec.get('verify_commit','') or prev.get(k,{}).get('verify_commit',''),B_sha256=rec.get('B_sha256',''),log=str(log) if log.is_file() else '',generation_error=g.get('error','') if st=='B-generation-failed' else '')
 rows.append(row)
 if st in ('accepted','refused') and st!=base[k]:
  direction='refused-to-accepted' if st=='accepted' else 'accepted-to-refused';c['gained' if st=='accepted' else 'lost']+=1;turns.append(dict(row,direction=direction,introducing_commit='',attribution_status='pending' if st=='refused' else 'listed'))
 if k in new or phase.startswith('acensus16-'):
  a,z=g.get('source_commit'),g.get('source_commit_end')
  if a and z:sourceaudit[k]=dict(start=a,end=z,changed_source_paths=git('diff','--name-only',a,z,'--',*sourcepaths).splitlines(),source_diff=g.get('source_diff',''),source_diff_end=g.get('source_diff_end',''))
 for name in ('gen.json','generation.log','cache.json','load.json','load.log.gz','artifacts.json','reuse.json'):
  p=d/name
  if p.is_file():artifacts.add(p)
stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ');D=ROOT/'kprog/results/verify-census-arm64'/stamp;D.mkdir(parents=True);(R/'receipt-dir').write_text(str(D)+'\n')
def table(name,data,fields):
 with (D/name).open('w') as f:
  out=csv.DictWriter(f,fieldnames=fields,delimiter='\t',lineterminator='\n',extrasaction='ignore');out.writeheader();out.writerows(data)
fields=['app','with_P','baseline_accepted','loaded','accepted','refused','pending','B-generation-failed','gained','lost'];total=collections.Counter()
for c in counts.values():total.update(c)
tab=[dict(app=a,**{f:c[f] for f in fields[1:]}) for a,c in sorted(counts.items())];tab.append(dict(app='total',**{f:total[f] for f in fields[1:]}));table('counts.tsv',tab,fields);table('verdicts.tsv',rows,list(rows[0]));table('transitions.tsv',turns,['direction',*list(rows[0]),'introducing_commit','attribution_status'])
table('before.tsv',[dict(app=a,**c) for a,c in sorted(before.items())],['app','loaded','accepted','refused','pending'])
(D/'identities.json').write_text(json.dumps(dict(receipt_head=git('rev-parse','HEAD'),retained=index,fresh=fresh,start=start),indent=2)+'\n');(D/'source-range-audit.json').write_text(json.dumps(sourceaudit,indent=2)+'\n')
summary=subprocess.check_output(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',*map(str,logs)],text=True,stdin=subprocess.DEVNULL);(D/'verifier-summaries.tsv').write_text(summary)
for folder in (R/'verdicts',):
 if folder.exists():artifacts.update(p for p in folder.iterdir() if p.is_file())
with tarfile.open(D/'records.tar.gz','w:gz') as t:
 for p in sorted(artifacts):t.add(p,arcname=str(p.relative_to(W)),recursive=False)
shutil.copyfile(OLD/'requests.tsv',D/'requests.tsv')
shutil.copyfile(R/'requests.tsv',D/'refresh-requests.tsv')
for name in ('new-originals.json','unchanged-B.json','generate.log','generate.sh','generate.pid','generate.rc','receipt.py','fresh-identity.json','afuncm-import.json','extra-requests.tsv','generate-extra.sh','generate-extra.log','generate-extra.pid','transfer-audit.json'):
 p=R/name
 if p.is_file():shutil.copyfile(p,D/name)
for p in sorted(R.glob('acensus16-*-*.tar.gz')):shutil.copyfile(p,D/p.name)
losses=[x for x in turns if x['direction']=='accepted-to-refused']
lines=['# arm64 per-program census continuation','',f'UTC {stamp}; predecessor `20261203T074606Z`; retained raw records `/workspaces/kprog-raw/acensus2/`; refresh records `{R}`.','',f'Collected {len(new)} additional original first-load results. Refreshed verdicts use newly generated B; byte-identical B retains its recorded verdict. Source commits and B hashes are recorded per request.','', '| Application | Before accepted / loaded | After accepted / loaded | Baseline accepted / with P |','|---|---:|---:|---:|']
for x in tab[:-1]:
 b=before[x['app']];lines.append(f"| {x['app']} | {b['accepted']}/{b['loaded']} | {x['accepted']}/{x['loaded']} | {x['baseline_accepted']}/{x['with_P']} |")
lines+=['',f"Total {total['accepted']}/{total['loaded']} accepted; {total['refused']} refused; {total['pending']} pending; {total['B-generation-failed']} generation failures. Against baseline: {total['gained']} gains and {total['lost']} losses.",'','`verifier-summaries.tsv` contains one-line checker verdicts, refusal instructions and processed-instruction counts. `identities.json` retains each source identity, immutable B hash, verification-tool commit and phase. `source-range-audit.json` records source changes during newly collected generations. Earlier results remain in prior receipts.','', 'Baseline losses remain separate follow-up problems; introducing-commit attribution is pending:']
for x in losses:lines.append(f"- `{x['post']}` ({x['app']}), B source `{x['source_commit']}`, phase `{x['phase']}`.")
lines+=['','Next: collect completed fresh translations with package.py; compare each B hash before loading. Regenerate source-changing cases once at stable source. Attribute only baseline losses still refused after affected-source refresh. Continue original workers and merge index-inputs.py --collect plus acensus4-index.py with this receipt identities.json[retained].','', 'This session changes receipt records only. Performance baselines remain frozen.']
(D/'README.md').write_text('\n'.join(lines)+'\n')
with (D/'file-sha256.tsv').open('w') as f:
 for p in sorted(D.iterdir()):
  if p.is_file() and p.name!='file-sha256.tsv':f.write(hashlib.sha256(p.read_bytes()).hexdigest()+'\t'+p.name+'\n')
print('RECEIPT',D);print(json.dumps(tab));print('LOSSES',[(x['post'],x['source_commit']) for x in losses])
