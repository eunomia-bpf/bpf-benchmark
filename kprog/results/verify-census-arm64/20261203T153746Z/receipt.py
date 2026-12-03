from pathlib import Path
import collections,csv,datetime,gzip,hashlib,json,subprocess,tarfile,shutil
ROOT=Path('/workspaces/repository');R=Path('/workspaces/kprog-raw/acensus20');O=R.parent/'acensus2';PREV=ROOT/'kprog/results/verify-census-arm64/20261203T095822Z'
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT,text=True,stdin=subprocess.DEVNULL).strip()
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  while b:=f.read(1048576):h.update(b)
 return h.hexdigest()
def table(name,rows,fields):
 with (D/name).open('w') as f:
  w=csv.DictWriter(f,fieldnames=fields,delimiter='\t',lineterminator='\n',extrasaction='ignore');w.writeheader();w.writerows(rows)
old=json.loads((PREV/'identities.json').read_text())['retained'];new=json.loads((R/'new-originals.json').read_text());index=dict(old);assert not set(old)&set(new);index.update(new)
assert len(new)==29 and len(index)==325
comparisons=json.loads((R/'comparisons.json').read_text());assert len(comparisons)==29 and all(v['baseline']['comparison'].startswith('different:') for v in comparisons)
head=git('rev-parse','HEAD');stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ');D=ROOT/'kprog/results/verify-census-arm64'/stamp;D.mkdir(parents=True);(R/'receipt-dir').write_text(str(D)+'\n')
rows=[];counts=collections.defaultdict(collections.Counter);before=collections.defaultdict(collections.Counter);audits={};artifacts=set();special=[]
prevrows=list(csv.DictReader((PREV/'verdicts.tsv').open(),delimiter='\t'))
for p in prevrows:
 k=p['key'];row=dict(p);b=before[p['app']];b[p['status']]+=1;b['loaded']+=p['status'] in ('accepted','refused')
 if k in new:
  rec=new[k];g=rec['generation'];d=Path(rec['records_dir']);log=d/'load.log.gz';t=gzip.open(log,'rt',errors='replace').read()
  row.update(status=rec['verdict']['status'],source_commit=g.get('source_commit',''),source_commit_end=g.get('source_commit_end',''),source_diff=g.get('source_diff',''),source_diff_end=g.get('source_diff_end',''),phase=rec['phase'],verify_commit=rec['verify_commit'],B_sha256=rec['B_sha256'],log=str(log),generation_error='')
  if 'No space left on device' in t:
   special.append(dict(key=k,app=row['app'],phase=row['phase'],recorded_status=row['status'],message='service simulator verification failed before native compilation: No space left on device',log=str(log),B_sha256=row['B_sha256'],verify_commit=row['verify_commit']))
  audits[k]=dict(start=g['source_commit'],end=g['source_commit_end'],attempt=g.get('attempt'),source_diff=g.get('source_diff',''),source_diff_end=g.get('source_diff_end',''),changed_source_paths=git('diff','--name-only',g['source_commit'],g['source_commit_end'],'--','kprog/arm64','kprog/x86','kprog/stock-path','kprog/verify','kprog/trusted_service.py','runner').splitlines())
  artifacts.update(q for q in d.iterdir() if q.is_file())
 c=counts[row['app']];c['with_P']+=1;c['baseline_accepted']+=row['baseline']=='accepted';c[row['status']]+=1;c['loaded']+=row['status'] in ('accepted','refused');c['gained']+=row['baseline']=='refused' and row['status']=='accepted';c['lost']+=row['baseline']=='accepted' and row['status']=='refused'
 assert row['status'] in ('accepted','refused') and row['source_commit'] and row['verify_commit'] and row['B_sha256'] and row['log']
 rows.append(row)
transfer=[]
for phase in sorted({v['phase'] for v in new.values()}):
 ident=json.loads((O/(phase+'-identity.json')).read_text());programs=ident['per_program'];inputs={};seen={}
 with tarfile.open(O/(phase+'-input.tar.gz')) as t:
  for m in t:
   assert m.isfile(),m.name
   f=t.extractfile(m);h=hashlib.sha256()
   while body:=f.read(1048576):h.update(body)
   assert h.hexdigest()==ident['files'][m.name],m.name;inputs[m.name]=h.hexdigest()
 for k in programs:
  assert k in new;krec=new[k];prefix='kprog-raw/acensus2/gen/'+k+'/'
  assert inputs[prefix+'trusted_arm64.bpf.o']==krec['B_sha256'];assert inputs[prefix+'trusted_arm64.proof.o']==krec['proof_sha256']
  src=R.parent/'acensus19/gen'/k;assert sha(src/'trusted_arm64.bpf.o')==krec['B_sha256'];assert json.loads((src/'gen.json').read_text())==krec['generation']
 with tarfile.open(O/(phase+'-result.tar.gz')) as t:
  for m in t:
   assert m.isfile() and Path(m.name).name==m.name,m.name
   if m.name.endswith('.json') and m.name[:-5] in programs:k=m.name[:-5];dest=Path(programs[k]['records_dir'])/'load.json'
   elif m.name.endswith('.log.gz') and m.name[:-7] in programs:k=m.name[:-7];dest=Path(programs[k]['records_dir'])/'load.log.gz'
   else:continue
   f=t.extractfile(m);h=hashlib.sha256()
   while body:=f.read(1048576):h.update(body)
   assert h.hexdigest()==sha(dest);seen[m.name]=h.hexdigest()
 assert {n[:-5] for n in seen if n.endswith('.json')}==set(programs)
 transfer.append(dict(phase=phase,programs=list(programs),verified_input_members=len(inputs),input_sha256=sha(O/(phase+'-input.tar.gz')),result_sha256=sha(O/(phase+'-result.tar.gz')),result_members=seen))
 for suffix in ('-identity.json','-result-index.json','-result.tar.gz','.tsv'):artifacts.add(O/(phase+suffix))
fields=['app','with_P','baseline_accepted','loaded','accepted','refused','pending','B-generation-failed','gained','lost'];total=collections.Counter()
for c in counts.values():total.update(c)
tab=[dict(app=a,**{f:c[f] for f in fields[1:]}) for a,c in sorted(counts.items())];tab.append(dict(app='total',**{f:total[f] for f in fields[1:]}))
assert total['loaded']==325 and total['accepted']==185 and total['refused']==140 and total['lost']==0
assert all(index[k]==v for k,v in old.items())
table('counts.tsv',tab,fields);table('verdicts.tsv',rows,list(rows[0]));table('before.tsv',[dict(app=a,**c) for a,c in sorted(before.items())],['app','loaded','accepted','refused','pending','B-generation-failed'])
turns=[dict(row,direction='refused-to-accepted' if row['status']=='accepted' else 'accepted-to-refused',introducing_commit=index[row['key']].get('landed_commit',''),attribution_status='listed' if row['status']=='accepted' else 'pending') for row in rows if row['status']!=row['baseline']]
table('transitions.tsv',turns,['direction',*list(rows[0]),'introducing_commit','attribution_status'])
changes=[dict(key=row['key'],app=row['app'],before=p['status'],after=row['status'],source_commit=row['source_commit'],phase=row['phase']) for p,row in zip(prevrows,rows) if p['status']!=row['status']]
table('changes-since-095822Z.tsv',changes,['key','app','before','after','source_commit','phase'])
for name,body in [('identities.json',dict(receipt_head=head,predecessor=str(PREV.relative_to(ROOT)),retained=index,new_originals=new,updated=new)),('source-range-audit.json',audits),('transfer-audit.json',transfer),('load-errors.json',special)]:
 (D/name).write_text(json.dumps(body,indent=2)+'\n')
with tarfile.open(D/'records.tar.gz','w:gz') as t:
 for p in sorted(artifacts):t.add(p,arcname=str(p.relative_to('/workspaces')),recursive=False)
for name in ['receipt.py','new-verifier-summaries.tsv','comparisons.json','generation-sources.json']:shutil.copyfile(R/name,D/name)
for name in ['generate.sh','generate.log','generate.rc','publish.log','published.jsonl','requests.tsv']:shutil.copyfile(R.parent/'acensus19'/name,D/name)
lines=['# arm64 per-program census','',f'UTC {stamp}; receipt head {head}; predecessor {PREV.name}.','', 'All 325 arm64 requests with P have a retained loader result. This receipt adds the 29 original results in batches133-161 collected by the existing workers. The session performed zero loads and zero generation runs. The 296 predecessor identities are preserved exactly.','', '| Application | Before accepted / loaded | After accepted / with P | Baseline accepted / with P |','|---|---:|---:|---:|']
for x in tab[:-1]:
 b=before[x['app']];lines.append(f"| {x['app']} | {b['accepted']}/{b['loaded']} | {x['accepted']}/{x['with_P']} | {x['baseline_accepted']}/{x['with_P']} |")
lines+=['','Recorded totals: 185 accepted and 140 refused out of 325 loaded requests; zero pending and zero generation failures. The 12-02 baseline has 148 accepted: 37 refused-to-accepted transitions and zero accepted-to-refused transitions. The five new accepted requests since 20261203T095822Z are post-1Pr8DN, post-l8uS7n, post-lsLPcf, post-nTe0IC and post-p4nO4I. transitions.tsv lists all baseline transitions; changes-since-095822Z.tsv lists all 29 newly resolved requests.','', 'Two recorded refusals, post-jJuo6l and post-nDQfqY, report "No space left on device" from the load operation. Their logs record 11101048 and 9890462 processed instructions, respectively. load-errors.json retains the exact message, source/tool identity and B hash. The 140 refused records comprise these two load errors and 138 other refusal records. These two messages do not establish a static type or range rejection.','', 'All 29 B differ from the retained 12-02 gen-head B under bsame.py. Two also match an earlier generated object in acensus19/previous-generation, whose request had no retained census verdict. comparisons.json records every comparison. No B was loaded in this session.','', f'Each row in verdicts.tsv retains the original source_commit, source_commit_end, source diffs, B hash, verification-tool commit and log. Source HEAD differs between generation start and end for {sum(a["start"]!=a["end"] for a in audits.values())} of the 29 requests. source-range-audit.json records these intervals and changed paths; this receipt preserves those recorded intervals. receipt_head identifies the report snapshot; the individual B source identities remain those of their original generations.','', f'transfer-audit.json verifies {sum(x["verified_input_members"] for x in transfer)} input archive members and the result members in {len(transfer)} original batches. records.tar.gz preserves the original per-program metadata, verdicts, logs and result archives. new-verifier-summaries.tsv is the initial vlog.py view.','', 'Next: resolve the two ENOSPC load outcomes through the verification-tool task, starting from kprog/verify/verify_b.cpp and the batch151/batch156 input identities and logs. Preserve these recorded attempts; a follow-up tool change must record its own tool commit and validation. source-range-audit.json supplies the provenance intervals for any subsequent source audit. The census collection and receipt step is complete. A complete static-checker classification has the two ENOSPC outcomes outstanding.','', 'No accepted-to-refused program needs bisecting in this snapshot.']
(D/'README.md').write_text('\n'.join(lines)+'\n')
with (D/'file-sha256.tsv').open('w') as f:
 for p in sorted(D.iterdir()):
  if p.is_file() and p.name!='file-sha256.tsv':f.write(sha(p)+'\t'+p.name+'\n')
print('RECEIPT',D,flush=True);print(json.dumps(tab),flush=True);print('preserved',len(old),'input members',sum(x['verified_input_members'] for x in transfer),'load errors',len(special),flush=True)
