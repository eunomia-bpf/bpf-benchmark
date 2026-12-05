from pathlib import Path
import subprocess,urllib.request,json,gzip,shutil,tarfile,time,hashlib
R=Path('/home/yunwei37/kprog-verify/aframe112');R.mkdir(parents=True,exist_ok=True)
BASE='http://10.42.1.21:19612/'
(R/'diagnose.py').write_bytes(urllib.request.urlopen(BASE+'diagnose.py').read())
(R/'state_log.c').write_bytes(urllib.request.urlopen(BASE+'state_log.c').read())
subprocess.run(['gcc','-shared','-fPIC','-O2',str(R/'state_log.c'),'-o',str(R/'state_log.so'),'-ldl'],check=True)
W=Path('/home/yunwei37/kprog-arm64');WS=R/'ws'
with urllib.request.urlopen(BASE+'batch-108.tar.gz') as f, (R/'batch-108.tar.gz').open('xb') as g:shutil.copyfileobj(f,g)
WS.mkdir()
with tarfile.open(R/'batch-108.tar.gz') as t:
 for m in t:
  assert m.isfile() and not m.name.startswith('/') and '..' not in Path(m.name).parts
  p=WS/m.name;p.parent.mkdir(parents=True,exist_ok=True)
  with t.extractfile(m) as f,p.open('xb') as g:shutil.copyfileobj(f,g)
  p.chmod(m.mode & 0o777)
assert hashlib.sha256((WS/'kprog-raw/aframe76/load/verify-guest.py').read_bytes()).hexdigest()=='5f2243a444c04d8624817d02b8d9ebf654d03d5c41fafe189857874c2f9601e7'
key='arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY'
rows=(WS/'kprog-raw/aframe76/load/batch-108.tsv').read_text().splitlines()
(R/'one.tsv').write_text('\n'.join(x for x in rows if key.rsplit("-",1)[-1] in x)+'\n')
a=['sudo','-n','docker','run','-i','--rm','--name','kprog-arm64-verify-aframe112','--device','/dev/kvm','-v',str(W)+':'+str(W)+':ro','-v',str(WS)+':'+str(WS)+':ro','-v',str(R)+':'+str(R),'kprog-qemu-arm64:24.04','qemu-system-aarch64','-M','virt','-accel','kvm','-cpu','host','-smp','2','-m','4G','-nographic','-monitor','none','-no-reboot','-kernel',str(W/'Image'),'-fsdev','local,id=rootfs,path='+str(W/'root')+',security_model=none,multidevs=remap,readonly=on','-device','virtio-9p-device,fsdev=rootfs,mount_tag=/dev/root','-fsdev','local,id=ws,path='+str(WS)+',security_model=none,multidevs=remap,readonly=on','-device','virtio-9p-device,fsdev=ws,mount_tag=ws','-fsdev','local,id=diag,path='+str(R)+',security_model=none,multidevs=remap','-device','virtio-9p-device,fsdev=diag,mount_tag=diag','-append','console=ttyAMA0 root=/dev/root rootfstype=9p rootflags=trans=virtio,version=9p2000.L,access=any ro init=/bin/sh loglevel=4 panic=30 oops=panic raid=noautodetect']
obj=WS/'kprog-raw/aframe76/load/gen-batch-108'/key/'trusted_arm64.bpf.o'
assert hashlib.sha256(obj.read_bytes()).hexdigest()=='8f019fe14539db449a8d79043df8ddda917eee92d51847101ad4fc3c0c425464'
log=R/'guest.log'
with log.open('xb') as f:
 p=subprocess.Popen(a,stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT);(R/'guest.pid').write_text(str(p.pid))
 while b'job control turned off' not in log.read_bytes():
  if p.poll() is not None:raise RuntimeError('boot exit '+str(p.returncode))
  time.sleep(1)
 cmd='mount -t proc proc /proc; mount -t sysfs sysfs /sys; mount -t tmpfs tmpfs /run; mount -t tmpfs tmpfs /tmp; mount -t tmpfs tmpfs /var/tmp; mount -t 9p -o trans=virtio,version=9p2000.L,access=any ws /workspaces; mkdir /tmp/diag; mount -t 9p -o trans=virtio,version=9p2000.L,access=any diag /tmp/diag; ulimit -l unlimited; insmod /artifacts/kinsn/bpf_arm64_native_lab.ko; export HOME=/root PYTHONDONTWRITEBYTECODE=1 ARCH=arm64 VERIFY_B=/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b LD_PRELOAD=/tmp/diag/state_log.so STATE_LOG_FILE=/tmp/diag/full-state.log; python3 -I /workspaces/kprog-raw/aframe76/load/verify-guest.py /tmp/diag/one.tsv /workspaces/kprog-raw/aframe76/load/gen-batch-108 /tmp/diag/diagnostic 1 /workspaces/kprog-raw/verify-arm64-20261202/inner; echo DIAGNOSTIC_STATUS:$?; unset LD_PRELOAD; echo 1 > /proc/sys/kernel/sysrq; echo o > /proc/sysrq-trigger\n'
 p.stdin.write(cmd.encode());p.stdin.flush();rc=p.wait()
 if rc:raise RuntimeError('guest exit '+str(rc))
assert 'DIAGNOSTIC_STATUS:0' in log.read_text(errors='replace')
with (R/'full-state.log').open('rb') as f,gzip.open(R/'full-state.log.gz','wb',compresslevel=3) as g:shutil.copyfileobj(f,g)
identity={'diagnostic':True,'indexed_verdict_unchanged':True,'source_commit':'4ca33db0a51a6c3c7b63a82c4f3b9b15dad24dab','request':key,'log_level':6,'capacity':1073741823,'Image_sha256':hashlib.sha256((W/'Image').read_bytes()).hexdigest(),'verify_b_sha256':hashlib.sha256((WS/'kprog-raw/verify-arm64-20261202/bin/verify-b').read_bytes()).hexdigest(),'retained_B_sha256':'8f019fe14539db449a8d79043df8ddda917eee92d51847101ad4fc3c0c425464','verification_script_sha256':hashlib.sha256((WS/'kprog-raw/aframe76/load/verify-guest.py').read_bytes()).hexdigest(),'log_bytes':(R/'full-state.log').stat().st_size}
(R/'identity.json').write_text(json.dumps(identity,indent=2)+'\n')
archive=R/'aframe112-diagnostic-result.tar.gz'
with tarfile.open(archive,'w:gz') as t:
 for f in [R/'full-state.log.gz',R/'identity.json',R/'guest.log',*(R/'diagnostic').iterdir()]:t.add(f,arcname=f.name,recursive=False)
with archive.open('rb') as f:
 req=urllib.request.Request(BASE+archive.name,data=f.read(),method='POST');assert urllib.request.urlopen(req,timeout=300).status==200
(R/'done').write_text('uploaded\n')
print('diagnostic uploaded',identity['log_bytes'],flush=True)

(R/'full-state.log').unlink()
