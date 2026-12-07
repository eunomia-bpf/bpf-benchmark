from pathlib import Path
import gzip,shutil,subprocess,urllib.request,json,tarfile,time,hashlib
R=Path('/home/yunwei37/kprog-verify/agenerr139');R.mkdir(parents=True,exist_ok=True)
assert not (R/'guest.log').exists(),'diagnostic already started'
BASE='http://10.42.1.20:46885/'
for name in ['count_trace.c','count_load.c']:(R/name).write_bytes(urllib.request.urlopen(BASE+name,timeout=60).read())
subprocess.run(['gcc','-O2',str(R/'count_trace.c'),'-o',str(R/'count-trace')],check=True,stdin=subprocess.DEVNULL)
subprocess.run(['gcc','-shared','-fPIC','-O2',str(R/'count_load.c'),'-o',str(R/'count-load.so'),'-ldl'],check=True,stdin=subprocess.DEVNULL)
W=Path('/home/yunwei37/kprog-arm64');WS=Path('/home/yunwei37/kprog-verify/agenerr138/ws')
assert hashlib.sha256((W/'Image').read_bytes()).hexdigest()=='0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265'
key='arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz'
assert hashlib.sha256((WS/'kprog-raw/agenerr138/candidate'/key/'trusted_arm64.bpf.o').read_bytes()).hexdigest()=='3b4da6b7ce769d718b86a633155c81e3a31b55ab3bd2ce923e3e9806c5e381ab'
assert hashlib.sha256((WS/'kprog-raw/verify-arm64-20261202/bin/verify-b').read_bytes()).hexdigest()=='3f6f5697d60044a7aeefc7112d588ad3683fb0194050c7e54616c12ef18c7b8c'
rows=(WS/'kprog-raw/agenerr138/agenerr138-000.tsv').read_text().splitlines()
(R/'one.tsv').write_text('\n'.join(x for x in rows if key.rsplit('-',1)[-1] in x)+'\n')
a=['sudo','-n','docker','run','-i','--rm','--name','kprog-arm64-verify-agenerr139','--device','/dev/kvm','-v',str(W)+':'+str(W)+':ro','-v',str(WS)+':'+str(WS)+':ro','-v',str(R)+':'+str(R),'kprog-qemu-arm64:24.04','qemu-system-aarch64','-M','virt','-accel','kvm','-cpu','host','-smp','2','-m','16G','-nographic','-monitor','none','-no-reboot','-kernel',str(W/'Image'),'-fsdev','local,id=rootfs,path='+str(W/'root')+',security_model=none,multidevs=remap,readonly=on','-device','virtio-9p-device,fsdev=rootfs,mount_tag=/dev/root','-fsdev','local,id=ws,path='+str(WS)+',security_model=none,multidevs=remap,readonly=on','-device','virtio-9p-device,fsdev=ws,mount_tag=ws','-fsdev','local,id=diag,path='+str(R)+',security_model=none,multidevs=remap','-device','virtio-9p-device,fsdev=diag,mount_tag=diag','-append','console=ttyAMA0 root=/dev/root rootfstype=9p rootflags=trans=virtio,version=9p2000.L,access=any ro init=/bin/sh loglevel=4 panic=30 oops=panic raid=noautodetect']
cmd=r'''
set -e
trap 's=$?; echo DIAGNOSTIC_STATUS:$s; echo 1 > /proc/sys/kernel/sysrq; echo o > /proc/sysrq-trigger' EXIT
mount -t proc proc /proc
mount -t sysfs sysfs /sys
mount -t tmpfs tmpfs /run
mount -t tmpfs tmpfs /tmp
mount -t tmpfs tmpfs /var/tmp
mount -t 9p -o trans=virtio,version=9p2000.L,access=any ws /workspaces
mkdir /tmp/diag
mount -t 9p -o trans=virtio,version=9p2000.L,access=any diag /tmp/diag
if test ! -f /sys/kernel/tracing/kprobe_events; then mount -t tracefs tracefs /sys/kernel/tracing; fi
printf 'p:kprobes/agenerr139_insn do_check+0xa4 idx=+0(%%x28):u32 n=+25756(%%x28):u32\n' > /sys/kernel/tracing/kprobe_events
cat /sys/kernel/tracing/events/kprobes/agenerr139_insn/format > /tmp/diag/event-format.txt
echo 262144 > /sys/kernel/tracing/buffer_size_kb
echo 1 > /sys/kernel/tracing/tracing_on
/tmp/diag/count-trace /sys/kernel/tracing/trace_pipe /tmp/diag/counters.json > /tmp/diag/counter.log 2>&1 &
reader=$!
ulimit -l unlimited
insmod /artifacts/kinsn/bpf_arm64_native_lab.ko
export HOME=/root PYTHONDONTWRITEBYTECODE=1 ARCH=arm64 VERIFY_B=/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b LD_PRELOAD=/tmp/diag/count-load.so
python3 -I /workspaces/repository/kprog/verify/verify_guest.py /tmp/diag/one.tsv /workspaces/kprog-raw/agenerr138/candidate /tmp/diag/diagnostic 1 /workspaces/kprog-raw/verify-arm64-20261202/inner
unset LD_PRELOAD
kill -TERM "$reader"
wait "$reader"
cat /sys/kernel/tracing/per_cpu/cpu*/stats > /tmp/diag/trace-stats.txt
echo 0 > /sys/kernel/tracing/tracing_on
printf '%s\n' '-:kprobes/agenerr139_insn' > /sys/kernel/tracing/kprobe_events
echo DIAGNOSTIC_STATUS:0
echo 1 > /proc/sys/kernel/sysrq
echo o > /proc/sysrq-trigger
'''
log=R/'guest.log'
with log.open('xb') as f:
 p=subprocess.Popen(a,stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT);(R/'guest.pid').write_text(str(p.pid))
 deadline=time.time()+90
 while b'job control turned off' not in log.read_bytes():
  if p.poll() is not None:raise RuntimeError('boot exit '+str(p.returncode))
  if time.time()>deadline:p.terminate();raise RuntimeError('boot timeout')
  time.sleep(1)
 p.stdin.write(cmd.encode());p.stdin.flush()
 try:rc=p.wait(timeout=600)
 except subprocess.TimeoutExpired:
  subprocess.run(['sudo','-n','docker','stop','--time','10','kprog-arm64-verify-agenerr139'],stdin=subprocess.DEVNULL,check=False,timeout=30)
  p.wait(timeout=30)
  raise
 if rc:raise RuntimeError('guest exit '+str(rc))
status_ok='DIAGNOSTIC_STATUS:0' in log.read_text(errors='replace')
c=json.loads((R/'counters.json').read_text()) if (R/'counters.json').exists() else {}
stats=(R/'trace-stats.txt').read_text() if (R/'trace-stats.txt').exists() else ''
coverage_ok=status_ok and c.get('total')==16777217 and c.get('sequence_gaps')==0 and c.get('first_sequence')==0 and c.get('last_sequence')==16777216 and bool(stats) and all(int(x.split(':',1)[1])==0 for x in stats.splitlines() if x.startswith(('overrun:','dropped events:','commit overrun:')))
identity={'diagnostic':True,'indexed_verdict_unchanged':True,'source_commit':'8b30b64c18d4754e0f2ff8287c00473418bc64e9','request':key,'probe':'do_check+0xa4','total_instruction_visits':c.get('total',0),'status_ok':status_ok,'coverage_ok':coverage_ok,'image_sha256':hashlib.sha256((W/'Image').read_bytes()).hexdigest(),'B_sha256':hashlib.sha256((WS/'kprog-raw/agenerr138/candidate'/key/'trusted_arm64.bpf.o').read_bytes()).hexdigest()}
(R/'identity.json').write_text(json.dumps(identity,indent=2)+'\n')
with (R/'full-state.log').open('rb') as source,gzip.open(R/'full-state.log.gz','wb',compresslevel=3) as target:shutil.copyfileobj(source,target)
archive=R/'agenerr139-diagnostic-result.tar.gz'
with tarfile.open(archive,'w:gz') as t:
 for f in R.iterdir():
  if f.is_file() and f.suffix in ('.json','.txt','.log','.gz') and f.name not in ('full-state.log',archive.name):t.add(f,arcname=f.name,recursive=False)
 if (R/'diagnostic').exists():
  for f in (R/'diagnostic').iterdir():
   if f.is_file():t.add(f,arcname=f.name,recursive=False)
with archive.open('rb') as f:
 req=urllib.request.Request(BASE+archive.name,data=f.read(),method='POST');assert urllib.request.urlopen(req,timeout=300).status==200
(R/'done').write_text('uploaded\n')
print('diagnostic uploaded',c.get('total',0),coverage_ok,flush=True)
