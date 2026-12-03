from pathlib import Path
import subprocess,time,tarfile,json,sys,hashlib,urllib.request,traceback
D=Path('/home/yunwei37/kprog-verify/acensus2/acensus21/extra');W=Path('/home/yunwei37/kprog-arm64');WS=D/'ws';WS.mkdir(exist_ok=True)
BASE='http://10.42.1.20:19264/'
def get(name):return urllib.request.urlopen(BASE+name,timeout=120).read()
def execute(phase):
 a=D/(phase+'-input.tar.gz');assert a.is_file()
 with tarfile.open(a) as t:
  for m in t.getmembers():
   if not m.isfile() or m.name.startswith('/') or '..' in Path(m.name).parts:raise ValueError(m.name)
   p=WS/m.name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(t.extractfile(m).read());p.chmod(m.mode)
 manifest=json.loads((WS/'kprog-raw/acensus2/acensus21/extra/input-identity.json').read_text())
 for name,h in manifest['files'].items():assert hashlib.sha256((WS/name).read_bytes()).hexdigest()==h,name
 logpath=D/(phase+'-guest.log')
 args=['sudo','-n','docker','run','-i','--rm','--name','kprog-arm64-verify-azcopy4','--device','/dev/kvm','-v',str(W)+':'+str(W)+':ro','-v',str(D)+':'+str(D),'kprog-qemu-arm64:24.04','qemu-system-aarch64','-M','virt','-accel','kvm','-cpu','host','-smp','2','-m','2G','-nographic','-monitor','none','-no-reboot','-kernel',str(W/'Image'),'-fsdev','local,id=rootfs,path='+str(W/'root')+',security_model=none,multidevs=remap,readonly=on','-device','virtio-9p-device,fsdev=rootfs,mount_tag=/dev/root','-fsdev','local,id=ws,path='+str(WS)+',security_model=none,multidevs=remap','-device','virtio-9p-device,fsdev=ws,mount_tag=ws','-append','console=ttyAMA0 root=/dev/root rootfstype=9p rootflags=trans=virtio,version=9p2000.L,access=any ro init=/bin/sh loglevel=4 panic=30 oops=panic raid=noautodetect']
 out='/workspaces/kprog-raw/acensus2/acensus21/extra/'+phase+'-verdicts'
 with logpath.open('wb') as log:
  p=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=log,stderr=subprocess.STDOUT)
  (D/'guest.pid').write_text(str(p.pid))
  while b'job control turned off' not in logpath.read_bytes():
   if p.poll() is not None:raise RuntimeError('guest boot '+str(p.returncode))
   time.sleep(1)
  cmd='mount -t proc proc /proc; mount -t sysfs sysfs /sys; mount -t tmpfs tmpfs /run; mount -t tmpfs tmpfs /tmp; mount -t tmpfs tmpfs /var/tmp; mount -t 9p -o trans=virtio,version=9p2000.L,access=any ws /workspaces; ulimit -l unlimited; insmod /artifacts/kinsn/bpf_arm64_native_lab.ko; export HOME=/root PYTHONDONTWRITEBYTECODE=1 ARCH=arm64 VERIFY_B=/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b; uname -r; python3 -I /workspaces/repository/kprog/verify/verify_guest.py /workspaces/kprog-raw/acensus2/acensus21/extra/'+phase+'.tsv /workspaces/kprog-raw/acensus2/gen '+out+' 2 /workspaces/kprog-raw/verify-arm64-20261202/inner; echo ALOOPEXIT_GUEST_STATUS:$?; echo 1 > /proc/sys/kernel/sysrq; echo o > /proc/sysrq-trigger\n'
  p.stdin.write(cmd.encode());p.stdin.flush();rc=p.wait()
  if rc:raise RuntimeError('guest exit '+str(rc))
 results=WS/'kprog-raw/acensus2/acensus21/extra'/(phase+'-verdicts')
 identity={'host':subprocess.check_output(['hostname']).decode().strip(),'image_sha256':hashlib.sha256((W/'Image').read_bytes()).hexdigest(),'native_link_sha256':hashlib.sha256((W/'root/usr/local/bin/native-link').read_bytes()).hexdigest(),'verification_tool_sha256':hashlib.sha256((WS/'repository/kprog/verify/verify_guest.py').read_bytes()).hexdigest(),'verify_b_sha256':hashlib.sha256((WS/'kprog-raw/verify-arm64-20261202/bin/verify-b').read_bytes()).hexdigest(),'input_archive_sha256':hashlib.sha256(a.read_bytes()).hexdigest(),'verified_members':len(manifest['files']),'phase':phase,'request_count':len((WS/'kprog-raw/acensus2/acensus21/extra'/(phase+'.tsv')).read_text().splitlines()),'verdict_count':len(list(results.glob('*.json')))}
 (D/(phase+'-spark-identity.json')).write_text(json.dumps(identity,indent=2))
 with tarfile.open(D/(phase+'-result.tar.gz'),'w:gz') as t:
  for v in sorted(results.iterdir()):t.add(v,arcname=v.name,recursive=False)
  t.add(logpath,arcname=logpath.name,recursive=False);t.add(D/(phase+'-spark-identity.json'),arcname=phase+'-spark-identity.json',recursive=False)
 if identity['verdict_count'] != identity['request_count']:raise RuntimeError('missing per-request verdicts')
 if 'ALOOPEXIT_GUEST_STATUS:0' not in logpath.read_text(errors='replace'):raise RuntimeError('guest verification incomplete')
 print(json.dumps(identity),flush=True)
execute('candidate')
(D/'complete').write_text('0\n')
