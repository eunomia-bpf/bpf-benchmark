from pathlib import Path
import subprocess,time,tarfile,json,sys,hashlib,urllib.request,traceback
D=Path('/home/yunwei37/kprog-verify/atetframe94');D.mkdir(parents=True,exist_ok=True);W=Path('/home/yunwei37/kprog-arm64');WS=D/'ws';WS.mkdir(exist_ok=True);(WS/'kprog-raw/atetframe94').mkdir(parents=True,exist_ok=True);BASE='http://10.42.1.21:19794/';HOST=int(sys.argv[1]);PREFIX='kprog-raw/atetframe86/recovery88'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def get(n):return urllib.request.urlopen(BASE+n,timeout=300).read()
def execute(job):
 phase=job['phase'];a=D/(phase+'-input.tar.gz')
 if not a.exists():a.write_bytes(get(a.name))
 with tarfile.open(a) as t:
  for m in t.getmembers():
   assert m.isfile() and not m.name.startswith('/') and '..' not in Path(m.name).parts,m.name
   p=WS/m.name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(t.extractfile(m).read());p.chmod(m.mode)
 (D/'state_log.c').write_bytes(get('state_log.c'));subprocess.run(['gcc','-shared','-fPIC','-O2',str(D/'state_log.c'),'-o',str(WS/'kprog-raw/atetframe94/state_log.so'),'-ldl'],check=True)
 manifest=json.loads((WS/PREFIX/(phase+'-identity.json')).read_text())
 assert sha(W/'Image')=='0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265', 'target image identity'
 for name,h in manifest['files'].items():assert sha(WS/name)==h,name
 logpath=D/(phase+'-guest.log');out='/workspaces/'+PREFIX+'/atetframe94-001-verdicts'
 args=['sudo','-n','docker','run','-i','--rm','--name','kprog-arm64-verify-atetframe94-'+str(HOST),'--device','/dev/kvm','-v',str(W)+':'+str(W)+':ro','-v',str(D)+':'+str(D),'kprog-qemu-arm64:24.04','qemu-system-aarch64','-M','virt','-accel','kvm','-cpu','host','-smp','2','-m','16G','-nographic','-monitor','none','-no-reboot','-kernel',str(W/'Image'),'-fsdev','local,id=rootfs,path='+str(W/'root')+',security_model=none,multidevs=remap,readonly=on','-device','virtio-9p-device,fsdev=rootfs,mount_tag=/dev/root','-fsdev','local,id=ws,path='+str(WS)+',security_model=none,multidevs=remap','-device','virtio-9p-device,fsdev=ws,mount_tag=ws','-append','console=ttyAMA0 root=/dev/root rootfstype=9p rootflags=trans=virtio,version=9p2000.L,access=any ro init=/bin/sh loglevel=4 panic=30 oops=panic raid=noautodetect']
 with logpath.open('xb') as log:
  p=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=log,stderr=subprocess.STDOUT);(D/'guest.pid').write_text(str(p.pid))
  while b'job control turned off' not in logpath.read_bytes():
   if p.poll() is not None:raise RuntimeError('guest boot '+str(p.returncode))
   time.sleep(1)
  cmd='mount -t proc proc /proc; mount -t sysfs sysfs /sys; mount -t tmpfs tmpfs /run; mount -t tmpfs tmpfs /tmp; mount -t tmpfs tmpfs /var/tmp; mount -t 9p -o trans=virtio,version=9p2000.L,access=any ws /workspaces; ulimit -l unlimited; insmod /artifacts/kinsn/bpf_arm64_native_lab.ko; export HOME=/root PYTHONDONTWRITEBYTECODE=1 ARCH=arm64 VERIFY_B=/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b LD_PRELOAD=/workspaces/kprog-raw/atetframe94/state_log.so STATE_LOG_FILE=/workspaces/kprog-raw/atetframe94/full-state.log; uname -r; cat /proc/meminfo; python3 -I /workspaces/repository/kprog/verify/verify_guest.py /workspaces/'+PREFIX+'/'+phase+'.tsv /workspaces/'+'kprog-raw/atetframe86/recovery88/gen '+out+' 2 /workspaces/kprog-raw/verify-arm64-20261202/inner; echo AREGEN_GUEST_STATUS:$?; unset LD_PRELOAD; echo 1 > /proc/sys/kernel/sysrq; echo o > /proc/sysrq-trigger\n'
  p.stdin.write(cmd.encode());p.stdin.flush();rc=p.wait()
  if rc:raise RuntimeError('guest exit '+str(rc))
 results=WS/PREFIX/'atetframe94-001-verdicts';assert 'AREGEN_GUEST_STATUS:0' in logpath.read_text(errors='replace');assert len(list(results.glob('*.json')))==len(job['keys'])
 ident=dict(host=subprocess.check_output(['hostname']).decode().strip(),guest_memory='16G',image_sha256=sha(W/'Image'),native_link_sha256=sha(W/'root/usr/local/bin/native-link'),verify_guest_sha256=sha(WS/'repository/kprog/verify/verify_guest.py'),verify_b_sha256=sha(WS/'kprog-raw/verify-arm64-20261202/bin/verify-b'),input_archive_sha256=sha(a),verified_members=len(manifest['files']),phase=phase,keys=job['keys'],files={v.name:sha(v) for v in results.iterdir()})
 identity=D/(phase+'-spark-identity.json');identity.write_text(json.dumps(ident,indent=2)+'\n');archive=D/(phase+'-result.tar.gz')
 with tarfile.open(archive,'w:gz') as t:
  for v in sorted(results.iterdir()):t.add(v,arcname=v.name,recursive=False)
  for v in [logpath,identity]:t.add(v,arcname=v.name,recursive=False)
 import gzip,shutil
 capture=WS/'kprog-raw/atetframe94/full-state.log'
 with capture.open('rb') as f,gzip.open(D/'full-state.log.gz','wb',compresslevel=3) as g:shutil.copyfileobj(f,g)
 with tarfile.open(archive,'a:') if False else tarfile.open(D/'atetframe94-diagnostic-result.tar.gz','w:gz') as t:
  for v in [D/'full-state.log.gz',logpath,identity,*sorted(results.iterdir())]:t.add(v,arcname=v.name,recursive=False)
 print('completed diagnostic',phase,len(job['keys']),flush=True)
def upload(phase):
 archive=D/'atetframe94-diagnostic-result.tar.gz'
 r=urllib.request.urlopen(urllib.request.Request(BASE+archive.name,data=archive.read_bytes(),method='POST'),timeout=300);assert r.status==200
 (D/(phase+'.uploaded')).write_text('complete\n')
execute({'phase':'atetframe88-001','keys':['arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ']})
upload('atetframe88-001')
(D/'worker.done').write_text('complete\n')
