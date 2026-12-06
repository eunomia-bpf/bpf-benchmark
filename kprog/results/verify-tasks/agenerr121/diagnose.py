from pathlib import Path
import subprocess,urllib.request,json,gzip,shutil,tarfile,time,hashlib
R=Path('/home/yunwei37/kprog-verify/agenerr121');R.mkdir(parents=True,exist_ok=True)
BASE='http://10.42.1.20:38811/'
(R/'diagnose.py').write_bytes(urllib.request.urlopen(BASE+'diagnose.py').read())
(R/'analyze.py').write_bytes(urllib.request.urlopen(BASE+'analyze.py').read())
(R/'state_log.c').write_bytes(urllib.request.urlopen(BASE+'state_log.c').read())
subprocess.run(['gcc','-shared','-fPIC','-O2',str(R/'state_log.c'),'-o',str(R/'state_log.so'),'-ldl'],check=True)
W=Path('/home/yunwei37/kprog-arm64');WS=Path('/home/yunwei37/kprog-verify/agenerr120/ws')
key='arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz'
rows=(WS/'kprog-raw/agenerr120/agenerr120-000.tsv').read_text().splitlines()
(R/'one.tsv').write_text('\n'.join(x for x in rows if key.rsplit("-",1)[-1] in x)+'\n')
a=['sudo','-n','docker','run','-i','--rm','--name','kprog-arm64-verify-agenerr121','--device','/dev/kvm','-v',str(W)+':'+str(W)+':ro','-v',str(WS)+':'+str(WS)+':ro','-v',str(R)+':'+str(R),'kprog-qemu-arm64:24.04','qemu-system-aarch64','-M','virt','-accel','kvm','-cpu','host','-smp','2','-m','16G','-nographic','-monitor','none','-no-reboot','-kernel',str(W/'Image'),'-fsdev','local,id=rootfs,path='+str(W/'root')+',security_model=none,multidevs=remap,readonly=on','-device','virtio-9p-device,fsdev=rootfs,mount_tag=/dev/root','-fsdev','local,id=ws,path='+str(WS)+',security_model=none,multidevs=remap,readonly=on','-device','virtio-9p-device,fsdev=ws,mount_tag=ws','-fsdev','local,id=diag,path='+str(R)+',security_model=none,multidevs=remap','-device','virtio-9p-device,fsdev=diag,mount_tag=diag','-append','console=ttyAMA0 root=/dev/root rootfstype=9p rootflags=trans=virtio,version=9p2000.L,access=any ro init=/bin/sh loglevel=4 panic=30 oops=panic raid=noautodetect']
assert hashlib.sha256((WS/'kprog-raw/agenerr120/candidate'/key/'trusted_arm64.bpf.o').read_bytes()).hexdigest()=='e9ed73f44b5d131bbbbadacb1eb8c969e4d33a77ce4d63f03ed1d5f973863871'
assert hashlib.sha256((W/'Image').read_bytes()).hexdigest()=='0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265'
log=R/'guest.log'
with log.open('xb') as f:
 p=subprocess.Popen(a,stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT);(R/'guest.pid').write_text(str(p.pid))
 while b'job control turned off' not in log.read_bytes():
  if p.poll() is not None:raise RuntimeError('boot exit '+str(p.returncode))
  time.sleep(1)
 cmd='mount -t proc proc /proc; mount -t sysfs sysfs /sys; mount -t tmpfs tmpfs /run; mount -t tmpfs tmpfs /tmp; mount -t tmpfs tmpfs /var/tmp; mount -t 9p -o trans=virtio,version=9p2000.L,access=any ws /workspaces; mkdir /tmp/diag; mount -t 9p -o trans=virtio,version=9p2000.L,access=any diag /tmp/diag; ulimit -l unlimited; insmod /artifacts/kinsn/bpf_arm64_native_lab.ko; export HOME=/root PYTHONDONTWRITEBYTECODE=1 ARCH=arm64 VERIFY_B=/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b LD_PRELOAD=/tmp/diag/state_log.so STATE_LOG_FILE=/tmp/diag/full-state.log; python3 -I /workspaces/repository/kprog/verify/verify_guest.py /tmp/diag/one.tsv /workspaces/kprog-raw/agenerr120/candidate /tmp/diag/diagnostic 1 /workspaces/kprog-raw/verify-arm64-20261202/inner; echo DIAGNOSTIC_STATUS:$?; unset LD_PRELOAD; echo 1 > /proc/sys/kernel/sysrq; echo o > /proc/sysrq-trigger\n'
 p.stdin.write(cmd.encode());p.stdin.flush();rc=p.wait()
 if rc:raise RuntimeError('guest exit '+str(rc))
assert 'DIAGNOSTIC_STATUS:0' in log.read_text(errors='replace')
with (R/'full-state.log').open('rb') as f,gzip.open(R/'full-state.log.gz','wb',compresslevel=3) as g:shutil.copyfileobj(f,g)
identity={'diagnostic':True,'indexed_verdict_unchanged':True,'source_commit':'5a67c1f398906cf199b988526b59f1ca42eabcc8','request':key,'B_sha256':'e9ed73f44b5d131bbbbadacb1eb8c969e4d33a77ce4d63f03ed1d5f973863871','log_level':6,'capacity':1073741823,'Image_sha256':hashlib.sha256((W/'Image').read_bytes()).hexdigest(),'verify_b_sha256':hashlib.sha256((WS/'kprog-raw/verify-arm64-20261202/bin/verify-b').read_bytes()).hexdigest(),'log_bytes':(R/'full-state.log').stat().st_size}
(R/'identity.json').write_text(json.dumps(identity,indent=2)+'\n')
subprocess.run(['python3',str(R/'analyze.py')],check=True)
(R/'full-state.log').unlink()
archive=R/'agenerr121-diagnostic-result.tar.gz'
with tarfile.open(archive,'w:gz') as t:
 for f in [R/'full-state.log.gz',R/'identity.json',R/'guest.log',R/'histogram.json',*(R/'diagnostic').iterdir()]:t.add(f,arcname=f.name,recursive=False)
with archive.open('rb') as f:
 req=urllib.request.Request(BASE+archive.name,data=f.read(),method='POST');assert urllib.request.urlopen(req,timeout=300).status==200
(R/'done').write_text('uploaded\n')
print('diagnostic uploaded',identity['log_bytes'],flush=True)
