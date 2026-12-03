from pathlib import Path
import subprocess,time,tarfile,json,os
D=Path('/home/yunwei37/kprog-verify/atetcopy16');D.mkdir(exist_ok=True)
W=Path('/home/yunwei37/kprog-arm64');WS=Path('/home/yunwei37/kprog-verify/atetcopy16/ws')
root='/workspaces/kprog-raw/atetcopy/continuation16'
status=WS/'kprog-raw/atetcopy/continuation16/load.status'
assert not status.exists()
args=['sudo','-n','docker','run','-i','--rm','--name','kprog-arm64-verify-atetcopy16','--device','/dev/kvm','-v',str(W)+':'+str(W)+':ro','-v',str(WS)+':'+str(WS),'kprog-qemu-arm64:24.04','qemu-system-aarch64','-M','virt','-accel','kvm','-cpu','host','-smp','2','-m','2G','-nographic','-monitor','none','-no-reboot','-kernel',str(W/'Image'),'-fsdev','local,id=rootfs,path='+str(W/'root')+',security_model=none,multidevs=remap,readonly=on','-device','virtio-9p-device,fsdev=rootfs,mount_tag=/dev/root','-fsdev','local,id=ws,path='+str(WS)+',security_model=none,multidevs=remap','-device','virtio-9p-device,fsdev=ws,mount_tag=ws','-append','console=ttyAMA0 root=/dev/root rootfstype=9p rootflags=trans=virtio,version=9p2000.L,access=any ro init=/bin/sh loglevel=4 panic=30 oops=panic raid=noautodetect']
with (D/'guest.log').open('wb') as log:
 p=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=log,stderr=subprocess.STDOUT)
 (D/'client.pid').write_text(str(p.pid))
 while b'job control turned off' not in (D/'guest.log').read_bytes():
  if p.poll() is not None:raise RuntimeError('boot '+str(p.returncode))
  time.sleep(1)
 def send(cmd):p.stdin.write((cmd+'\n').encode());p.stdin.flush()
 send('mount -t proc proc /proc; mount -t sysfs sysfs /sys; mount -t tmpfs tmpfs /run; mount -t tmpfs tmpfs /tmp; mount -t tmpfs tmpfs /var/tmp; mount -t 9p -o trans=virtio,version=9p2000.L,access=any ws /workspaces; ulimit -l unlimited; insmod /artifacts/kinsn/bpf_arm64_native_lab.ko; export HOME=/root PYTHONDONTWRITEBYTECODE=1 ARCH=arm64 VERIFY_B=/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b')
 send('uname -r > '+root+'/guest-identity.txt; sha256sum /usr/local/bin/native-link /artifacts/kinsn/bpf_arm64_native_lab.ko >> '+root+'/guest-identity.txt; python3 -I /workspaces/repository/kprog/verify/verify_guest.py '+root+'/load-requests.tsv '+root+'/load-gen '+root+'/verdicts 2 /workspaces/kprog-raw/verify-arm64-20261202/inner; echo $? > '+root+'/load.status')
 while not status.exists():
  if p.poll() is not None:raise RuntimeError('load '+str(p.returncode))
  time.sleep(2)
 print('first batch completed',flush=True)
 send('echo 1 > /proc/sys/kernel/sysrq; echo o > /proc/sysrq-trigger')
 p.wait()

