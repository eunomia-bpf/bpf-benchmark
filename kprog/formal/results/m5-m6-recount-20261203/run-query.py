from pathlib import Path
import os,sys,subprocess,time,json,signal,hashlib,resource
d=Path(__file__).parent; label=sys.argv[1]; cmd=sys.argv[2:]; root=Path('/workspaces/repository/kprog/formal')
os.chdir(root); os.sched_setaffinity(0,{16,17,18,19})
os.environ['LEAN_NUM_THREADS']='2'
os.environ['LEAN_PATH']='/var/tmp/kprog-tmp/formal69/lean:/var/tmp/kprog-tmp/formal68/lean:/var/tmp/kprog-tmp/formal67/lean:/var/tmp/kprog-tmp/formal66/lean:/var/tmp/kprog-tmp/formal65/lean:/var/tmp/kprog-tmp/formal64/lean:/var/tmp/kprog-tmp/formal63/lean:/var/tmp/kprog-tmp/formal62/lean:/var/tmp/kprog-tmp/formal61/lean:/var/tmp/kprog-tmp/formal60/lean:/var/tmp/kprog-tmp/formal59/lean:/var/tmp/kprog-tmp/formal58/lean:/var/tmp/kprog-tmp/formal57/lean:/var/tmp/kprog-tmp/formal56/lean:/var/tmp/kprog-tmp/formal55/lean:/var/tmp/kprog-tmp/formal54/lean:/var/tmp/kprog-tmp/formal53/lean:/var/tmp/kprog-tmp/formal52/lean:/var/tmp/kprog-tmp/formal51/lean:/var/tmp/kprog-tmp/formal50/lean:/var/tmp/kprog-tmp/formal49/lean:/var/tmp/kprog-tmp/formal48/lean:/var/tmp/kprog-tmp/formal47/lean:/var/tmp/kprog-tmp/formal46/lean:/var/tmp/kprog-tmp/formal45/lean:/var/tmp/kprog-tmp/formal43/lean:'+str(root/'.lake/build/lib/lean')+':'+Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/lean-path.txt').read_text().strip()
os.environ['LAKE_OVERRIDE_LEAN']='true'
os.environ['LEAN_SYSROOT']='/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain'
start=time.time(); peak=0; cutoff=False
start_head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
source_patch=subprocess.check_output(['git','-C',str(root.parent.parent),'diff','--','kprog/formal'])
(d/'logs'/(label+'.start.patch')).write_bytes(source_patch)
source_hashes={arg:hashlib.sha256(Path(arg).read_bytes()).hexdigest() for arg in cmd if arg.endswith('.lean') and Path(arg).is_file()}

def limit(): resource.setrlimit(resource.RLIMIT_AS,(8*1024**3,8*1024**3))
with (d/'logs'/(label+'.log')).open('x') as log:
 p=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
 while p.poll() is None:
  total=0
  for line in subprocess.check_output(['ps','-eo','pid,pgid'],text=True).splitlines()[1:]:
   a=line.split()
   if len(a)!=2 or int(a[1])!=p.pid:continue
   try:
    for row in Path('/proc/'+a[0]+'/smaps_rollup').read_text().splitlines():
     if row.startswith('Pss:'):total+=int(row.split()[1]);break
   except (FileNotFoundError,ProcessLookupError,PermissionError):pass
  peak=max(peak,total)
  extra=0
  rows=subprocess.check_output(['ps','-eo','pid,ppid,pgid,args'],text=True).splitlines()[1:]
  owners={int(a[0]) for line in rows if len(a:=line.split(None,3))==4 and a[3].startswith('python3 '+str(Path(__file__).resolve()))}
  descendants=set(owners)
  for _ in range(5):
   for line in rows:
    a=line.split(None,3)
    if len(a)==4 and int(a[1]) in descendants: descendants.add(int(a[0]))
  for pid in descendants:
   try:
    if os.getpgid(pid)==p.pid:continue
    for row in Path('/proc/'+str(pid)+'/smaps_rollup').read_text().splitlines():
     if row.startswith('Pss:'):extra+=int(row.split()[1]);break
   except (FileNotFoundError,ProcessLookupError,PermissionError):pass
  if total+extra>7.5*1024*1024:
   cutoff=True
   try:os.killpg(p.pid,signal.SIGTERM)
   except ProcessLookupError:pass
  time.sleep(.1)
 receipt={'start_head':start_head,'source_hashes':source_hashes,'source_patch_sha256':hashlib.sha256(source_patch).hexdigest(),'command':cmd,'exit':p.returncode,'peak_pss_kib':peak,'memory_cutoff':cutoff,'seconds':time.time()-start,
 'cpus':[16,17,18,19],'memory_limit_kind':'summed process PSS','memory_limit_gib':8,'head':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()}
 (d/'logs'/(label+'.json')).write_text(json.dumps(receipt,indent=2)+'\n')
 print(json.dumps(receipt),flush=True)
 sys.exit(p.returncode)
