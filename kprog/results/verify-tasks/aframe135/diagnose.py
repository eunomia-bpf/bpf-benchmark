EXPECTED_SHA='4d616d1c1c1337c982c703f448c518a78251ec1db41d77a8b2f07983830ff14b'
from pathlib import Path
import subprocess,urllib.request,json,gzip,shutil,tarfile,time,hashlib
R=Path('/home/yunwei37/kprog-verify/aframe135-capture');R.mkdir(parents=True,exist_ok=True)
BASE='http://10.42.1.21:19735/'
W=Path('/home/yunwei37/kprog-arm64');WS=Path('/home/yunwei37/kprog-verify/aframe135-capture/ws')
key='arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY'
rows=(WS/'kprog-raw/aframe76/load/batch-134.tsv').read_text().splitlines()
(R/'one.tsv').write_text('\n'.join(x for x in rows if key.rsplit("-",1)[-1] in x)+'\n')
a=['sudo','-n','docker','run','-i','--rm','--name','kprog-arm64-verify-aframe135','--device','/dev/kvm','-v',str(W)+':'+str(W)+':ro','-v',str(WS)+':'+str(WS)+':ro','-v',str(R)+':'+str(R),'kprog-qemu-arm64:24.04','qemu-system-aarch64','-M','virt','-accel','kvm','-cpu','host','-smp','2','-m','4G','-nographic','-monitor','none','-no-reboot','-kernel',str(W/'Image'),'-fsdev','local,id=rootfs,path='+str(W/'root')+',security_model=none,multidevs=remap,readonly=on','-device','virtio-9p-device,fsdev=rootfs,mount_tag=/dev/root','-fsdev','local,id=ws,path='+str(WS)+',security_model=none,multidevs=remap,readonly=on','-device','virtio-9p-device,fsdev=ws,mount_tag=ws','-fsdev','local,id=diag,path='+str(R)+',security_model=none,multidevs=remap','-device','virtio-9p-device,fsdev=diag,mount_tag=diag','-append','console=ttyAMA0 root=/dev/root rootfstype=9p rootflags=trans=virtio,version=9p2000.L,access=any ro init=/bin/sh loglevel=4 panic=30 oops=panic raid=noautodetect']
obj=WS/'kprog-raw/aframe76/load/gen-batch-134'/key/'trusted_arm64.bpf.o'
assert hashlib.sha256(obj.read_bytes()).hexdigest()==EXPECTED_SHA
subprocess.run(['chmod','+x',str(WS/'kprog-raw/verify-arm64-20261202/bin/verify-b')],check=True,stdin=subprocess.DEVNULL)
subprocess.run(['gcc','-shared','-fPIC','-O2',str(R/'state_log.c'),'-o',str(R/'state_log.so'),'-ldl'],check=True,stdin=subprocess.DEVNULL)
log=R/'guest.log'
with log.open('xb') as f:
 p=subprocess.Popen(a,stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT);(R/'guest.pid').write_text(str(p.pid))
 while b'job control turned off' not in log.read_bytes():
  if p.poll() is not None:raise RuntimeError('boot exit '+str(p.returncode))
  time.sleep(1)
 cmd='mount -t proc proc /proc; mount -t sysfs sysfs /sys; mount -t tmpfs tmpfs /run; mount -t tmpfs tmpfs /tmp; mount -t tmpfs tmpfs /var/tmp; mount -t 9p -o trans=virtio,version=9p2000.L,access=any ws /workspaces; mkdir /tmp/diag; mount -t 9p -o trans=virtio,version=9p2000.L,access=any diag /tmp/diag; ulimit -l unlimited; insmod /artifacts/kinsn/bpf_arm64_native_lab.ko; export HOME=/root PYTHONDONTWRITEBYTECODE=1 ARCH=arm64 LD_PRELOAD=/tmp/diag/state_log.so STATE_LOG_FILE=/tmp/diag/full-state.log VERIFY_B=/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b; python3 -I /workspaces/kprog-raw/aframe76/load/verify-guest.py /tmp/diag/one.tsv /workspaces/kprog-raw/aframe76/load/gen-batch-134 /tmp/diag/diagnostic 1 /workspaces/kprog-raw/verify-arm64-20261202/inner; echo LOAD_STATUS:$?; unset LD_PRELOAD; echo 1 > /proc/sys/kernel/sysrq; echo o > /proc/sysrq-trigger\n'
 p.stdin.write(cmd.encode());p.stdin.flush();rc=p.wait()
 if rc:raise RuntimeError('guest exit '+str(rc))
assert 'LOAD_STATUS:0' in log.read_text(errors='replace')
with (R/'full-state.log').open('rb') as f,gzip.open(R/'full-state.log.gz','wb',compresslevel=3) as g:shutil.copyfileobj(f,g)
identity={'diagnostic':True,'indexed_verdict_unchanged':True,'log_level':6,'log_bytes':(R/'full-state.log').stat().st_size,'source_commit':'c3553ab38683dfb328a77fff09b16fc93d55c50a','B_sha256':hashlib.sha256(obj.read_bytes()).hexdigest(),'Image_sha256':hashlib.sha256((W/'Image').read_bytes()).hexdigest(),'verify_b_sha256':hashlib.sha256((WS/'kprog-raw/verify-arm64-20261202/bin/verify-b').read_bytes()).hexdigest()}
(R/'identity.json').write_text(json.dumps(identity,indent=2)+'\n')
archive=R/'aframe135-diagnostic-result.tar.gz'
with tarfile.open(archive,'w:gz') as t:
 for f in [R/'full-state.log.gz',R/'identity.json',R/'guest.log',*(R/'diagnostic').iterdir()]:t.add(f,arcname=f.name,recursive=False)
with archive.open('rb') as f:
 req=urllib.request.Request(BASE+archive.name,data=f.read(),method='POST');assert urllib.request.urlopen(req,timeout=300).status==200
(R/'done').write_text('uploaded\n')
print('load result uploaded',flush=True)
