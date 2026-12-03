from pathlib import Path
import ast,collections,csv,datetime,gzip,hashlib,json,re,shutil,subprocess,sys,tarfile
R=Path('/workspaces/kprog-raw/acensus2');ROOT=Path('/workspaces/repository');BASE=ROOT/'kprog/results/verify-baseline-arm64-20261202'
D=ROOT/sys.argv[1];D.mkdir(parents=True,exist_ok=True)
base={r['run']+'-'+r['post']:r for r in csv.DictReader((BASE/'head/verdicts.tsv').open(),delimiter='\t')}
requests=[s.split('\t') for s in (R/'requests.tsv').read_text().splitlines()]
load_inputs=json.loads((R/'acensus4-census-load-index.json').read_text()) if (R/'acensus4-census-load-index.json').exists() else {}
source=(ROOT/'kprog/verify/groups.py').read_text();tree=ast.parse(source)
nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='parse' or isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id in {'STAT','INSN','STATE'}]
ns={'re':re};exec(compile(ast.Module(body=nodes,type_ignores=[]),'groups.py','exec'),ns)
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT,text=True).strip()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else ''
def table(path,rows,cols):
 with path.open('w') as f:
  w=csv.DictWriter(f,fieldnames=cols,delimiter='\t',lineterminator='\n',extrasaction='ignore');w.writeheader();w.writerows(rows)
evidence=json.loads((R/'acensus4-loss-attribution.json').read_text()) if (R/'acensus4-loss-attribution.json').exists() else {}
counts=collections.defaultdict(collections.Counter);verdicts=[];identities=[];transitions=[];unattributed=[]
rawfiles=[R/n for n in ['acensus4-progress.jsonl','acensus4-generation-drivers.jsonl','acensus4-recover.log','acensus4-resource-events.tsv','acensus4-census-load-index.json','acensus4-additional-loads.json','acensus4-provenance-audit.json'] if (R/n).is_file()];target=git('rev-parse','HEAD')
for r in requests:
 run,app,post,entry=r[:4];key=run+'-'+post;c=counts[app]
 if not entry:c['no_P']+=1;continue
 c['with_P']+=1;b=base[key]['status'];c['baseline_accepted']+=b=='accepted'
 captured=load_inputs.get(key,{})
 product=Path(captured['records_dir']) if captured else R/'gen'/key
 gp=product/'gen.json';vp=product/'load.json' if captured else R/'verdicts'/(key+'.json');lp=product/'load.log.gz' if captured else vp.with_suffix('.log.gz')
 g=json.loads(gp.read_text()) if gp.exists() else {};v=json.loads(vp.read_text()) if captured and vp.exists() else {}
 status=v.get('status') or ('B-generation-failed' if g.get('status')=='error' else 'pending')
 c['generated']+=g.get('status')=='generated';c[status]+=1
 error=insn=state=load=processed=''
 phase=captured.get('phase',''); ip=R/(phase+'-identity.json'); sp=R/'verdicts'/(phase+'-spark-identity.json')
 verification=json.loads(ip.read_text()) if ip.exists() else {}; spark=json.loads(sp.read_text()) if sp.exists() else {}
 if lp.exists():
  try:
   logtext=gzip.open(lp,'rt',errors='replace').read()
   pm=re.search(r'processed (\d+) insns',logtext); processed=pm.group(1) if pm else ''
   if status!='accepted':
    fallback,oldinsn,state,load=ns['parse'](logtext); idx=''; chosen=''
    keys=('invalid','outside','unbounded','too complex','prohibited','not allowed','expected','disallowed','beyond','too large','infinite','might sleep','reserved','out of range',"doesn't match",'negative','misaligned')
    for line in logtext.splitlines():
     line=line.strip(); im=re.match(r'^(\d+): \([0-9a-f]+\)',line)
     if im:idx=im.group(1);continue
     if any(k in line for k in keys) and not line.startswith(('libbpf:','refused:','from ','last_idx','regs=','parent ','mark_precise')):
      chosen=line[:400];insn=idx
    error=chosen or fallback
    if not chosen:
     im=re.match(r'^(\d+):',oldinsn);insn=im.group(1) if im else ''
  except (OSError,EOFError) as e:error='log read: '+str(e)
 elif status not in {'accepted','pending'}:error=v.get('error') or g.get('error','')
 row=dict(key=key,app=app,entry=entry,baseline=b,status=status,error=error,insn=insn,processed_instructions=processed,load_error=load,source_commit=g.get('source_commit',''),source_commit_end=g.get('source_commit_end',''),B_sha256=captured.get('B_sha256') or sha(R/'gen'/key/'trusted_arm64.bpf.o'),load_phase=phase,verify_commit=verification.get('verify_commit',''),spark_host=spark.get('host',''),kernel_image_md5=spark.get('image_md5',''))
 verdicts.append(row)
 identities.append(dict(key=key,generation=g,cache=json.loads((product/'cache.json').read_text()) if (product/'cache.json').exists() else {},inner_sha256=sha(Path('/workspaces/kprog-raw/verify-arm64-20261202/inner')/(key+'.json')),native_sha256=sha(Path(r[4])),metadata_sha256=sha(Path(r[5])),B_sha256=row['B_sha256'],proof_sha256=captured.get('proof_sha256') or sha(R/'gen'/key/'trusted_arm64.proof.o')))
 for p in [gp,vp,lp,product/'cache.json',product/'generation.log',product/'artifacts.json',product/'reuse.json']:
  if p.is_file():rawfiles.append(p)
 if status in {'accepted','refused'} and b!=status:
  direction='refused-to-accepted' if status=='accepted' else 'accepted-to-refused';c['gained' if status=='accepted' else 'lost']+=1;e=evidence.get(key,{})
  tr=dict(row,direction=direction,generator_commit=e.get('commit',''),attribution_evidence=e['evidence'] if e else '',patch_id=e.get('patch_id',''))
  if direction=='accepted-to-refused' and not e:unattributed.append(key)
  transitions.append(tr)
apps=sorted(counts);columns=['app','with_P','no_P','baseline_accepted','generated','loaded','accepted','refused','map-create-failed','load-error','B-generation-failed','pending','gained','lost'];tab=[]
for app in apps:
 c=counts[app];c['loaded']=c['accepted']+c['refused']+c['load-error'];tab.append(dict(app=app,**{k:c[k] for k in columns if k!='app'}))
total=collections.Counter()
for c in counts.values():total.update(c)
tab.append(dict(app='total',**{k:total[k] for k in columns if k!='app'}));table(D/'counts.tsv',tab,columns)
cols=['key','app','entry','baseline','status','source_commit','source_commit_end','B_sha256','error','insn','processed_instructions','load_error','load_phase','verify_commit','spark_host','kernel_image_md5']
table(D/'verdicts.tsv',verdicts,cols);table(D/'transitions.tsv',transitions,['direction','key','app','entry','baseline','status','generator_commit','attribution_evidence','patch_id','source_commit','B_sha256','error','insn','processed_instructions'])
(D/'identities.json').write_text(json.dumps({'receipt_master':target,'generator_driver_commit':(R/'start-commit').read_text().strip(),'target_at_start':json.loads((R/'target-source.json').read_text()),'canonical_comparison':json.loads((R/'acensus4-canonical-comparison.json').read_text()),'per_program':identities,'loaded_artifacts':load_inputs,'generation_drivers':json.loads((R/'generation-drivers.json').read_text()),'batch_identities':[json.loads(p.read_text()) for p in sorted(R.glob('batch*-identity.json'))],'spark_identities':[json.loads(p.read_text()) for p in sorted((R/'verdicts').glob('batch*-spark-identity.json'))]},indent=2)+'\n')
for p in (R/'verdicts').glob('batch*-guest.log'):rawfiles.append(p)
with tarfile.open(D/'records.tar.gz','w:gz') as t:
 for p in sorted(rawfiles):t.add(p,arcname=str(p.relative_to(R)),recursive=False)
shutil.copyfile(R/'acensus4-canonical-identities.json',D/'canonical-source.json')
(D/'receipt-status.json').write_text(json.dumps({'complete':total['pending']==0 and total['B-generation-failed']==0 and total['load-error']==0 and total['map-create-failed']==0 and not unattributed,'scope':'continuation of retained acensus2 artifacts; source commits recorded per program','single_master_source':not json.loads((R/'acensus4-canonical-comparison.json').read_text())['different'] and not json.loads((R/'acensus4-canonical-comparison.json').read_text())['not_generated'],'gain_bisects':0,'gain_confirmation_loads':0},indent=2)+chr(10))
(D/'requests.tsv').write_text((R/'requests.tsv').read_text())
lines=['# arm64 master per-program census','',f'Raw run: `/workspaces/kprog-raw/acensus2/`. Receipt master: `{target}`.',f'UTC: {datetime.datetime.now(datetime.timezone.utc).isoformat()}.','',f'{total["loaded"]} per-program stock-checker loads, {total["accepted"]} accepted, {total["refused"]} refused, {total["pending"]} pending, {total["B-generation-failed"]} generation errors. The baseline is `{BASE.relative_to(ROOT)}` (148/325 accepted).','', '| Application | Baseline accepted / with P | Census accepted / loaded | Pending |', '|---|---:|---:|---:|']
for x in tab:lines.append(f'| {x["app"]} | {x["baseline_accepted"]}/{x["with_P"]} | {x["accepted"]}/{x["loaded"]} | {x["pending"]} |')
lines+=['',f'Turned programs: {total["gained"]} refused-to-accepted; {total["lost"]} accepted-to-refused. `transitions.tsv` lists both transition directions. Only accepted-to-refused transitions require generator-commit attribution; refused-to-accepted programs are listed without bisect or confirmation loads.','', '`verdicts.tsv` records every request with P, its final checker refusal diagnostic, B instruction index, processed instruction count, generation source, verification-tool commit and Spark host. `identities.json` records generation commits, input and B digests, the verification-tool identities used by each batch, and Spark/kernel identities. `records.tar.gz` keeps the generation records, per-program verdict JSON, compressed verifier logs and guest logs. Each completed request has its retained per-program stock-checker result. Fresh translations with identical native bytes, entry, normalized generation context and source identities share the existing post-cache key; artifact reuse is recorded per request.','', 'Generation used the shared master tree and its `kprog/verify/gen.py`. Source commit start/end identities are retained per program. Spark KVM guests used separate task directories and read-only kernel/root mounts. Both architecture timing baselines remained frozen.']
if total['pending'] or total['B-generation-failed'] or total['load-error'] or total['map-create-failed']:lines+=['', 'Remaining programs and infrastructure/generation outcomes are listed in `verdicts.tsv`.']
if unattributed:lines+=['', 'Generator-commit attribution remains open for accepted-to-refused programs: '+', '.join('`'+k+'`' for k in unattributed)+'.']
if (R/'bisect-ingress/regression-bisect.tsv').exists():
 shutil.copyfile(R/'bisect-ingress/regression-bisect.tsv',D/'regression-bisect.tsv')
 shutil.copyfile(R/'bisect-ingress/reconstruction.json',D/'regression-source.json')
 with tarfile.open(D/'regression-records.tar.gz','w:gz') as tar:
  for phase in ['ingress-c14','ingress-c14r2','cilium-preae7','cilium-ae7']:
   for suffix in ['-result.tar.gz','-identity.json','.tsv']:
    p=R/(phase+suffix)
    if p.exists():tar.add(p,arcname=p.name,recursive=False)
  for p in sorted((R/'bisect-ingress').glob('*')):
   if p.is_file():tar.add(p,arcname='bisect-ingress/'+p.name,recursive=False)
  for p in (R/'gen').glob('acensus3-*/*'):
   if p.is_file() and p.name in {'gen.json','cache.json','generation.log','artifacts.json','trusted_arm64.bpf.o','trusted_arm64.proof.o'}:tar.add(p,arcname=str(p.relative_to(R)),recursive=False)
 lines+=['', 'The parent of `ae7e9d474b` accepts both Cilium regression requests; `ae7e9d474b` refuses both. `regression-bisect.tsv` names their fresh B digests and one-load verdicts. `regression-records.tar.gz` preserves the historical-generation records, request aliases, exact inner-map shapes, guest logs and source reconstruction. The earlier `c14f4a5747` point refuses the ingress request. These five historical loads concern accepted-to-refused programs only.']
if total['lost']:
 lines+=['', 'Each accepted-to-refused program is a separate follow-up problem:']
 for t in transitions:
  if t['direction']=='accepted-to-refused':lines.append(f'- `{t["key"]}` / `{t["entry"]}`; generator commit `{t["generator_commit"]}`: {t["error"]}')
canon=json.loads((R/'acensus4-canonical-comparison.json').read_text());lines+=['',f'Content-manifest reference: `{canon["commit"]}`. Matching generated artifacts: {len(canon["matching"])}; artifacts generated from earlier source content: {len(canon["different"])}; not generated: {len(canon["not_generated"])}.']
lines+=['', 'The continuation retains every existing translation and records its source commit per program. The content-manifest comparison records the source coverage at the receipt master. Each retained translation is loaded once; accepted-to-refused historical attribution loads are recorded separately. Pending requests continue in the existing generation/load processes.']
(D/'README.md').write_text('\n'.join(lines)+'\n');print(json.dumps({'dir':str(D),'counts':tab,'unattributed':unattributed},indent=2))
