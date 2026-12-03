from pathlib import Path
import subprocess,time,tarfile,json,hashlib
D=Path('/home/yunwei37/kprog-verify/abblabels');W=Path('/home/yunwei37/kprog-arm64');WS=D/'ws';WS.mkdir(exist_ok=True)
with tarfile.open(D/'input.tar.gz') as t:
 for m in t.getmembers():
  if not m.isfile() or m.name.startswith('/') or '..' in Path(m.name).parts:raise ValueError(m.name)
  f=WS/m.name;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(t.extractfile(m).read());f.chmod(m.mode)
logpath=D/'guest.log'
args=['sudo','-n','docker','run','-i','--rm','--name','kprog-arm64-verify-abblabels','--device','/dev/kvm','-v',str(W)+':'+str(W)+':ro','-v',str(D)+':'+str(D),'kprog-qemu-arm64:24.04','qemu-system-aarch64','-M','virt','-accel','kvm','-cpu','host','-smp','2','-m','2G','-nographic','-monitor','none','-no-reboot','-kernel',str(W/'Image'),'-fsdev','local,id=rootfs,path='+str(W/'root')+',security_model=none,multidevs=remap,readonly=on','-device','virtio-9p-device,fsdev=rootfs,mount_tag=/dev/root','-fsdev','local,id=ws,path='+str(WS)+',security_model=none,multidevs=remap','-device','virtio-9p-device,fsdev=ws,mount_tag=ws','-append','console=ttyAMA0 root=/dev/root rootfstype=9p rootflags=trans=virtio,version=9p2000.L,access=any ro init=/bin/sh loglevel=4 panic=30 oops=panic raid=noautodetect']
with logpath.open('wb') as log:
 p=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=log,stderr=subprocess.STDOUT)
 (D/'guest.pid').write_text(str(p.pid))
 while b'job control turned off' not in logpath.read_bytes():
  if p.poll() is not None:raise RuntimeError('boot '+str(p.returncode))
  time.sleep(1)
 cmd='mount -t proc proc /proc; mount -t sysfs sysfs /sys; mount -t tmpfs tmpfs /run; mount -t tmpfs tmpfs /tmp; mount -t tmpfs tmpfs /var/tmp; mount -t 9p -o trans=virtio,version=9p2000.L,access=any ws /workspaces; ulimit -l unlimited; insmod /artifacts/kinsn/bpf_arm64_native_lab.ko; export HOME=/root PYTHONDONTWRITEBYTECODE=1 ARCH=arm64 VERIFY_B=/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b; uname -r; python3 -I /workspaces/repository/kprog/verify/verify_guest.py /workspaces/kprog-raw/abblabels/requests.tsv /workspaces/kprog-raw/amircrash/gen-candidate4 /workspaces/kprog-raw/abblabels/verdicts 2 /workspaces/kprog-raw/verify-arm64-20261202/inner < /dev/null; echo ABBLABELS_GUEST_STATUS:$?; echo 1 > /proc/sys/kernel/sysrq; echo o > /proc/sysrq-trigger\n'
 p.stdin.write(cmd.encode());p.stdin.flush();rc=p.wait()
 if rc:raise RuntimeError('guest exit '+str(rc))
if 'ABBLABELS_GUEST_STATUS:0' not in logpath.read_text(errors='replace'):raise RuntimeError('guest verification incomplete')
verdicts=WS/'kprog-raw/abblabels/verdicts'
identity={'host':subprocess.check_output(['hostname']).decode().strip(),'image_sha256':hashlib.sha256((W/'Image').read_bytes()).hexdigest(),'native_link_sha256':hashlib.sha256((W/'root/usr/local/bin/native-link').read_bytes()).hexdigest(),'input_sha256':hashlib.sha256((D/'input.tar.gz').read_bytes()).hexdigest(),'verdict_count':len(list(verdicts.glob('*.json')))}
(D/'spark-identity.json').write_text(json.dumps(identity,indent=2)+'\n')
with tarfile.open(D/'result.tar.gz','w:gz') as t:
 for f in sorted(verdicts.iterdir()):t.add(f,arcname=f.name,recursive=False)
 for f in [logpath,D/'spark-identity.json']:t.add(f,arcname=f.name,recursive=False)
print(json.dumps(identity),flush=True)
for f in sorted(verdicts.glob('*.json')):print(f.read_text(),flush=True)

