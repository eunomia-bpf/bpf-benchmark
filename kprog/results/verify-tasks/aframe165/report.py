from pathlib import Path
import csv,json,datetime,collections,hashlib,subprocess,sys,tarfile,io
R=Path('/workspaces/kprog-raw/aframe165');M=Path('/workspaces/repository');D=M/'kprog/results/verify-tasks/aframe165';D.mkdir(parents=True,exist_ok=True);coord=Path('/workspaces/.agent-state/kprog-lanes/coordinator');stamp=datetime.datetime.now(datetime.timezone.utc).isoformat();inv=json.loads((R/'inventory.json').read_text());rec=json.loads((R/'records.json').read_text()) if (R/'records.json').exists() else {};base=json.loads((M/'kprog/results/verify-tasks/aframe162/snapshot.json').read_text());source=(R/'source-commit.txt').read_text().strip();jobs=json.loads((R/'jobs.json').read_text());rows=[];vlogs=[]
for x in inv:
 k=x['request'];y=rec.get(k,{});g=R/'gen'/k/'gen.json';gg=json.loads(g.read_text()) if g.exists() else {};status=y.get('status') or ('generation-error' if gg.get('status')=='error' else 'generation-pending' if x.get('recovered_entry') else 'native-input-missing');processed='';instruction='';log=y.get('log','')
 failure={};cache=g.parent/'cache.json'
 if cache.exists():
  for line in json.loads(cache.read_text()).get('error','').splitlines():
   try:command=json.loads(line)
   except ValueError:continue
   if 'command' in command and command.get('returncode')!=0:failure=dict(returncode=command['returncode'],stderr=' | '.join(command.get('stderr','').splitlines()[:2]))
 next_step=('review the measured frontend allocation failure at the 6 GiB bound; no B was published' if 'out of memory' in failure.get('stderr','') else x['next_step'])
 if log:
  p=subprocess.run(['python3',str(coord/'tools/vlog.py'),log],stdin=subprocess.DEVNULL,capture_output=True,text=True);fields=p.stdout.strip().split('\t');vlogs.append(dict(request=k,verdict=y.get('status',''),first_instruction=fields[2] if len(fields)>2 else '',processed=next((v.split('=',1)[1] for v in fields if v.startswith('processed=')),''),log=log));processed=vlogs[-1]['processed'];instruction=vlogs[-1]['first_instruction']
 rows.append(dict(request=k,application=x['app'],initial_cause=x['cause'],current_status=status,entry=x.get('recovered_entry',''),native=x.get('recovered_native',''),source_commit=gg.get('source_commit',source if y.get('B') else ''),B=y.get('B',''),mode=y.get('mode',''),claim_rc=y.get('claim_rc',''),log=log,processed=processed,first_instruction=instruction,error=failure.get('stderr') or gg.get('error',''),generation_returncode=failure.get('returncode',''),next_step=next_step))
counts=[]
for b in base['counts']:
 app=b['application']
 if app=='all':continue
 own=[x for x in rows if x['application']==app];gained=sum(x['current_status']=='accepted' for x in own);counts.append(dict(application=app,before_accepted=b['after_accepted'],after_accepted=b['after_accepted']+gained,manifest_total=b['manifest_total'],indexed_baseline_total=b['indexed_total'],manifest_only=len(own),cohort_accepted=gained,cohort_refused=sum(x['current_status']=='refused' for x in own),cohort_generation_error=sum(x['current_status']=='generation-error' for x in own),cohort_pending=sum(x['current_status'] not in ('accepted','refused','generation-error','native-input-missing') for x in own),cohort_native_missing=sum(x['current_status']=='native-input-missing' for x in own)))
def table(name,data,fields):
 with (D/name).open('w') as f:
  w=csv.DictWriter(f,fields,delimiter='\t');w.writeheader();w.writerows(data)
table('programs.tsv',rows,list(rows[0]));table('counts.tsv',counts,list(counts[0]));table('vlog.tsv',vlogs,['request','verdict','first_instruction','processed','log'])
for n in ['inventory.json','shape-provenance.json','manifest.tsv','requests.tsv','source-commit.txt','verify-commit.txt','before.json','launch.json']:(D/n).write_bytes((R/n).read_bytes())
(D/'records.json').write_text(json.dumps(rec,indent=2)+'\n');(D/'jobs.json').write_text(json.dumps(jobs,indent=2)+'\n')
for n in ['prepare.py','setup.py','driver.py','driver-wrapper.py','server.py','load.py','generate.sh','report.py','cleanup.py']:
 if (R/n).exists():(D/n).write_bytes((R/n).read_bytes())
pids={p.stem:p.read_text().strip() for p in R.glob('*.pid')}
import re
for host in [1,2]:
 remote=coord/'spark-relay/res'/('aframe165-%03d.out'%host)
 if remote.exists():
  match=re.search(r'worker_pid=(\d+)',remote.read_text())
  if match:pids['spark'+str(host)+'_worker']=match.group(1)
launch=json.loads((R/'launch.json').read_text())
snapshot=dict(time=stamp,source_commit=source,verify_commit=source,manifest=349,indexed_baseline=325,cohort=24,initial_causes=dict(collections.Counter(x['cause'] for x in inv)),statuses=dict(collections.Counter(x['current_status'] for x in rows)),generation_rc=(R/'generate.rc').read_text().strip() if (R/'generate.rc').exists() else None,driver_done=(R/'driver.done').exists(),pids=pids,production_changes=0,actual_loads=sum(x.get('mode')=='one-changed-B-load' for x in rec.values()),retained=sum(x.get('mode')=='retained-index' for x in rec.values()),counts=counts)
(D/'snapshot.json').write_text(json.dumps(snapshot,indent=2)+'\n')
with tarfile.open(D/'evidence.tar.gz','w:gz') as tar:
 seen=set()
 def add(p,name):
  if name not in seen and p.is_file():tar.add(p,arcname=name,recursive=False);seen.add(name)
 for x in inv:
  d=Path(x['metadata']).parent
  for p in d.iterdir():
   if p.is_file():add(p,'historical/'+x['request']+'/'+p.name)
 for p in R.glob('*.log'):add(p,'pipeline/'+p.name)
 for p in R.glob('*.txt'):add(p,'pipeline/'+p.name)
 for p in (R/'gen').glob('*/gen.json'):add(p,'generation/'+p.parent.name+'/'+p.name)
 for p in (R/'gen').glob('*/generation.log'):add(p,'generation/'+p.parent.name+'/'+p.name)
 for p in (R/'gen').glob('*/cache.json'):add(p,'generation/'+p.parent.name+'/'+p.name)
 for folder in ['contexts','results']:
  root=R/folder
  if root.exists():
   for p in root.rglob('*'):
    if p.is_file() and p.suffix not in ('.o',):add(p,str(p.relative_to(R)))
 for p in R.glob('*-identity.json'):add(p,'identities/'+p.name)
lines=[f'Arm64 manifest-only request reconciliation',f'',f'Snapshot {stamp}. Generation and verification source {source}, already on master. Production changes: zero. The cohort is the 24 manifest requests absent from the indexed 325-request set in aframe162.','', 'All 24 original manifest rows have empty entry and native-object fields. The earlier existence check used Path("") and therefore tested the current directory; the metadata paths and raw source bytecode files exist, while those rows do not identify native ELF files. Twenty-two captures record a successful native-link proof step followed by a frontend compile ending with exit status -9. Their failed-generation cleanup removed the generated native ELF and B. Two captures, Tetragon post-zI4Shd and Cilium post-m1Ugyx, contain raw source bytecode and metadata with no generation record. No checker instruction exists for these historical failures. inventory.json records each request, original log, failed command, return code, raw instruction count and content digests.','', 'For the 22 historical generation errors, the recorded native-link command supplies the entry symbol. A retained native ELF from the same application and run is byte-identical to the frozen application object, and the entry is present in its symbol table. The recovered request manifest records that ELF and entry. Tracee inner-map shapes come from same-run retained contexts with matching outer-map fields; all matching shapes agree. OTel shapes come from the original run\'s map-create and program-load records, using inner_shapes.py. shape-provenance.json records the evidence per map.','', 'Generation runs with two workers on CPUs 8-19. Only generation inherits the 6 GiB address-space bound. Changed B uses bsame.py canonical identity and the shared vindex claim/add protocol; there is no earlier B for these request ids to compare. Retained and busy claims stop before a load. First loads run in 16 GiB Spark KVM guests. Each completed load is summarized with vlog.py. programs.tsv and records.json retain verdict and generating source identities.','',f'Statuses: {json.dumps(snapshot["statuses"],sort_keys=True)}. Actual first loads: {snapshot["actual_loads"]}. Retained verdict reuse: {snapshot["retained"]}.','', 'Accepted / total, fixed aframe162 snapshot before this cohort -> after this cohort. The 325-request column is the explicitly named indexed baseline set; concurrent tasks retain their separate measurements.','', '| Application | Manifest before | Manifest after | Indexed baseline |','| --- | ---: | ---: | ---: |']
for x in counts:lines.append(f'| {x["application"]} | {x["before_accepted"]}/{x["manifest_total"]} | {x["after_accepted"]}/{x["manifest_total"]} | {x["before_accepted"]}/{x["indexed_baseline_total"]} |')
lines.append(f'| All | {sum(x["before_accepted"] for x in counts)}/349 | {sum(x["after_accepted"] for x in counts)}/349 | {sum(x["before_accepted"] for x in counts)}/325 |')
lines += ['', 'Arithmetic correction: the total sums the six application rows. The README total row in receipt 2d60aa3e counted the baseline total row a second time; the per-application counts in that receipt are unchanged.']
nextstep='After driver.done appears, read generate.rc, records.json, jobs.json and pipeline-error.txt if present; run report.py --commit to capture the final cohort counts and first-load summaries. The driver owns collection and index additions; do not repeat claims or loads. For post-zI4Shd and post-m1Ugyx, recover the original native ELF and exact entry from retained artifacts, then generate only those two inputs. Their raw bytecode hashes and instruction counts are recorded; matching instruction counts alone does not identify P.'
lines+=['',f'Background processes: {json.dumps(pids,sort_keys=True)}. Raw output: /workspaces/kprog-raw/aframe165/. Generation timeout is 6000 seconds from launch; expected generation finish is before {launch["expected_generation_finish_before"]}, and the worktree cleanup deadline is {launch["cleanup_deadline"]}. Relay requests aframe165-001 and aframe165-002 start Spark workers and record their remote PIDs in spark-relay/res/aframe165-00N.out. The driver removes the unchanged task worktree after generation and packaging. The cleanup process bounds its lifetime.','',f'Exact next step: {nextstep}','','Blockers: the two never-generated captures have no recorded native ELF or entry. Completed generation errors remain recorded with their compiler diagnostics; unfinished requests are owned by the background pipeline until completion. No performance or paper work ran.']
body='\n'.join(lines)+'\n';(D/'README.md').write_text(body);(D/'result.md').write_text(body);(coord/'cx/aframe165/result.md').write_text(body);(R/'result.md').write_text(body)
if '--commit' in sys.argv:
 msg=R/'receipt-message.txt';msg.write_text('Record arm64 manifest-only input recovery and verification status\n');p=subprocess.run(['bash',str(coord/'csub/commit.sh'),'aframe165',str(msg),*[str(p.relative_to(M)) for p in sorted(D.iterdir()) if p.is_file()]],cwd=M,stdin=subprocess.DEVNULL,capture_output=True,text=True);(R/'receipt-commit.log').write_text(p.stdout+p.stderr);p.check_returncode();commit=subprocess.check_output(['git','-C',str(M),'rev-parse','HEAD'],stdin=subprocess.DEVNULL,text=True).strip();(R/'receipt-commit.txt').write_text(commit+'\n');(coord/'cx/aframe165/result.md').write_text(body+'\nReceipt commit: '+commit+' — Record arm64 manifest-only input recovery and verification status.\n');print('receipt',commit)
print('cohort',snapshot['statuses'],'first loads',snapshot['actual_loads'])
