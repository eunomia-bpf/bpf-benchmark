from pathlib import Path
import datetime,gzip,hashlib,json,os,re,select,subprocess,traceback
r=Path(__file__).parent;root=Path('/workspaces/repository');d=root/'kprog/formal/results/m5-cilium-caller-config-byte-second-provider';phase='provider-fmov-store-entry-repair-20261130';label='cilium-caller-config-byte-second-provider';status=r/(phase+'-status.json')
def record(state,**extra):status.write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'state':state,**extra},indent=2)+'\n')
try:
 record('finite-original-focused9-completion',pid=3154273)
 try:
  assert b'continue-cilium-caller-config-byte-second-provider-stage2-focus9-local.py' in (Path('/proc/3154273/cmdline')).read_bytes();fd=os.pidfd_open(3154273);select.select([fd],[],[]);os.close(fd)
 except (FileNotFoundError,ProcessLookupError):pass
 term=json.loads((r/(label+'-focus9.json')).read_text());assert term['exit']!=0
 control=json.loads((d/'focus9-deferred-fmov-store-control.json').read_text());p=root/control['source'];assert hashlib.sha256(p.read_bytes()).hexdigest()==control['source_baseline_sha256']
 log=(r/(label+'-focus9.log')).read_bytes();reported=set(re.findall(r'error: KProgFormal/ClightRefinement/([A-Za-z0-9]+)\.lean:',log.decode()));names={'provider':'Arm64CiliumCallerConfigByteSecondProvider','fmov-store-entry':'Arm64FmovStoreEntry'};names.update({'reported-'+ns:ns for ns in sorted(reported-set(names.values()))});negative={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'terminal':term,'sources':{},'log_sha256':hashlib.sha256(log).hexdigest()}
 for key,ns in names.items():
  q=root/'kprog/formal/KProgFormal/ClightRefinement'/(ns+'.lean');b=q.read_bytes();negative['sources'][key]={'path':str(q.relative_to(root)),'sha256':hashlib.sha256(b).hexdigest()}
  for dest in [r/('provider-focus9-'+key+'-source.lean'),d/('focus9-'+key+'-source.lean')]:assert not dest.exists();dest.write_bytes(b)
 (d/'focus9-failure.log.gz').write_bytes(gzip.compress(log,mtime=0));(d/'focus9-failure.json').write_bytes((r/(label+'-focus9.json')).read_bytes())
 for dest in [r/'provider-focus9-complete-failure-record-20261130.json',d/'focus9-complete-failure-record.json']:assert not dest.exists();dest.write_text(json.dumps(negative,indent=2)+'\n')
 record('full-actual-negative-archived-repairing-only-reported-temp-binding',reported=sorted(reported))
 s=p.read_text();assert s.count("_t'2789")==3;s=s.replace("_t'2789","_t'2799");p.write_text(s)
 lab='arm64-fmov-store-entry-repair1';record('actual-direct-repair-running',source_sha256=hashlib.sha256(p.read_bytes()).hexdigest())
 subprocess.run(['python3',str(root/'kprog/formal/tools/run_lean_resources.py'),str(r),lab,'lake','env','lean','-j4','KProgFormal/ClightRefinement/Arm64FmovStoreEntry.lean'],cwd=root,stdin=subprocess.DEVNULL)
 proof=json.loads((r/(lab+'.json')).read_text());out=(r/(lab+'.log')).read_bytes()
 if proof['exit']!=0:
  b=p.read_bytes();(r/(lab+'-source.lean')).write_bytes(b);(d/(lab+'-source.lean')).write_bytes(b);(d/(lab+'-failure.json')).write_bytes((r/(lab+'.json')).read_bytes());(d/(lab+'-failure.log.gz')).write_bytes(gzip.compress(out,mtime=0));record('STOP-actual-direct-repair-failure',receipt=proof);raise SystemExit(1)
 assert b'error:' not in out and b'sorryAx' not in out;(d/'fmov_store_entry_repair.log.gz').write_bytes(gzip.compress(out,mtime=0))
 v={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'Only three stale FMOV destination-temp references2789→actual2799 changed, preserving original input frame/trace/heap proof and default limits/resources/models/C.','source':control['source'],'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'direct':proof,'negative':negative,'integration':'Provider focused10/root/public not yet passed; M5 open.','raw':str(r)}
 (d/'fmov-store-entry-repair-validation.json').write_text(json.dumps(v,indent=2)+'\n');paths=[control['source']]+[str((d/('focus9-'+key+'-source.lean')).relative_to(root)) for key in negative['sources']];paths += [str((d/n).relative_to(root)) for n in ['focus9-complete-failure-record.json','focus9-failure.json','focus9-failure.log.gz','fmov_store_entry_repair.log.gz','fmov-store-entry-repair-validation.json','focus9-deferred-fmov-store-control.json']]
 assert len(paths)==len(set(paths));(r/(phase+'-paths.json')).write_text(json.dumps(paths,indent=2)+'\n');subprocess.run(['git','diff','--check','--',*paths],cwd=root,check=True);record('actual-direct-repair-passed-publishing',direct=proof)
 subprocess.run(['python3',str(r/('publish-'+phase+'-local.py'))],cwd=root,stdin=subprocess.DEVNULL,check=True);pub=json.loads((r/(phase+'-publication.json')).read_text());record('COMPLETE-direct-repair-pushed',publication=pub,direct=proof,next='Recover only missing integrated focused10/root/public; keep accepted direct checks.')
except Exception:record('STOP-actual-continuation-failure',traceback=traceback.format_exc());raise
