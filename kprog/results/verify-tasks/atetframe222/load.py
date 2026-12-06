from pathlib import Path
import subprocess,time,tarfile,json,hashlib,urllib.request,gzip,shutil,traceback
D=Path('/home/yunwei37/kprog-verify/atetframe222');D.mkdir(parents=True,exist_ok=True)
W=Path('/home/yunwei37/kprog-arm64');WS=D/'ws';WS.mkdir(exist_ok=True)
BASE='http://10.42.1.21:20222/'
P='kprog-raw/atetframe222'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def download(n,p):
 with urllib.request.urlopen(BASE+n,timeout=300) as r,p.open('xb') as f:shutil.copyfileobj(r,f)
def run():
 archive=D/'baseline-input.tar.gz';download(archive.name,archive)
 with tarfile.open(archive) as t:
  for m in t:
   assert m.isfile() and not m.name.startswith('/') and '..' not in Path(m.name).parts
   p=WS/m.name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(t.extractfile(m).read());p.chmod(m.mode)
 manifest=json.loads((WS/'kprog-raw/atetframe210/atetframe210-001-identity.json').read_text())
 for n,h in manifest['files'].items():assert sha(WS/n)==h,n
 local=WS/P;local.mkdir(parents=True,exist_ok=True)
 for n in ['state_log.c','guest-capture.sh','count-trace.py']:download(n,local/n)
 subprocess.run(['gcc','-shared','-fPIC','-O2',str(local/'state_log.c'),'-o',str(local/'state_log.so'),'-ldl'],stdin=subprocess.DEVNULL,check=True)
 logpath=D/'diagnostic-guest.log'
 args=['sudo','-n','docker','run','-i','--rm','--name','kprog-arm64-diagnostic-atetframe222','--device','/dev/kvm','-v',str(W)+':'+str(W)+':ro','-v',str(D)+':'+str(D),'kprog-qemu-arm64:24.04','qemu-system-aarch64','-M','virt','-accel','kvm','-cpu','host','-smp','2','-m','16G','-nographic','-monitor','none','-no-reboot','-kernel',str(W/'Image'),'-fsdev','local,id=rootfs,path='+str(W/'root')+',security_model=none,multidevs=remap,readonly=on','-device','virtio-9p-device,fsdev=rootfs,mount_tag=/dev/root','-fsdev','local,id=ws,path='+str(WS)+',security_model=none,multidevs=remap','-device','virtio-9p-device,fsdev=ws,mount_tag=ws','-append','console=ttyAMA0 root=/dev/root rootfstype=9p rootflags=trans=virtio,version=9p2000.L,access=any ro init=/bin/sh loglevel=4 panic=30 oops=panic raid=noautodetect']
 with logpath.open('xb') as log:
  p=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=log,stderr=subprocess.STDOUT);(D/'guest.pid').write_text(str(p.pid))
  deadline=time.time()+180
  while b'job control turned off' not in logpath.read_bytes():
   if p.poll() is not None:raise RuntimeError('guest boot '+str(p.returncode))
   if time.time()>deadline:raise RuntimeError('guest boot deadline')
   time.sleep(1)
  cmd='mount -t proc proc /proc; mount -t sysfs sysfs /sys; mount -t tmpfs tmpfs /run; mount -t tmpfs tmpfs /tmp; mount -t tmpfs tmpfs /var/tmp; mount -t 9p -o trans=virtio,version=9p2000.L,access=any ws /workspaces; ulimit -l unlimited; insmod /artifacts/kinsn/bpf_arm64_native_lab.ko; bash /workspaces/'+P+'/guest-capture.sh; echo ATETFRAME222_SCRIPT_STATUS:$?; echo 1 > /proc/sys/kernel/sysrq; echo o > /proc/sysrq-trigger\n'
  p.stdin.write(cmd.encode());p.stdin.flush();rc=p.wait()
  assert rc==0,'guest exit '+str(rc)
 results=local/'diagnostic';results.mkdir(exist_ok=True)
 for n in ['full-state.log','kallsyms.txt','instruction-counters.txt']:
  f=results/n
  if f.exists():
   with f.open('rb') as src,gzip.open(str(f)+'.gz','wb',compresslevel=3) as z:shutil.copyfileobj(src,z)
   f.unlink()
 obj=WS/'kprog-raw/atetframe210/gen/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA/trusted_arm64.bpf.o'
 identity=dict(diagnostic_only=True,source_commit='e15887d196cd9c13a3fbf73867784e1094d76e8d',object_sha256=sha(obj),image_sha256=sha(W/'Image'),input_archive_sha256=sha(archive),verify_guest_sha256=sha(WS/'repository/kprog/verify/verify_guest.py'),files={v.name:sha(v) for v in results.iterdir() if v.is_file()},script_status_zero='ATETFRAME222_SCRIPT_STATUS:0' in logpath.read_text(errors='replace'))
 (D/'identity.json').write_text(json.dumps(identity,indent=2)+'\n')
 output=D/'atetframe222-001-result.tar.gz'
 with tarfile.open(output,'w:gz') as t:
  for v in sorted(results.iterdir()):t.add(v,arcname=v.name,recursive=False)
  t.add(logpath,arcname=logpath.name);t.add(D/'identity.json',arcname='identity.json')
 with output.open('rb') as f:
  request=urllib.request.Request(BASE+output.name,data=f.read(),method='POST')
  with urllib.request.urlopen(request,timeout=300) as response:assert response.status==200
 (D/'worker.done').write_text('complete\n')
 print('Diagnostic archive uploaded; counter setup',identity['script_status_zero'],flush=True)
try:run()
except Exception:
 (D/'worker.error').write_text(traceback.format_exc());raise
