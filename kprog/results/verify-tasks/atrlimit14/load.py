import pathlib,subprocess,time,tarfile,sys,json,hashlib
D=pathlib.Path('/home/yunwei37/kprog-verify/atrlimit14');W=pathlib.Path('/home/yunwei37/kprog-arm64');WS=D/'ws'
phase,gen=sys.argv[1:3]
logpath=D/(phase+'-guest.log')
identity=dict(host=subprocess.check_output(['hostname'],text=True).strip(),kernel_sha256=hashlib.sha256((W/'Image').read_bytes()).hexdigest(),verify_b_sha256=hashlib.sha256((WS/'kprog-raw/verify-arm64-20261202/bin/verify-b').read_bytes()).hexdigest(),verify_guest_sha256=hashlib.sha256((WS/'repository/kprog/verify/verify_guest.py').read_bytes()).hexdigest())
(D/(phase+'-identity.json')).write_text(json.dumps(identity,indent=2))
args=['sudo','-n','docker','run','-i','--rm','--name','kprog-arm64-verify-atrlimit14','--device','/dev/kvm','-v',str(W)+':'+str(W)+':ro','-v',str(D)+':'+str(D),'kprog-qemu-arm64:24.04','qemu-system-aarch64','-M','virt','-accel','kvm','-cpu','host','-smp','2','-m','2G','-nographic','-monitor','none','-no-reboot','-kernel',str(W/'Image'),'-fsdev','local,id=rootfs,path='+str(W/'root')+',security_model=none,multidevs=remap,readonly=on','-device','virtio-9p-device,fsdev=rootfs,mount_tag=/dev/root','-fsdev','local,id=ws,path='+str(WS)+',security_model=none,multidevs=remap','-device','virtio-9p-device,fsdev=ws,mount_tag=ws','-append','console=ttyAMA0 root=/dev/root rootfstype=9p rootflags=trans=virtio,version=9p2000.L,access=any ro init=/bin/sh loglevel=4 panic=30 oops=panic raid=noautodetect']
with logpath.open('wb') as log:
 p=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=log,stderr=subprocess.STDOUT)
 while b'job control turned off' not in logpath.read_bytes():
  if p.poll() is not None:raise RuntimeError('guest boot '+str(p.returncode))
  time.sleep(1)
 out='/workspaces/kprog-raw/atrlimit14/'+phase+'-verdicts'
 cmd='mount -t proc proc /proc; mount -t sysfs sysfs /sys; mount -t tmpfs tmpfs /run; mount -t tmpfs tmpfs /tmp; mount -t tmpfs tmpfs /var/tmp; mount -t 9p -o trans=virtio,version=9p2000.L,access=any ws /workspaces; ulimit -l unlimited; insmod /artifacts/kinsn/bpf_arm64_native_lab.ko; export HOME=/root PYTHONDONTWRITEBYTECODE=1 ARCH=arm64 VERIFY_B=/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b; uname -r; python3 -I /workspaces/repository/kprog/verify/verify_guest.py /workspaces/kprog-raw/atrlimit14/'+phase+'.tsv /workspaces/kprog-raw/atrlimit14/'+gen+' '+out+' 2 /workspaces/kprog-raw/verify-arm64-20261202/inner; echo ATRLIMIT_GUEST_STATUS:$?; echo 1 > /proc/sys/kernel/sysrq; echo o > /proc/sysrq-trigger\n'
 p.stdin.write(cmd.encode());p.stdin.flush();rc=p.wait()
 if rc:raise RuntimeError('guest exit '+str(rc))
results=WS/'kprog-raw/atrlimit14'/(phase+'-verdicts')
with tarfile.open(D/(phase+'-result.tar.gz'),'w:gz') as t:
 for f in sorted(results.iterdir()):t.add(f,arcname=f.name,recursive=False)
 t.add(logpath,arcname=logpath.name,recursive=False)
 t.add(D/(phase+'-identity.json'),arcname=phase+'-identity.json',recursive=False)
for f in sorted(results.glob('*.json')):print(f.read_text(),flush=True)
print('DONE',phase,flush=True)
