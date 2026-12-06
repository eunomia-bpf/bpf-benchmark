from pathlib import Path
import subprocess,urllib.request,json,gzip,shutil,tarfile,time,hashlib,traceback
R=Path('/home/yunwei37/kprog-verify/atetframe181');R.mkdir(parents=True,exist_ok=True)
BASE='http://10.42.1.20:56889/'
W=Path('/home/yunwei37/kprog-arm64');WS=Path('/home/yunwei37/kprog-verify/atetframe159/ws')
key='arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def post(p):
 with p.open('rb') as f:
  req=urllib.request.Request(BASE+p.name,data=f.read(),method='POST')
  assert urllib.request.urlopen(req,timeout=300).status==200
try:
 root=Path('/home/yunwei37/kprog-verify')
 prior=[]
 for ip in root.glob('atetframe*/identity*.json'):
  try:
   data=json.loads(ip.read_text())
   if data.get('B_sha256')=='f1d168750b16f4339db44582ca2209b7e5091f86d16852d748f888abd67994c0' and data.get('diagnostic_only'):prior.append(str(ip))
  except (OSError,ValueError):pass
 if prior:
  (R/'existing-diagnostic.json').write_text(json.dumps(prior,indent=2)+'\n');post(R/'existing-diagnostic.json')
  print('Existing diagnostic; capture skipped',flush=True);raise SystemExit(0)
 assert not (R/'guest.log').exists(), 'diagnostic already started'
 (R/'state_log.c').write_bytes(urllib.request.urlopen(BASE+'state_log.c',timeout=60).read())
 subprocess.run(['gcc','-shared','-fPIC','-O2',str(R/'state_log.c'),'-o',str(R/'state_log.so'),'-ldl'],check=True,stdin=subprocess.DEVNULL)
 rows=(WS/'kprog-raw/atetframe159/atetframe159-001.tsv').read_text().splitlines()
 selected=[x for x in rows if x.split('\t')[0]+'-'+x.split('\t')[2]==key];assert len(selected)==1
 (R/'one.tsv').write_text(selected[0]+'\n')
 B=WS/'kprog-raw/atetframe159/gen'/key/'trusted_arm64.bpf.o'
 assert sha(B)=='f1d168750b16f4339db44582ca2209b7e5091f86d16852d748f888abd67994c0'
 ident={'diagnostic_only':True,'indexed_verdict_unchanged':True,'source_commit':'8d967d155b55839fbe226cba08e6d3f8aca956ee','verify_commit':'c65d03ba6587a59916d4e33853e8757c12664b10','request':key,'B_sha256':sha(B),'Image_sha256':sha(W/'Image'),'verify_b_sha256':sha(WS/'kprog-raw/verify-arm64-20261202/bin/verify-b'),'guest_memory':'16G','started_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())}
 (R/'identity.json').write_text(json.dumps(ident,indent=2)+'\n');post(R/'identity.json')
 a=['sudo','-n','docker','run','-i','--rm','--name','kprog-arm64-diagnostic-atetframe181','--device','/dev/kvm','-v',str(W)+':'+str(W)+':ro','-v',str(WS)+':'+str(WS)+':ro','-v',str(R)+':'+str(R),'kprog-qemu-arm64:24.04','qemu-system-aarch64','-M','virt','-accel','kvm','-cpu','host','-smp','2','-m','16G','-nographic','-monitor','none','-no-reboot','-kernel',str(W/'Image'),'-fsdev','local,id=rootfs,path='+str(W/'root')+',security_model=none,multidevs=remap,readonly=on','-device','virtio-9p-device,fsdev=rootfs,mount_tag=/dev/root','-fsdev','local,id=ws,path='+str(WS)+',security_model=none,multidevs=remap,readonly=on','-device','virtio-9p-device,fsdev=ws,mount_tag=ws','-fsdev','local,id=diag,path='+str(R)+',security_model=none,multidevs=remap','-device','virtio-9p-device,fsdev=diag,mount_tag=diag','-append','console=ttyAMA0 root=/dev/root rootfstype=9p rootflags=trans=virtio,version=9p2000.L,access=any ro init=/bin/sh loglevel=4 panic=30 oops=panic raid=noautodetect']
 log=R/'guest.log'
 with log.open('xb') as f:
  p=subprocess.Popen(a,stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT);(R/'guest.pid').write_text(str(p.pid))
  deadline=time.monotonic()+180
  while b'job control turned off' not in log.read_bytes():
   if p.poll() is not None:raise RuntimeError('boot exit '+str(p.returncode))
   if time.monotonic()>deadline:p.terminate();raise RuntimeError('boot timeout')
   time.sleep(1)
  cmd='mount -t proc proc /proc; mount -t sysfs sysfs /sys; mount -t tmpfs tmpfs /run; mount -t tmpfs tmpfs /tmp; mount -t tmpfs tmpfs /var/tmp; mount -t 9p -o trans=virtio,version=9p2000.L,access=any ws /workspaces; mkdir /tmp/diag; mount -t 9p -o trans=virtio,version=9p2000.L,access=any diag /tmp/diag; ulimit -l unlimited; insmod /artifacts/kinsn/bpf_arm64_native_lab.ko; export HOME=/root PYTHONDONTWRITEBYTECODE=1 ARCH=arm64 VERIFY_B=/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b LD_PRELOAD=/tmp/diag/state_log.so STATE_LOG_FILE=/tmp/diag/full-state.log; python3 -I /workspaces/repository/kprog/verify/verify_guest.py /tmp/diag/one.tsv /workspaces/kprog-raw/atetframe159/gen /tmp/diag/diagnostic 1 /workspaces/kprog-raw/verify-arm64-20261202/inner; echo DIAGNOSTIC_STATUS:$?; unset LD_PRELOAD; echo 1 > /proc/sys/kernel/sysrq; echo o > /proc/sysrq-trigger\n'
  p.stdin.write(cmd.encode());p.stdin.flush();rc=p.wait(timeout=900)
  if rc:raise RuntimeError('guest exit '+str(rc))
 assert 'DIAGNOSTIC_STATUS:0' in log.read_text(errors='replace')
 with (R/'full-state.log').open('rb') as f,gzip.open(R/'full-state.log.gz','wb',compresslevel=3) as g:shutil.copyfileobj(f,g)
 ident['log_bytes']=(R/'full-state.log').stat().st_size
 ident['finished_utc']=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())
 (R/'identity-final.json').write_text(json.dumps(ident,indent=2)+'\n')
 archive=R/'atetframe181-diagnostic-result.tar.gz'
 with tarfile.open(archive,'w:gz') as t:
  for f in [R/'full-state.log.gz',R/'identity-final.json',R/'guest.log',*(R/'diagnostic').iterdir()]:t.add(f,arcname=f.name,recursive=False)
 post(archive)
 (R/'done').write_text('uploaded\n');print('diagnostic uploaded',ident['log_bytes'],flush=True)
except Exception:
 (R/'failure.txt').write_text(traceback.format_exc())
 try:post(R/'failure.txt')
 except Exception:pass
 raise
