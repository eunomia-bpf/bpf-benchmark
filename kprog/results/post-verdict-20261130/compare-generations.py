"""Read historical request receipts and compare against retained post verdicts."""
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import hashlib, importlib.util, io, json, os, re, tarfile, traceback
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
RAW=Path('/workspaces/kprog-raw/perf/post-verdict-20261130/generation-comparison-20261130')
OLD=Path('/workspaces/kprog-raw/verified')
SOURCES={
 'otel':OLD/'checked-corpus-20261126-qm/service.tar.gz',
 'bcc':OLD/'checked-corpus-20261125-ktime2/bcc/service.tar.gz',
 'cilium':OLD/'checked-corpus-20261125-kdata4/cilium/service.tar.gz',
 'tetragon':OLD/'checked-corpus-20261125-kdata4/tetragon/service.tar.gz',
 'tracee':OLD/'checked-corpus-20261125-kdata4/tracee/service.tar.gz',
 'katran':OLD/'checked-corpus-20261125-ktime2/katran/service.tar.gz'}
spec=importlib.util.spec_from_file_location('post_collect',HERE/'collect-stopped-check.py')
collector=importlib.util.module_from_spec(spec);spec.loader.exec_module(collector)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(name,value):
 p=RAW/name;p.write_text(json.dumps(value,indent=2)+'\n')
 with p.open('rb') as f:os.fsync(f.fileno())
def old_requests(app,path):
 rows={};receipts={};selected={};start=path.stat()
 with tarfile.open(path,mode='r|gz') as outer:
  for member in outer:
   if member.name.endswith('/requests/requests.jsonl'):
    data=outer.extractfile(member).read();selected[member.name]=dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
    for line in data.decode().splitlines():
     receipt=json.loads(line);assert receipt['request_id'] not in receipts
     receipts[receipt['request_id']]=receipt
   if '/requests/' not in member.name or not re.search(r'/\d+\.(success|failure)\.tar\.gz$',member.name):continue
   data=outer.extractfile(member).read();rid=int(Path(member.name).name.split('.')[0]);row=dict(app=app,archive=str(path),request_member=member.name,request_archive_sha256=hashlib.sha256(data).hexdigest(),request_id=rid,retained={})
   with tarfile.open(fileobj=io.BytesIO(data)) as inner:
    for name in ['kernel.entry','kernel.metadata.json','kernel.facts.json','source-identities.json','generated/artifacts.json','checked-simulator-verification.json','simulator-failure.json']:
     try:payload=inner.extractfile('request/'+name).read()
     except KeyError:continue
     row['retained'][name]=dict(bytes=len(payload),sha256=hashlib.sha256(payload).hexdigest())
     row[name]=json.loads(payload) if name.endswith('.json') else payload.decode().strip()
   rows[rid]=row
 after=path.stat();assert (start.st_size,start.st_mtime_ns)==(after.st_size,after.st_mtime_ns)
 assert set(rows)==set(receipts),(app,set(rows)^set(receipts))
 for rid,row in rows.items():
  receipt=receipts[rid];sf=receipt.get('simulator_failure',row.get('simulator-failure.json',{}))
  row['receipt']={k:v for k,v in receipt.items() if k!='simulator_failure'}
  row['b_stock_passed']=receipt.get('b_stock_passed')
  error=sf.get('stderr') or sf.get('error') or ''
  row['old_reason']='stock verifier accepted' if row['b_stock_passed'] else error
  if sf:row['simulator_failure']=sf
  row['prog_type']=row.get('kernel.facts.json',{}).get('prog_type',row.get('kernel.metadata.json',{}).get('load_context',{}).get('prog_type'))
 result=dict(app=app,archive=str(path),bytes=after.st_size,sha256=sha(path),requests=len(rows),passed=sum(bool(r['b_stock_passed']) for r in rows.values()),receipt_members=selected,rows=list(rows.values()))
 write('historical-'+app+'.json',result)
 print(json.dumps({k:result[k] for k in ['app','archive','requests','passed']}),flush=True)
 return result
RAW.mkdir(parents=True,exist_ok=True)
controller=dict(pid=os.getpid(),started=datetime.now(timezone.utc).isoformat(),status=None,scope='Read retained archives/logs only; no guest, loader, compiler, image or timing job. Name/type correspondence does not establish identical inputs or causality.')
write('controller.json',controller)
try:
 historical=[old_requests(app,path) for app,path in SOURCES.items()]
 post=[]
 x86=json.loads((HERE/'llc-helper-stopped-check.json').read_text())
 for app,result in x86['apps'].items():
  for row in result['verdicts']:post.append(dict(row,app=app,isa='x86',run=result['run'],partial=not result['result_present']))
 spark=Path('/workspaces/kprog-raw/perf/arm64-offstack-20261130/spark-check-20261130')
 snapshots=[]
 for machine in ['spark-9773-check4','spark-d5fe-check4']:
  for path in sorted((spark/machine).rglob('*.post_rejit.log')):
   before=sha(path);rows=collector.verdicts(path);assert sha(path)==before
   name=path.name;app=next(a for a,needle in [('otel','otelcol'),('bcc','bcc'),('cilium','cilium'),('tetragon','tetragon'),('tracee','tracee'),('katran','katran')] if needle in name)
   run=path.parents[2];partial=not (run/'details/result.json').is_file()
   snapshots.append(dict(path=str(path),bytes=path.stat().st_size,sha256=before,app=app,partial=partial,verdicts=len(rows),passed=sum(r['b_stock_passed'] for r in rows)))
   for row in rows:post.append(dict(row,app=app,isa='arm64',run=str(run),partial=partial))
 write('post-verdicts.json',dict(spark_snapshots=snapshots,rows=post))
 comparisons=[]
 for old in historical:
  for row in old['rows']:
   if not row['b_stock_passed']:continue
   entry=row.get('kernel.entry','')
   for isa in ['x86','arm64']:
    matches=[r for r in post if r['app']==old['app'] and r['isa']==isa and r['name']==entry[:15] and r['prog_type']==row['prog_type']]
    comparisons.append(dict(app=old['app'],old_request_id=row['request_id'],old_entry=entry,old_type=row['prog_type'],old_archive=old['archive'],old_member=row['request_member'],old_reason=row['old_reason'],old_finished=row['receipt'].get('finished'),old_native_sha256=row['receipt'].get('native_sha256'),post_isa=isa,identity='app + kernel name (15 bytes) + program type; source/native/map/kernel identities may differ',match_count=len(matches),ambiguous=len(matches)>1,matches=[dict(source_prog_id=r['source_prog_id'],native_prog_id=r['native_prog_id'],b_prog_id=r['b_prog_id'],b_stock_passed=r['b_stock_passed'],post_reason=collector.reason(r),verification_error=r['verification_error'],original_bpf_tag=r['original_bpf_tag'],run=r['run'],partial=r['partial']) for r in matches]))
 report=dict(collected_at=datetime.now(timezone.utc).isoformat(),historical=[{k:v for k,v in h.items() if k!='rows'} for h in historical],spark_snapshots=snapshots,comparisons=comparisons,scope=controller['scope'],limitations=['Historical 156/359 attribution must be recomputed from actual dated receipts; no assumed 11-28/29 identity.','Multiple matches are explicit candidates, never collapsed or called exact-input regressions.','Missing, partial or unmatched programs are unknown.','ARM comparisons use corresponding program names across ISAs, not equal machine-code inputs.'])
 write('comparison.json',report)
 controller['status']=0
except Exception:
 controller.update(status=1,error=traceback.format_exc());print(controller['error'],flush=True)
controller['finished']=datetime.now(timezone.utc).isoformat();write('controller.json',controller)
(RAW/'exit-code').write_text(str(controller['status'])+'\n')
raise SystemExit(controller['status'])
