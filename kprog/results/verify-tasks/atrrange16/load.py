import pathlib,subprocess,time,tarfile,sys
D=pathlib.Path('/home/yunwei37/kprog-verify/atrrange16');W=pathlib.Path('/home/yunwei37/kprog-arm64')
phase,gen=sys.argv[1:3];WS=D/'ws';WS.mkdir(exist_ok=True)
name='atrrange16-'+phase;a=D/(name+'-input.tar.gz')
with tarfile.open(a) as t:
 for m in t.getmembers():
  if not m.isfile() or m.name.startswith('/') or '..' in pathlib.PurePosixPath(m.name).parts:raise ValueError(m.name)
  p=WS/m.name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(t.extractfile(m).read());p.chmod(m.mode)
logpath=D/(name+'-guest.log')
args=['sudo','-n','docker','run','-i','--rm','--name','kprog-arm64-verify-atrrange16','--device','/dev/kvm','-v',str(W)+':'+str(W)+':ro','-v',str(D)+':'+str(D),'kprog-qemu-arm64:24.04','qemu-system-aarch64','-M','virt','-accel','kvm','-cpu','host','-smp','2','-m','2G','-nographic','-monitor','none','-no-reboot','-kernel',str(W/'Image'),'-fsdev','local,id=rootfs,path='+str(W/'root')+',security_model=none,multidevs=remap,readonly=on','-device','virtio-9p-device,fsdev=rootfs,mount_tag=/dev/root','-fsdev','local,id=ws,path='+str(WS)+',security_model=none,multidevs=remap','-device','virtio-9p-device,fsdev=ws,mount_tag=ws','-append','console=ttyAMA0 root=/dev/root rootfstype=9p rootflags=trans=virtio,version=9p2000.L,access=any ro init=/bin/sh loglevel=4 panic=30 oops=panic raid=noautodetect']
with logpath.open('wb') as log:
 p=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=log,stderr=subprocess.STDOUT)
 while b'job control turned off' not in logpath.read_bytes():
  if p.poll() is not None:raise RuntimeError('guest boot '+str(p.returncode))
  time.sleep(1)
 root='/workspaces/kprog-raw/atrrange16/'
 cmd='mount -t proc proc /proc; mount -t sysfs sysfs /sys; mount -t tmpfs tmpfs /run; mount -t tmpfs tmpfs /tmp; mount -t tmpfs tmpfs /var/tmp; mount -t 9p -o trans=virtio,version=9p2000.L,access=any ws /workspaces; ulimit -l unlimited; insmod /artifacts/kinsn/bpf_arm64_native_lab.ko; export HOME=/root PYTHONDONTWRITEBYTECODE=1 ARCH=arm64 VERIFY_B=/workspaces/kprog-raw/atrrange/bin/verify-b; uname -r; sha256sum /usr/local/bin/native-link /artifacts/kinsn/bpf_arm64_native_lab.ko; python3 -I '+root+'verify_guest.py '+root+phase+'.tsv '+root+gen+' '+root+phase+'-verdicts 2 /workspaces/kprog-raw/verify-arm64-20261202/inner; echo ATRRANGE4_GUEST_STATUS:$?; echo 1 > /proc/sys/kernel/sysrq; echo o > /proc/sysrq-trigger\n'
 p.stdin.write(cmd.encode());p.stdin.flush();rc=p.wait()
 if rc:raise RuntimeError('guest exit '+str(rc))
results=WS/'kprog-raw/atrrange16'/(phase+'-verdicts')
archive=D/(name+'-result.tar.gz')
with tarfile.open(archive,'w:gz') as t:
 for p in sorted(results.iterdir()):t.add(p,arcname=p.name,recursive=False)
 t.add(logpath,arcname=logpath.name,recursive=False)
print('DONE',phase,flush=True)
