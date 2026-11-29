from pathlib import Path
import os,select,json,hashlib,subprocess,sys,datetime,gzip
r=Path(__file__).parent;root=Path('/workspaces/repository');f=root/'kprog/formal';label='cilium-caller-config-byte-fault-exit';status=r/('continue-'+label+'-stage7-control1-status.json')
def record(state,**extra):status.write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),'state':state,**extra},indent=2)+'\n')
pid=2868081
try:
 cmd=(Path('/proc')/str(pid)/'cmdline').read_bytes();assert b'continue-cilium-caller-config-byte-input-stage6-local.py' in cmd
 fd=os.pidfd_open(pid);record('finite-parent-completion',pid=pid);select.select([fd],[],[]);os.close(fd)
except (FileNotFoundError,ProcessLookupError):pass
parent=json.loads((r/'continue-cilium-caller-config-byte-input-stage6-status.json').read_text())
if parent['state']!='COMPLETE':record('STOP-parent-not-complete',parent=parent);sys.exit(1)
a=json.loads((r/'formal-caller-config-byte-input-accepted-20261129.json').read_text());v=a['validation'];assert a['peer_staging_equal'] and v['full_jobs']==1838
cl=json.loads((r/'cleanup-config-byte-input-index-20261129.json').read_text());assert cl['status']=='removed-finished-unused-index' and cl['shared_index_before']==cl['shared_index_after'] and not Path(cl['index']).exists()
subprocess.run(['git','merge-base','--is-ancestor',a['commit'],'origin/master'],cwd=root,check=True)
for item in v['sources'].values():
 p='kprog/formal/'+item['path'];b=(root/p).read_bytes();assert hashlib.sha256(b).hexdigest()==item['sha256'];assert b==subprocess.check_output(['git','show','HEAD:'+p],cwd=root)==subprocess.check_output(['git','show',':'+p],cwd=root)
for key,suffix in {'direct':'stage7','focused':'focus1','root':'root1','public':'public1'}.items():
 assert v['receipts'][key]['exit']==0
 assert gzip.decompress((f/'results/m5-cilium-caller-config-byte-input'/(key+'.log.gz')).read_bytes())==(r/('cilium-caller-config-byte-input-'+suffix+'.log')).read_bytes()
for item in v['diagnostics']:
 lab='cilium-caller-config-byte-input-stage'+str(item['stage']);assert json.loads((r/(lab+'.json')).read_text())['exit']!=0
 assert hashlib.sha256((r/(lab+'-source.lean')).read_bytes()).hexdigest()==item['source_sha256']
 assert gzip.decompress((f/'results/m5-cilium-caller-config-byte-input'/('stage'+str(item['stage'])+'.log.gz')).read_bytes())==(r/(lab+'.log')).read_bytes()
plan=json.loads((r/(label+'-plan.json')).read_text())
for item in plan['sources'].values():assert hashlib.sha256((f/item['path']).read_bytes()).hexdigest()==item['sha256']
record('parent-fully-collected-first-actual-direct7',parent=a['commit'])
x=subprocess.run([sys.executable,str(r/'run-cpus20-23-no-timing.py'),label+'-stage7','stdbuf','-oL','-eL','lake','env','lean','-j4','--profile','results/m5-'+label+'/Proof.lean'],stdin=subprocess.DEVNULL)
if x.returncode:record('STOP-first-actual-direct7-failure',returncode=x.returncode);sys.exit(x.returncode)
record('direct7-passed-finishing')
x=subprocess.run([sys.executable,str(r/('finish-'+label+'-local.py'))],stdin=subprocess.DEVNULL)
record('COMPLETE' if x.returncode==0 else 'STOP-actual-finisher-failure',returncode=x.returncode);sys.exit(x.returncode)
