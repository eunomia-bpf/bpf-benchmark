from pathlib import Path
import subprocess,urllib.request,json,tarfile,time,hashlib
R=Path('/home/yunwei37/kprog-verify/arange151');R.mkdir(parents=True,exist_ok=True)
assert not (R/'guest.log').exists(),'diagnostic already started'
BASE='http://10.42.1.20:19851/'
for name in ['count_trace.c','count_load.c']:(R/name).write_bytes(urllib.request.urlopen(BASE+name,timeout=60).read())
subprocess.run(['gcc','-O2',str(R/'count_trace.c'),'-o',str(R/'count-trace')],check=True,stdin=subprocess.DEVNULL)
subprocess.run(['gcc','-shared','-fPIC','-O2',str(R/'count_load.c'),'-o',str(R/'count-load.so'),'-ldl'],check=True,stdin=subprocess.DEVNULL)
W=Path('/home/yunwei37/kprog-arm64');WS=Path('/home/yunwei37/kprog-verify/arange150-load/ws')
assert hashlib.sha256((W/'Image').read_bytes()).hexdigest()=='0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265'
key='arm64_qemu_corpus_19700101_000003_665543-post-fSeJSO'
rows=(WS/'kprog-raw/arange150/arange150-003.tsv').read_text().splitlines()
(R/'one.tsv').write_text('\n'.join(x for x in rows if key.rsplit('-',1)[-1] in x)+'\n')
a=['sudo','-n','docker','run','-i','--rm','--name','kprog-arm64-verify-arange151','--device','/dev/kvm','-v',str(W)+':'+str(W)+':ro','-v',str(WS)+':'+str(WS)+':ro','-v',str(R)+':'+str(R),'kprog-qemu-arm64:24.04','qemu-system-aarch64','-M','virt','-accel','kvm','-cpu','host','-smp','2','-m','16G','-nographic','-monitor','none','-no-reboot','-kernel',str(W/'Image'),'-fsdev','local,id=rootfs,path='+str(W/'root')+',security_model=none,multidevs=remap,readonly=on','-device','virtio-9p-device,fsdev=rootfs,mount_tag=/dev/root','-fsdev','local,id=ws,path='+str(WS)+',security_model=none,multidevs=remap,readonly=on','-device','virtio-9p-device,fsdev=ws,mount_tag=ws','-fsdev','local,id=diag,path='+str(R)+',security_model=none,multidevs=remap','-device','virtio-9p-device,fsdev=diag,mount_tag=diag','-append','console=ttyAMA0 root=/dev/root rootfstype=9p rootflags=trans=virtio,version=9p2000.L,access=any ro init=/bin/sh loglevel=4 panic=30 oops=panic raid=noautodetect']
cmd=r'''
set -e
mount -t proc proc /proc
mount -t sysfs sysfs /sys
mount -t tmpfs tmpfs /run
mount -t tmpfs tmpfs /tmp
mount -t tmpfs tmpfs /var/tmp
mount -t 9p -o trans=virtio,version=9p2000.L,access=any ws /workspaces
mkdir /tmp/diag
mount -t 9p -o trans=virtio,version=9p2000.L,access=any diag /tmp/diag
if test ! -f /sys/kernel/tracing/kprobe_events; then mount -t tracefs tracefs /sys/kernel/tracing; fi
printf 'p:kprobes/arange151_insn do_check+0xa4 idx=+0(%%x28):u32 n=+25756(%%x28):u32\n' > /sys/kernel/tracing/kprobe_events
cat /sys/kernel/tracing/events/kprobes/arange151_insn/format > /tmp/diag/event-format.txt
echo 262144 > /sys/kernel/tracing/buffer_size_kb
echo 1 > /sys/kernel/tracing/tracing_on
/tmp/diag/count-trace /sys/kernel/tracing/trace_pipe /tmp/diag/counters.json > /tmp/diag/counter.log 2>&1 &
reader=$!
ulimit -l unlimited
insmod /artifacts/kinsn/bpf_arm64_native_lab.ko
export HOME=/root PYTHONDONTWRITEBYTECODE=1 ARCH=arm64 VERIFY_B=/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b LD_PRELOAD=/tmp/diag/count-load.so
python3 -I /workspaces/repository/kprog/verify/verify_guest.py /tmp/diag/one.tsv /workspaces/kprog-raw/arange150/gen /tmp/diag/diagnostic 1 /workspaces/kprog-raw/verify-arm64-20261202/inner
unset LD_PRELOAD
kill -TERM "$reader"
wait "$reader"
cat /sys/kernel/tracing/per_cpu/cpu*/stats > /tmp/diag/trace-stats.txt
echo 0 > /sys/kernel/tracing/tracing_on
printf '%s\n' '-:kprobes/arange151_insn' > /sys/kernel/tracing/kprobe_events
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
 p.stdin.write(cmd.encode());p.stdin.flush();rc=p.wait(timeout=600)
 if rc:raise RuntimeError('guest exit '+str(rc))
assert 'DIAGNOSTIC_STATUS:0' in log.read_text(errors='replace')
c=json.loads((R/'counters.json').read_text());assert c['total']==16777217 and c['sequence_gaps']==0 and c['first_sequence']==0 and c['last_sequence']==16777216,c
stats=(R/'trace-stats.txt').read_text();assert all(int(x.split(':',1)[1])==0 for x in stats.splitlines() if x.startswith(('overrun:','dropped events:','commit overrun:'))),stats
identity={'diagnostic':True,'indexed_verdict_unchanged':True,'source_commit':'ffac362139579251c0146ea2e085df4b82ed36f9','request':key,'probe':'do_check+0xa4','total_instruction_visits':c['total'],'verify_guest_sha256':hashlib.sha256((WS/'repository/kprog/verify/verify_guest.py').read_bytes()).hexdigest(),'verify_b_sha256':hashlib.sha256((WS/'kprog-raw/verify-arm64-20261202/bin/verify-b').read_bytes()).hexdigest(),'image_sha256':hashlib.sha256((W/'Image').read_bytes()).hexdigest(),'B_sha256':hashlib.sha256((WS/'kprog-raw/arange150/gen'/key/'trusted_arm64.bpf.o').read_bytes()).hexdigest()}
(R/'identity.json').write_text(json.dumps(identity,indent=2)+'\n')
archive=R/'arange151-diagnostic-result.tar.gz'
with tarfile.open(archive,'w:gz') as t:
 for f in [R/'counters.json',R/'trace-stats.txt',R/'event-format.txt',R/'identity.json',R/'guest.log',R/'counter.log',*(R/'diagnostic').iterdir()]:t.add(f,arcname=f.name,recursive=False)
with archive.open('rb') as f:
 req=urllib.request.Request(BASE+archive.name,data=f.read(),method='POST');assert urllib.request.urlopen(req,timeout=300).status==200
(R/'done').write_text('uploaded\n')
print('diagnostic uploaded',c['total'],flush=True)
