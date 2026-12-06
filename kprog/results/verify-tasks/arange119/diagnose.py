from pathlib import Path
import subprocess,time,tarfile,json,hashlib,urllib.request,gzip,shutil
D=Path('/home/yunwei37/kprog-verify/arange119-capture');D.mkdir(parents=True,exist_ok=True)
W=Path('/home/yunwei37/kprog-arm64');WS=D/'ws';WS.mkdir(exist_ok=True)
BASE='http://10.42.1.21:19819/';HOST=1;PREFIX='kprog-raw/arange117'
phase='arange117-001'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def get(n):return urllib.request.urlopen(BASE+n,timeout=300).read()
def execute():
 a=D/'arange117-001-input.tar.gz';a.write_bytes(get(a.name))
 with tarfile.open(a) as t:
  for m in t.getmembers():
   assert m.isfile() and not m.name.startswith('/') and '..' not in Path(m.name).parts
   p=WS/m.name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(t.extractfile(m).read());p.chmod(m.mode)
 manifest=json.loads((WS/PREFIX/(phase+'-identity.json')).read_text())
 for name,h in manifest['files'].items():assert sha(WS/name)==h,name
 cap=WS/'kprog-raw/arange119';cap.mkdir(parents=True,exist_ok=True)
 (cap/'state_log.c').write_bytes(get('state_log.c'))
 subprocess.run(['gcc','-shared','-fPIC','-O2',str(cap/'state_log.c'),'-o',str(cap/'state_log.so'),'-ldl'],check=True,stdin=subprocess.DEVNULL)
 logpath=D/'diagnostic-guest.log';out='/workspaces/kprog-raw/arange119/diagnostic'
 args=['sudo','-n','docker','run','-i','--rm','--name','kprog-arm64-diagnostic-arange119-'+str(HOST),'--device','/dev/kvm','-v',str(W)+':'+str(W)+':ro','-v',str(D)+':'+str(D),'kprog-qemu-arm64:24.04','qemu-system-aarch64','-M','virt','-accel','kvm','-cpu','host','-smp','2','-m','16G','-nographic','-monitor','none','-no-reboot','-kernel',str(W/'Image'),'-fsdev','local,id=rootfs,path='+str(W/'root')+',security_model=none,multidevs=remap,readonly=on','-device','virtio-9p-device,fsdev=rootfs,mount_tag=/dev/root','-fsdev','local,id=ws,path='+str(WS)+',security_model=none,multidevs=remap','-device','virtio-9p-device,fsdev=ws,mount_tag=ws','-append','console=ttyAMA0 root=/dev/root rootfstype=9p rootflags=trans=virtio,version=9p2000.L,access=any ro init=/bin/sh loglevel=4 panic=30 oops=panic raid=noautodetect']
 with logpath.open('xb') as log:
  p=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=log,stderr=subprocess.STDOUT);(D/'guest.pid').write_text(str(p.pid))
  while b'job control turned off' not in logpath.read_bytes():
   if p.poll() is not None:raise RuntimeError('guest boot '+str(p.returncode))
   time.sleep(1)
  cmd='mount -t proc proc /proc; mount -t sysfs sysfs /sys; mount -t tmpfs tmpfs /run; mount -t tmpfs tmpfs /tmp; mount -t tmpfs tmpfs /var/tmp; mount -t 9p -o trans=virtio,version=9p2000.L,access=any ws /workspaces; ulimit -l unlimited; insmod /artifacts/kinsn/bpf_arm64_native_lab.ko; export HOME=/root PYTHONDONTWRITEBYTECODE=1 ARCH=arm64 VERIFY_B=/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b; export LD_PRELOAD=/workspaces/kprog-raw/arange119/state_log.so STATE_LOG_FILE=/workspaces/kprog-raw/arange119/full-state.log; uname -r; python3 -I /workspaces/repository/kprog/verify/verify_guest.py /workspaces/'+PREFIX+'/'+phase+'.tsv /workspaces/'+PREFIX+'/gen '+out+' 1 /workspaces/kprog-raw/verify-arm64-20261202/inner; echo AREGEN_GUEST_STATUS:$?; unset LD_PRELOAD; echo 1 > /proc/sys/kernel/sysrq; echo o > /proc/sysrq-trigger\n'
  p.stdin.write(cmd.encode());p.stdin.flush();rc=p.wait()
  if rc:raise RuntimeError('guest exit '+str(rc))

 assert 'AREGEN_GUEST_STATUS:0' in logpath.read_text(errors='replace')
 cap=WS/'kprog-raw/arange119';raw=cap/'full-state.log'
 ident=dict(diagnostic_only=True,indexed_verdict_unchanged=True,source_commit=manifest['source_commit'],request=manifest['keys'][0],guest_memory='16G',log_level=6,capacity=1073741823,log_bytes=raw.stat().st_size,image_sha256=sha(W/'Image'),verify_b_sha256=sha(WS/'kprog-raw/verify-arm64-20261202/bin/verify-b'),input_archive_sha256=sha(a),verified_members=len(manifest['files']))
 (D/'identity.json').write_text(json.dumps(ident,indent=2)+'\n')
 # Publish the metadata independently, before compression, so either step is recoverable.
 meta=D/'arange119-metadata.tar.gz'
 with tarfile.open(meta,'w:gz') as t:
  for f in [D/'identity.json',logpath,*sorted((cap/'diagnostic').iterdir())]:t.add(f,arcname=f.name,recursive=False)
 upload(meta)
 compressed=cap/'full-state.log.gz';tmp=cap/'full-state.log.gz.partial'
 with raw.open('rb') as f,gzip.open(tmp,'wb',compresslevel=3) as g:shutil.copyfileobj(f,g)
 tmp.rename(compressed)
 upload(compressed)
 (D/'capture.done').write_text('uploaded\n')
 print('diagnostic uploaded',ident['log_bytes'],flush=True)
def upload(path):
 import http.client
 u=urllib.request.urlparse(BASE) if False else None
 c=http.client.HTTPConnection('10.42.1.21',19819,timeout=300)
 c.putrequest('POST','/'+path.name);c.putheader('Content-Length',str(path.stat().st_size));c.endheaders()
 with path.open('rb') as f:
  while b:=f.read(1048576):c.send(b)
 r=c.getresponse();assert r.status==200,(r.status,r.read());c.close()
execute()
